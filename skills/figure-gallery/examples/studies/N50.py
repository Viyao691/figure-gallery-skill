"""N50 · 区域供需堆叠柱和输电流向地图
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-020-16184-x/figures/7

python N50.py --write-example demo.json
python N50.py --data demo.json --out result --format svg pdf png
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


ID = 'N50'
SEED = 50
PALETTE = ['#DDED8A', '#B03060', '#9BEFF2', '#F29DB7']
SIZE = (6.9, 4.926)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'netmap', (0.071014, 0.131954, 0.907246, 0.813234)),
]
MARKS = None
PROJECTION = {}
IMAGE_PANELS = []


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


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
    code = 'CHN'
    rings = OUTLINES[code]
    xy = np.array(max(rings, key=len))
    lo, hi = (xy.min(axis=0), xy.max(axis=0))
    pts = rng.uniform(lo, hi, (1800, 2))
    pts = pts[Shape(xy).contains_points(pts)]
    chosen = pts[:7]
    paths = []
    for j, p in enumerate(chosen):
        dist = np.linalg.norm(chosen - p, axis=1)
        for k in np.argsort(dist)[1:3]:
            if j < k or True:
                paths.append([j, k, float(rng.uniform(0.4, 2.7))])
    return dict(polygons=rings, xy=chosen, paths=paths, shares=rng.dirichlet(np.ones(5), size=len(chosen)))


def plot_localmap(ax, d, kind):
    pts = np.asarray(d['xy'])
    ax.set_facecolor(PAPER)
    ax.set(xticks=[], yticks=[])
    ax.spines[:].set_visible(False)
    for ring in d['polygons']:
        ax.add_patch(patches.Polygon(ring, fc='#e2efaa', ec='#83928d', lw=0.71))
    ax.autoscale_view()
    ax.margins(0.05)
    for j, (a, b, w) in enumerate(d['paths']):
        arrow(ax, pts[a], pts[b], '#a31457', w, 0.12, shrinkA=11, shrinkB=11)
    dx = np.ptp(pts[:, 0]) * 0.022
    height = np.ptp(pts[:, 1]) * 0.15
    for p, parts in zip(pts, d['shares']):
        for j, frac in enumerate(parts):
            ax.add_patch(patches.Rectangle((p[0] + (j - 2) * dx, p[1]), dx, height, fc='#17161b', ec=PAPER, lw=0.33, zorder=4))
            ax.add_patch(patches.Rectangle((p[0] + (j - 2) * dx, p[1] + height), dx, height * frac * 2, fc=['#e12655', '#e0ba0c', '#a3c653', '#18abbd', '#ed721a'][j % 5], ec=PAPER, lw=0.3, zorder=4))


# Natural Earth 1:110m · 仅作示例，正式制图请核对并更换边界。
OUTLINES = {'CHN': [[[109.48, 18.2], [108.66, 18.51], [108.63, 19.37], [109.12, 19.82], [110.21, 20.1], [110.79, 20.08], [111.01, 19.7], [110.57, 19.26], [110.34, 18.68], [109.48, 18.2]], [[80.26, 42.35], [80.18, 42.92], [80.87, 43.18], [79.97, 44.92], [81.95, 45.32], [82.46, 45.54], [83.18, 47.33], [85.16, 47], [85.72, 47.45], [85.77, 48.46], [86.6, 48.55], [87.36, 49.21], [87.75, 49.3], [88.01, 48.6], [88.85, 48.07], [90.28, 47.69], [90.97, 46.89], [90.59, 45.72], [90.95, 45.29], [92.13, 45.12], [93.48, 44.98], [94.69, 44.35], [95.31, 44.24], [95.76, 43.32], [96.35, 42.73], [97.45, 42.75], [99.52, 42.52], [100.85, 42.66], [101.83, 42.51], [103.31, 41.91], [104.52, 41.91], [104.96, 41.6], [106.13, 42.13], [107.74, 42.48], [109.24, 42.52], [110.41, 42.87], [111.13, 43.41], [111.83, 43.74], [111.67, 44.07], [111.35, 44.46], [111.87, 45.1], [112.44, 45.01], [113.46, 44.81], [114.46, 45.34], [115.99, 45.73], [116.72, 46.39], [117.42, 46.67], [118.87, 46.81], [119.66, 46.69], [119.77, 47.05], [118.87, 47.75], [118.06, 48.07], [117.3, 47.7], [116.31, 47.85], [115.74, 47.73], [115.49, 48.14], [116.19, 49.13], [116.68, 49.89], [117.88, 49.51], [119.29, 50.14], [119.28, 50.58], [120.18, 51.64], [120.74, 51.96], [120.73, 52.52], [120.18, 52.75], [121, 53.25], [122.25, 53.43], [123.57, 53.46], [125.07, 53.16], [125.95, 52.79], [126.56, 51.78], [126.94, 51.35], [127.29, 50.74], [127.66, 49.76], [129.4, 49.44], [130.58, 48.73], [130.99, 47.79], [132.51, 47.79], [133.37, 48.18], [135.03, 48.48], [134.5, 47.58], [134.11, 47.21], [133.77, 46.12], [133.1, 45.14], [131.88, 45.32], [131.03, 44.97], [131.29, 44.11], [131.14, 42.93], [130.63, 42.9], [130.64, 42.4], [129.99, 42.99], [129.6, 42.42], [128.05, 41.99], [128.21, 41.47], [127.34, 41.5], [126.87, 41.82], [126.18, 41.11], [125.08, 40.57], [124.27, 39.93], [122.87, 39.64], [122.13, 39.17], [121.05, 38.9], [121.59, 39.36], [121.38, 39.75], [122.17, 40.42], [121.64, 40.95], [120.77, 40.59], [119.64, 39.9], [119.02, 39.25], [118.04, 39.2], [117.53, 38.74], [118.06, 38.06], [118.88, 37.9], [118.91, 37.45], [119.7, 37.16], [120.82, 37.87], [121.71, 37.48], [122.36, 37.45], [122.52, 36.93], [121.1, 36.65], [120.64, 36.11], [119.66, 35.61], [119.15, 34.91], [120.23, 34.36], [120.62, 33.38], [121.23, 32.46], [121.91, 31.69], [121.89, 30.95], [121.26, 30.68], [121.5, 30.14], [122.09, 29.83], [121.94, 29.02], [121.68, 28.23], [121.13, 28.14], [120.4, 27.05], [119.59, 25.74], [118.66, 24.55], [117.28, 23.62], [115.89, 22.78], [114.76, 22.67], [114.15, 22.22], [113.81, 22.55], [113.24, 22.05], [111.84, 21.55], [110.79, 21.4], [110.44, 20.34], [109.89, 20.28], [109.63, 21.01], [109.86, 21.4], [108.52, 21.72], [108.05, 21.55], [107.04, 21.81], [106.57, 22.22], [106.73, 22.79], [105.81, 22.98], [105.33, 23.35], [104.48, 22.82], [103.5, 22.7], [102.71, 22.71], [102.17, 22.46], [101.65, 22.32], [101.8, 21.17], [101.27, 21.2], [101.18, 21.44], [101.15, 21.85], [100.42, 21.56], [99.98, 21.74], [99.24, 22.12], [99.53, 22.95], [98.9, 23.14], [98.66, 24.06], [97.6, 23.9], [97.72, 25.08], [98.67, 25.92], [98.71, 26.74], [98.68, 27.51], [98.25, 27.75], [97.91, 28.34], [97.33, 28.26], [96.25, 28.41], [96.59, 28.83], [96.12, 29.45], [95.4, 29.03], [94.57, 29.28], [93.41, 28.64], [92.5, 27.9], [91.7, 27.77], [91.26, 28.04], [90.73, 28.06], [90.02, 28.3], [89.48, 28.04], [88.81, 27.3], [88.73, 28.09], [88.12, 27.88], [86.95, 27.97], [85.82, 28.2], [85.01, 28.64], [84.23, 28.84], [83.9, 29.32], [83.34, 29.46], [82.33, 30.12], [81.53, 30.42], [81.11, 30.18], [79.72, 30.88], [78.74, 31.52], [78.46, 32.62], [79.18, 32.48], [79.21, 32.99], [78.81, 33.51], [78.91, 34.32], [77.84, 35.49], [76.19, 35.9], [75.9, 36.67], [75.16, 37.13], [74.98, 37.42], [74.83, 37.99], [74.86, 38.38], [74.26, 38.61], [73.93, 38.51], [73.68, 39.43], [73.96, 39.66], [73.82, 39.89], [74.78, 40.37], [75.47, 40.56], [76.53, 40.43], [76.9, 41.07], [78.19, 41.19], [78.54, 41.58], [80.12, 42.12], [80.26, 42.35]]]}
HANDLERS = {
    'netmap': (sample_localmap, plot_localmap),
}


if __name__ == "__main__":
    main()
