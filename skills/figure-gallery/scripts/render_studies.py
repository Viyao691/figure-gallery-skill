"""Regenerate the bundled study previews using only the included demo scripts."""
import argparse
import json
import os
import runpy
import warnings
from concurrent.futures import ProcessPoolExecutor
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree

os.environ.update(MPLBACKEND="Agg", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
from matplotlib import rc_context
from matplotlib.backends.backend_agg import FigureCanvasAgg
import numpy as np
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1] / "examples" / "studies"


def render(task):
    name, out, compare = task
    with warnings.catch_warnings():
        warnings.simplefilter("error", UserWarning)
        module = runpy.run_path(str(ROOT / (name + ".py")))
        spec = json.loads(json.dumps(module["make_example"](), default=module["normalise"], allow_nan=False))
        if not spec["_demo"] or module["ID"] != name:
            raise ValueError(name + " has an invalid demo")
        with rc_context(module["STYLE"]):
            fig = module["render"](spec)
            fig.set_dpi(min(240, 1550 / max(module["SIZE"])))
            canvas = FigureCanvasAgg(fig)
            canvas.draw()
            if compare:
                with Image.open(compare / (name + ".png")) as previous:
                    current = Image.fromarray(np.asarray(canvas.buffer_rgba()))
                    if previous.size != current.size or ImageChops.difference(
                            previous.convert("RGB"), current.convert("RGB")).getbbox():
                        raise ValueError(name + " differs from the reference render")
            svg, pdf = BytesIO(), BytesIO()
            fig.savefig(svg, format="svg")
            tree = ElementTree.fromstring(svg.getvalue())
            if any(tree.find(".//{*}" + tag) is None for tag in ("path", "text")) or tree.find(".//{*}image") is not None:
                raise ValueError(name + " expected editable vector output")
            fig.savefig(pdf, format="pdf")
            if not pdf.getvalue().startswith(b"%PDF-"):
                raise ValueError(name + " PDF export failed")
            fig.set_dpi(min(180, 850 / max(module["SIZE"])))
            canvas.print_png(out / (name + ".png"), metadata={"Software": None})
            fig.clear()


def check(task):
    try:
        render(task)
    except Exception as exc:
        return f"{task[0]} {type(exc).__name__} {exc}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--compare", type=Path, help="Optional full-size reference render directory")
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--only")
    args = parser.parse_args()
    names = [r["id"] for r in json.loads((ROOT / "catalog.json").read_text("utf-8"))]
    if args.only and args.only not in names:
        parser.error("unknown study")
    args.out.mkdir(exist_ok=True, parents=True)
    tasks = [(s, args.out, args.compare) for s in ([args.only] if args.only else names)]
    failures = []
    with ProcessPoolExecutor(args.jobs) as pool:
        for i, problem in enumerate(pool.map(check, tasks), 1):
            if problem:
                failures.append(problem)
                print(problem, flush=True)
            if i % 50 == 0:
                print(i, "/", len(tasks), flush=True)
    print(f"{len(tasks)-len(failures)}/{len(tasks)} studies passed")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
