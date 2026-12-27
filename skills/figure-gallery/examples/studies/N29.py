"""N29 · 单一路径族的四轴带图
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.sciencedirect.com/science/article/pii/S1934590926002729

python N29.py --write-example demo.json
python N29.py --data demo.json --out result --format svg pdf png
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


ID = 'N29'
SEED = 29
PALETTE = ['#E1DEF1', '#B1ADC8', '#827E95', '#4D3E91']
SIZE = (5.45, 4.4098)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'alluvial', (0.065, 0.14, 0.893, 0.717)),
]
MARKS = [[]]
PROJECTION = {}
IMAGE_PANELS = []


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def sample_ribbon(kind, rng, i):
    paths = [dict(nodes=[f'Source {a + 1}', 'Hub', f'Group {c + 1}', f'End {b + 1}'], weight=int(rng.integers(2, 10))) for a, c, b in zip(rng.integers(0, 5, 94), rng.integers(0, 8, 94), rng.integers(0, 6, 94))]
    return dict(paths=sorted(paths, key=lambda v: v['nodes'][0]), title='Four-stage interactions\nSources, intermediates and targets', title_size=12)
    amounts = rng.integers(3, 20, size=(4, 5))
    paths = []
    for a, b in np.ndindex(amounts.shape):
        route = [f'A{a + 1}', f'D{b + 1}']
        if kind == 'alluvial':
            route[1:1] = ['Hub', f'C{1 + b % 3}']
        elif kind == 'sankey':
            route.insert(1, f'B{1 + (a + b) % 3}')
        paths.append(dict(nodes=route, weight=int(amounts[a, b])))
    return dict(paths=paths)


def plot_ribbon(ax, d, kind):
    schematic(ax)
    paths = d['paths']
    m = len(paths[0]['nodes'])
    layers = [list(dict.fromkeys((v['nodes'][j] for v in paths))) for j in range(m)]
    span = sum((p['weight'] for p in paths))
    if span <= 0 or any((p['weight'] < 0 or len(p['nodes']) != m for p in paths)):
        raise ValueError('路径列数须相同，权重非负且总量大于零')
    bypath = True
    scale_y = (0.86 if bypath else 0.76) / span
    xx = np.linspace(0.085, 0.915, m)
    positions = []
    for k, labels in enumerate(layers):
        y = 0.97 if len(labels) > 1 else 0.93 if bypath else 0.88
        level = {}
        for j, label in enumerate(labels):
            size = sum((v['weight'] for v in paths if v['nodes'][k] == label)) * scale_y
            level[label] = y
            if bypath:
                ax.add_patch(patches.Rectangle((xx[k] - 0.011, y - size), 0.022, size, fc=PAPER, ec=INK, lw=0.55, zorder=3))
                ax.text(xx[k], y - size / 2, label, ha='center', va='center', fontsize=9, bbox=dict(fc=PAPER, ec=INK, lw=0.42, pad=0.7), zorder=4)
                y -= size + 0.08 / max(1, len(labels) - 1)
                continue
            ax.add_patch(patches.Rectangle((xx[k] - 0.008, y - size), 0.016, size, fc=color(j), lw=0, zorder=3))
            align = 'right' if k == 0 else 'left'
            offset = -0.014 if k == 0 else 0.014
            ax.text(xx[k] + offset, y - size / 2, label, ha=align, va='center', fontsize=5.7 if small(ax) else 7, bbox=dict(fc=PAPER, alpha=0.75, ec='none', pad=0.35), zorder=4)
            y -= size + 0.18 / max(1, len(labels) - 1)
        positions.append(level)
    for k in range(m - 1):
        left, right = (positions[k].copy(), positions[k + 1].copy())
        x0, x1 = (xx[k], xx[k + 1])
        xm = (x0 + x1) / 2
        totals = {}
        for path in paths:
            pair = tuple(path['nodes'][k:k + 2])
            totals[pair] = totals.get(pair, 0) + path['weight']
        pairs = sorted(totals.items(), key=lambda item: (layers[k].index(item[0][0]), layers[k + 1].index(item[0][1])))
        if bypath:
            pairs = [(p['nodes'][k:k + 2], p['weight']) for p in paths]
            domain = max((p['weight'] for p in paths))
        for (a, b), weight in pairs:
            h = weight * scale_y
            y0, y1 = (left[a], right[b])
            left[a] -= h
            right[b] -= h
            curve = Shape([(x0, y0), (xm, y0), (xm, y1), (x1, y1), (x1, y1 - h), (xm, y1 - h), (xm, y0 - h), (x0, y0 - h), (x0, y0)], [Shape.MOVETO] + [Shape.CURVE4] * 3 + [Shape.LINETO] + [Shape.CURVE4] * 3 + [Shape.CLOSEPOLY])
            c = blend(color(layers[k].index(a)), color(layers[k + 1].index(b)), 0.42)
            c = blend(color(0), color(3), weight / domain)
            ax.add_patch(patches.PathPatch(curve, fc=c, alpha=0.5 if bypath else 0.56, ec=INK if bypath else PAPER, lw=0.33 if bypath else 0.22))
    bar = ax.inset_axes([0.26, -0.05, 0.35, 0.027])
    bar.pcolormesh(np.linspace(0, domain, 80)[None, :], cmap=colors.LinearSegmentedColormap.from_list('weights', [color(0), color(3)]))
    bar.set_xticks([0, 40, 80], [0, domain / 2, domain])
    bar.set_yticks([])
    bar.tick_params(length=0, labelsize=7)
    bar.set_ylabel('Weight', rotation=0, ha='right', va='center', fontsize=8, labelpad=7)


HANDLERS = {
    'alluvial': (sample_ribbon, plot_ribbon),
}


if __name__ == "__main__":
    main()
