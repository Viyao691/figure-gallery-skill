"""Check the standalone SVG examples with Python 3.10+ (standard library only).

Run python tests/reproduce.py for every pack, or append --pack graphs to
check one. Each renderer runs from a temporary copy of draw.py and data.json.
Only LF vs. CRLF differences are ignored. The separate studies are out of scope.
Run this on a trusted checkout, since this test executes the supplied sources.
"""
import argparse
import ast
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

EXAMPLES = Path(__file__).resolve().parents[1] / "skills" / "figure-gallery" / "examples"
PACKS = {
    "root": 8, "graphs": 38, "mechanisms": 21, "decisions": 9,
    "layouts": 22, "spatial": 20, "statistics": 28, "trends": 19,
}
SVG = "{http://www.w3.org/2000/svg}"
SHAPES = {"path", "circle", "ellipse", "line", "polyline", "polygon", "rect"}
# These examples need only static vector primitives and plain text.
VECTOR_TAGS = {SVG + t for t in SHAPES}
ELEMENTS = VECTOR_TAGS | {SVG + t for t in ("svg", "title", "desc", "text", "tspan", "g")}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def check_names(actual, expected, where):
    missing = sorted(expected - actual)
    extra = sorted(actual - expected)
    require(not missing and not extra, f"{where} missing {missing}, unexpected {extra}")


def catalog(folder, count):
    def read(name):
        return json.loads((folder / name).read_text("utf-8"), object_pairs_hook=unique_keys)

    entries = read("catalog.json")
    data = read("data.json")
    require(isinstance(entries, list) and len(entries) == count,
            f"expected {count} catalog entries")
    require(isinstance(data, dict), "data.json must contain an object")
    module = ast.parse((folder / "draw.py").read_text("utf-8"))
    functions = {item.name for item in module.body if isinstance(item, ast.FunctionDef)}
    ids = set()
    for i, entry in enumerate(entries):
        require(isinstance(entry, dict), f"invalid catalog record {i}")
        for key in ("id", "title", "kind", "description", "function"):
            require(isinstance(entry.get(key), str) and entry[key].strip(),
                    f"record {i} has invalid {key}")
        name = entry["id"]
        require(re.fullmatch(r"[a-z0-9][a-z0-9_-]*", name), f"invalid ID {name!r}")
        require(name not in ids, f"duplicate ID {name}")
        ids.add(name)
        tags = entry.get("tags")
        require(isinstance(tags, list) and tags and all(isinstance(t, str) and t.strip() for t in tags),
                f"{name} has invalid tags")
        require(entry.get("image") == f"figures/{name}.svg", f"{name} has incorrect image path")
        require(entry.get("source") == "draw.py" and entry.get("data") == "data.json",
                f"{name} has incorrect source or data path")
        require(entry["function"] in functions, f"{name} renderer is missing from draw.py")
    check_names(set(data) - {"_note"}, ids, "data.json")
    check_names({p.name for p in (folder / "figures").glob("*.svg")},
                {f"{name}.svg" for name in ids}, "figures")
    return sorted(ids)


def svg_bytes(path):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    text = raw.decode("utf-8")
    require(not re.search(r"<!DOCTYPE|<\?(?!xml\s)", text, re.I),
            f"{path.name} contains a DTD or processing instruction")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError(f"{path.name} is malformed XML ({exc})") from exc
    require(root.tag == SVG + "svg", f"{path.name} is not SVG")
    require(any(node.tag in VECTOR_TAGS for node in root.iter()),
            f"{path.name} has no vector shapes")
    for node in root.iter():
        require(node.tag in ELEMENTS, f"{path.name} contains unexpected element {node.tag}")
        for key, value in node.attrib.items():
            attr = key.rsplit("}", 1)[-1].lower()
            require(not attr.startswith("on") and attr not in {"href", "src", "style"}
                    and not re.search(r"url\s*\(|javascript\s*:|\\|/\*", value, re.I),
                    f"{path.name} contains unsupported attribute or reference in {key}")
    return raw


def reproduce(folder, ids):
    # Every --only run gets an empty output directory to catch accidental batch writes.
    with tempfile.TemporaryDirectory(prefix="gallery-") as temp:
        work = Path(temp).resolve()
        for file in ("draw.py", "data.json"):
            shutil.copyfile(folder / file, work / file)
        for only in [None, *ids]:
            label = f"--only {only}" if only else "batch"
            out = work / (f"one-{only}" if only else "batch")
            cmd = [sys.executable, "-I", "-S", "-B", "-X", "utf8", "draw.py", "--out", str(out)]
            if only:
                cmd.extend(["--only", only])
            proc = subprocess.run(cmd, cwd=work, capture_output=True, timeout=90,
                                  encoding="utf-8", errors="replace")
            require(proc.returncode == 0, f"{label} failed\n{proc.stderr or proc.stdout}")
            expected = {f"{name}.svg" for name in ([only] if only else ids)}
            check_names({p.name for p in out.iterdir()}, expected, label)
            for name in sorted(expected):
                original = svg_bytes(folder / "figures" / name)
                require((out / name).read_bytes().replace(b"\r\n", b"\n") == original,
                        f"{label} does not reproduce {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", action="append", choices=PACKS, help="test a specific pack (repeatable)")
    args = parser.parse_args()
    packs = list(dict.fromkeys(args.pack or PACKS))
    seen = set()
    failures = []
    for pack in packs:
        folder = EXAMPLES if pack == "root" else EXAMPLES / pack
        try:
            ids = catalog(folder, PACKS[pack])
            repeated = seen.intersection(ids)
            require(not repeated, f"duplicate IDs across packs {sorted(repeated)}")
            seen.update(ids)
            reproduce(folder, ids)
        except (OSError, ValueError, SyntaxError, subprocess.SubprocessError) as exc:
            failures.append(pack)
            print(f"FAIL {pack} - {exc}", file=sys.stderr, flush=True)
        else:
            print(f"PASS {pack} - {len(ids)} SVGs", flush=True)
    if failures:
        return f"Failed packs: {', '.join(failures)}"
    print(f"Verified {len(seen)} SVGs in {len(packs)} packs, both batch and --only.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
