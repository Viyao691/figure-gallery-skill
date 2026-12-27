"""N121 · 不同稀疏度下的节点行为
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://doi.org/10.1371/journal.pcbi.1007557.g004

python N121.py --write-example demo.json
python N121.py --data demo.json --out result --format svg pdf png
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib import colors, patches, rc_context
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator

INK, GRID, PAPER = "#243344", "#d6dee4", "#ffffff"
STYLE = {"font.family": ["DejaVu Sans", "Microsoft YaHei"] if sys.platform == "win32" else ["DejaVu Sans"],
         "font.size": 7.5, "axes.linewidth": .65, "axes.edgecolor": INK,
         "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
         "xtick.major.width": .55, "ytick.major.width": .55,
         "xtick.major.size": 2.4, "ytick.major.size": 2.4,
         "svg.fonttype": "none", "pdf.fonttype": 42, "ps.fonttype": 42,
         "lines.solid_capstyle": "round", "legend.frameon": False}


ID = 'N121'
SEED = 121
PALETTE = ['#44425C', '#6E788B', '#9DB7BB', '#FFF8DA']
SIZE = (9.079, 3.5)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'links', (0.05397, 0.185714, 0.262842, 0.737143)),
    ('b', 'links', (0.387303, 0.185714, 0.262842, 0.737143)),
    ('c', 'links', (0.720637, 0.185714, 0.262842, 0.737143)),
]
MARKS = None
PROJECTION = {}
IMAGE_PANELS = []


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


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


def sample_stationset(kind, rng, i):
    theta = np.arange(34) * np.pi / 17
    p = rng.uniform(0.07, 0.93, (34, 2)) if i < 2 else np.c_[0.5 + 0.44 * np.cos(theta), 0.5 + 0.44 * np.sin(theta)]
    h = np.linalg.norm(p[:, None] - p[None, :], axis=2)
    e = [(j, int(k)) for j in range(len(p)) for k in np.argsort(h[j])[1:3 + i] if i < 2 or j % 3]
    if i == 2:
        e.extend(rng.integers(0, len(p), (32, 2)))
    return dict(xy=p, edges=e, filled=rng.choice(len(p), 15, replace=False), size=24 if i < 2 else 5)
    if kind == 'corridor':
        pts = [(0.5, y) for y in np.linspace(0.05, 0.95, 9)] + [(0.12, 0.12), (0.12, 0.8)]
        links = [(j, j + 1) for j in range(8)]
        bypass = [(j, j + 2) for j in range(7)] + [(9, 0), (9, 2), (10, 6), (10, 8)]
        return dict(xy=pts, edges=links, filled=[0, 8], size=54, hubs=[9, 10], bypass=bypass)
    pts = [(x, 0.47) for x in np.linspace(0.05, 0.95, 9)] + [(0.5, y) for y in [0.11, 0.29, 0.65, 0.83]]
    pts.extend([(0.275, 0.87), (0.725, 0.87)])
    links = [(j, j + 1) for j in range(8)] + [(9, 10), (10, 4), (4, 11), (11, 12)]
    bypass = []
    for j, v in enumerate((0.16, 0.275, 0.39, 0.61, 0.725, 0.84)):
        pts.append((v, 0.66))
        bypass.extend([(j + 15, j + 1 + (j >= 3)), (j + 15, 13 + j // 3)])
    return dict(xy=pts, edges=links, filled=[1, 7], size=60, bypass=bypass, hubs=[13, 14], bus=list(range(15, 21)))


def plot_stationset(ax, d, kind):
    schematic(ax)
    pts = np.array(d['xy'])
    if kind == 'links':
        ax.set_aspect('equal')
    for a, b in d['edges']:
        ax.plot(*pts[[a, b]].T, c='#969897', lw=0.46, zorder=1)
    for i, (a, b) in enumerate(d.get('bypass', [])):
        for t in [-0.44, 0.44] if kind == 'corridor' else [0]:
            ax.add_patch(patches.FancyArrowPatch(pts[a], pts[b], arrowstyle='-', ls='--', color=['#ac343b', '#244e9a', '#97395b'][i % 3], lw=0.87, connectionstyle=f'arc3,rad={t}'))
    for j, p in enumerate(pts):
        hub = j in d.get('hubs', [])
        c = '#9a3055' if hub else '#2e2a43' if j in d['filled'] else PAPER
        ax.scatter(*p, marker='s' if j in d.get('bus', []) else 'o', s=d['size'] * (1.86 if hub else 1), ec='#1f1823', fc=c, lw=0.8, zorder=3)
        if d.get('labels'):
            ax.annotate(d['labels'][j], p, xytext=(5, 7), textcoords='offset points', fontsize=7, style='italic')
    if d.get('outline'):
        ax.add_patch(patches.Ellipse((0.642, 0.396), 0.235, 0.705, angle=34, lw=0.78, ec=INK, ls='--', fc='none'))
    if kind == 'branch':
        ax.legend(handles=[Line2D([0], [0], marker=m, ms=5, mec=INK, mfc=c, lw=0, label=l) for m, c, l in [('o', PAPER, 'Station'), ('s', PAPER, 'Bus stop'), ('o', '#9a3055', 'Hub')]], loc='lower center', ncol=3, fontsize=6)


HANDLERS = {
    'links': (sample_stationset, plot_stationset),
}


if __name__ == "__main__":
    main()
