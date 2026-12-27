"""N125 · 多国铁路延误的并列网络地图
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://doi.org/10.1371/journal.pone.0246077.g001

python N125.py --write-example demo.json
python N125.py --data demo.json --out result --format svg pdf png
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib import colors, patches, rc_context
from matplotlib.figure import Figure
from matplotlib.path import Path as Shape
from matplotlib.ticker import MaxNLocator

INK, GRID, PAPER = "#243344", "#d6dee4", "#ffffff"
STYLE = {"font.family": ["DejaVu Sans", "Microsoft YaHei"] if sys.platform == "win32" else ["DejaVu Sans"],
         "font.size": 7.5, "axes.linewidth": .65, "axes.edgecolor": INK,
         "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
         "xtick.major.width": .55, "ytick.major.width": .55,
         "xtick.major.size": 2.4, "ytick.major.size": 2.4,
         "svg.fonttype": "none", "pdf.fonttype": 42, "ps.fonttype": 42,
         "lines.solid_capstyle": "round", "legend.frameon": False}


ID = 'N125'
SEED = 125
PALETTE = ['#FDD797', '#D8E9F3', '#FD9769', '#D94769']
SIZE = (10.354, 3.5)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'netmap', (0.047327, 0.185714, 0.188185, 0.737143)),
    ('b', 'netmap', (0.297327, 0.185714, 0.188185, 0.737143)),
    ('c', 'netmap', (0.547327, 0.185714, 0.188185, 0.737143)),
    ('d', 'netmap', (0.797327, 0.185714, 0.188185, 0.737143)),
]
MARKS = None
PROJECTION = {}
IMAGE_PANELS = []


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def make_example():
    """仅示例模式调用。所有数据均为演示值。"""
    rng = np.random.default_rng(SEED)
    doc = {"_demo": True}
    for i, (key, kind, rect) in enumerate(PANELS):
        doc[key] = HANDLERS[kind][0](kind, rng, i)
    return doc


def normalise(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


def render(spec, root=Path(".")):
    """传入各面板的真实数据。缺少数据时报错，避免混入随机值。"""
    if type(spec.get("_demo")) is not bool:
        raise ValueError("请保留 _demo 布尔标记。示例数据用 true，确认替换全部数据后用 false")
    demo = spec["_demo"]
    expected = {key for key, _, _ in PANELS}
    missing = expected - spec.keys()
    if missing:
        raise ValueError("缺少面板 " + ", ".join(sorted(missing)))
    with rc_context(STYLE):
        fig = Figure(figsize=SIZE, facecolor=PAPER)
        for i, (key, kind, rect) in enumerate(PANELS):
            data = spec[key]
            mode = PROJECTION.get(kind)
            ax = fig.add_axes(rect, projection=mode)
            narrow = small(ax)
            fs = data.get("font", 5.6 if narrow else 7.1)
            if mode is None:
                ax.spines[["top", "right"]].set_visible(False)
                ax.xaxis.set_major_locator(MaxNLocator(4 if narrow else 6))
                ax.yaxis.set_major_locator(MaxNLocator(3 if rect[3]*SIZE[1]<1.6 else 5))
            ax.tick_params(labelsize=fs, pad=1.8)
            ax.set_axisbelow(True)
            if kind in IMAGE_PANELS:
                data = dict(data, _root=root, _demo=demo)
            HANDLERS[kind][1](ax, data, kind)
            if data.get("title") and kind!="leadbox":
                ax.set_title(data["title"], fontsize=data.get("title_size",fs+1), weight=data.get("weight","medium"), pad=4)
            if data.get("xlabel"):
                ax.set_xlabel(data["xlabel"], fontsize=fs, labelpad=2)
            if data.get("ylabel"):
                ax.set_ylabel(data["ylabel"], fontsize=fs, labelpad=2)
            for name in ("xlim", "ylim"):
                if name in data:
                    ax.set(**{name: data[name]})
            if MARKS is not None:
                if MARKS[i]:
                    x,y = MARKS[i]
                    tag=data.get("panel_label",key)
                    fig.text(x,1-y,tag.upper() if ID.startswith("S") or ID in ("N58","N59") else tag,
                             fontsize=data.get("letter_size",10),weight="bold",va="top",color="#161616")
            elif len(PANELS) > 1:
                x, y, w, h = rect
                fig.text(max(.006,x - .29/SIZE[0]), min(1-.19/SIZE[1],y + h + .055/SIZE[1]),
                         key.upper() if ID.startswith("S") else key,
                         fontsize=7.8 if narrow else 9, weight="bold", va="bottom")
        if demo:
            fig.text(.99, .04/SIZE[1], f"{ID}   /   DEMO DATA   ·   STYLE STUDY", ha="right",
                     va="bottom", color="#63768a", fontsize=6.5)
        return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write-example", type=Path, help="写出可编辑的 JSON 示例后退出")
    parser.add_argument("--data", type=Path, help="按示例结构替换数据，确认全部换好后将 _demo 设为 false")
    parser.add_argument("--out", type=Path, default=Path("figures"), help="输出目录")
    parser.add_argument("--format", choices=("svg", "pdf", "png"), nargs="+", default=["svg", "pdf"])
    args = parser.parse_args()
    if args.write_example:
        with args.write_example.open("x", encoding="utf-8") as handle:
            json.dump(make_example(), handle, ensure_ascii=False, default=normalise, indent=2)
        return
    spec = json.loads(args.data.read_text("utf-8-sig")) if args.data else make_example()
    root = args.data.parent if args.data else Path(".")
    args.out.mkdir(parents=True, exist_ok=True)
    stem = ID + ("_demo" if spec.get("_demo", False) else "")
    with rc_context(STYLE):
        fig = render(spec, root)
        for extension in args.format:
            target = args.out / (stem + "." + extension)
            meta = {"Creator": None, "Date": None} if extension == "svg" else (
                {"Creator": None, "Producer": None, "CreationDate": None} if extension == "pdf" else {"Software": None})
            fig.savefig(target, dpi=300, metadata=meta)
            print(target)


def sample_localmap(kind, rng, i):
    code = ['ITA', 'DEU', 'NLD', 'CHE'][i]
    rings = OUTLINES[code]
    xy = np.array(max(rings, key=len))
    lo, hi = (xy.min(axis=0), xy.max(axis=0))
    pts = rng.uniform(lo, hi, (1800, 2))
    pts = pts[Shape(xy).contains_points(pts)]
    chosen = pts[:54]
    paths = []
    for j, p in enumerate(chosen):
        dist = np.linalg.norm(chosen - p, axis=1)
        for k in np.argsort(dist)[1:3]:
            if j < k:
                paths.append([j, k, float(rng.uniform(0.4, 2.7))])
    return dict(polygons=rings, xy=chosen, paths=paths, shares=rng.dirichlet(np.ones(5), size=len(chosen)))


def plot_localmap(ax, d, kind):
    pts = np.asarray(d['xy'])
    ax.set_facecolor('#e4f1fa')
    ax.set(xticks=[], yticks=[])
    ax.spines[:].set_visible(True)
    for ring in d['polygons']:
        ax.add_patch(patches.Polygon(ring, fc='#fbfaf3', ec='#83928d', lw=0.71))
    ax.autoscale_view()
    ax.margins(0.05)
    for j, (a, b, w) in enumerate(d['paths']):
        ax.plot(*pts[[a, b]].T, lw=w * 0.64, c=['#bd3a35', '#fb944a', '#413249'][j % 3], alpha=0.83)
    ax.scatter(*pts.T, c='#3a252e', s=4, lw=0, zorder=3)


# Natural Earth 1:110m · 仅作示例，正式制图请核对并更换边界。
OUTLINES = {'ITA': [[[10.44, 46.89], [11.05, 46.75], [11.16, 46.94], [12.15, 47.12], [12.38, 46.77], [13.81, 46.51], [13.7, 46.02], [13.94, 45.59], [13.14, 45.74], [12.33, 45.38], [12.38, 44.89], [12.26, 44.6], [12.59, 44.09], [13.53, 43.59], [14.03, 42.76], [15.14, 41.96], [15.93, 41.96], [16.17, 41.74], [15.89, 41.54], [16.79, 41.18], [17.52, 40.88], [18.38, 40.36], [18.48, 40.17], [18.29, 39.81], [17.74, 40.28], [16.87, 40.44], [16.45, 39.8], [17.17, 39.42], [17.05, 38.9], [16.64, 38.84], [16.1, 37.99], [15.68, 37.91], [15.69, 38.21], [15.89, 38.75], [16.11, 38.96], [15.72, 39.54], [15.41, 40.05], [15, 40.17], [14.7, 40.6], [14.06, 40.79], [13.63, 41.19], [12.89, 41.25], [12.11, 41.7], [11.19, 42.36], [10.51, 42.93], [10.2, 43.92], [9.7, 44.04], [8.89, 44.37], [8.43, 44.23], [7.85, 43.77], [7.44, 43.69], [7.55, 44.13], [7.01, 44.25], [6.75, 45.03], [7.1, 45.33], [6.8, 45.71], [6.84, 45.99], [7.27, 45.78], [7.76, 45.82], [8.32, 46.16], [8.49, 46.01], [8.97, 46.04], [9.18, 46.44], [9.92, 46.31], [10.36, 46.48], [10.44, 46.89]], [[14.76, 38.14], [15.52, 38.23], [15.16, 37.44], [15.31, 37.13], [15.1, 36.62], [14.34, 37], [13.83, 37.1], [12.43, 37.61], [12.57, 38.13], [13.74, 38.03], [14.76, 38.14]], [[8.71, 40.9], [9.21, 41.21], [9.81, 40.5], [9.67, 39.18], [9.21, 39.24], [8.81, 38.91], [8.43, 39.17], [8.39, 40.38], [8.16, 40.95], [8.71, 40.9]]], 'DEU': [[[14.12, 53.76], [14.35, 53.25], [14.07, 52.98], [14.44, 52.62], [14.69, 52.09], [14.61, 51.75], [15.02, 51.11], [14.57, 51], [14.31, 51.12], [14.06, 50.93], [13.34, 50.73], [12.97, 50.48], [12.24, 50.27], [12.42, 49.97], [12.52, 49.55], [13.03, 49.31], [13.6, 48.88], [13.24, 48.42], [12.88, 48.29], [13.03, 47.64], [12.93, 47.47], [12.62, 47.67], [12.14, 47.7], [11.43, 47.52], [10.54, 47.57], [10.4, 47.3], [9.9, 47.58], [9.59, 47.53], [8.52, 47.83], [8.32, 47.61], [7.47, 47.62], [7.59, 48.33], [8.1, 49.02], [6.66, 49.2], [6.19, 49.46], [6.24, 49.9], [6.04, 50.13], [6.16, 50.8], [5.99, 51.85], [6.59, 51.85], [6.84, 52.23], [7.09, 53.14], [6.91, 53.48], [7.1, 53.69], [7.94, 53.75], [8.12, 53.53], [8.8, 54.02], [8.57, 54.4], [8.53, 54.96], [9.28, 54.83], [9.92, 54.98], [9.94, 54.6], [10.95, 54.36], [10.94, 54.01], [11.96, 54.2], [12.52, 54.47], [13.65, 54.08], [14.12, 53.76]]], 'NLD': [[[6.91, 53.48], [7.09, 53.14], [6.84, 52.23], [6.59, 51.85], [5.99, 51.85], [6.16, 50.8], [5.61, 51.04], [4.97, 51.48], [4.05, 51.27], [3.31, 51.35], [3.32, 51.35], [3.83, 51.62], [4.71, 53.09], [6.07, 53.51], [6.91, 53.48]]], 'CHE': [[[9.59, 47.53], [9.63, 47.35], [9.48, 47.1], [9.93, 46.92], [10.44, 46.89], [10.36, 46.48], [9.92, 46.31], [9.18, 46.44], [8.97, 46.04], [8.49, 46.01], [8.32, 46.16], [7.76, 45.82], [7.27, 45.78], [6.84, 45.99], [6.5, 46.43], [6.02, 46.27], [6.04, 46.73], [6.77, 47.29], [6.74, 47.54], [7.19, 47.45], [7.47, 47.62], [8.32, 47.61], [8.52, 47.83], [9.59, 47.53]]]}
HANDLERS = {
    'netmap': (sample_localmap, plot_localmap),
}


if __name__ == "__main__":
    main()
