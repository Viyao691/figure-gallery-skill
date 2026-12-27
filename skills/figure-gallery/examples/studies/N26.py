"""N26 · 网络总览与四列路径分解
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.sciencedirect.com/science/article/pii/S1934590926002729

python N26.py --write-example demo.json
python N26.py --data demo.json --out result --format svg pdf png
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib import colors, patches, rc_context
from matplotlib.figure import Figure
from matplotlib.image import imread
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


ID = 'N26'
SEED = 26
PALETTE = ['#E7B9AA', '#F5DCD5', '#BA2B2F', '#429B7D']
SIZE = (6.9, 8.426)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'chord', (0.044928, 0.761077, 0.43913, 0.214001)),
    ('b', 'chord', (0.544928, 0.761077, 0.43913, 0.214001)),
    ('c', 'sankey', (0.044928, 0.457279, 0.43913, 0.264634)),
    ('d', 'sankey', (0.544928, 0.457279, 0.43913, 0.264634)),
    ('e', 'micro', (0.044928, 0.267406, 0.272464, 0.15071)),
    ('f', 'micro', (0.378261, 0.267406, 0.272464, 0.15071)),
    ('g', 'micro', (0.711594, 0.267406, 0.272464, 0.15071)),
    ('h', 'violin', (0.071014, 0.07714, 0.24058, 0.143982)),
    ('i', 'violin', (0.404348, 0.07714, 0.24058, 0.143982)),
    ('j', 'violin', (0.737681, 0.07714, 0.24058, 0.143982)),
]
MARKS = None
PROJECTION = {}
IMAGE_PANELS = ['micro']


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


def density(values, xs):
    y = np.asarray(values, float)
    spread = np.std(y)
    h = max(spread * len(y) ** (-.2), np.ptp(xs) / 100, 1e-9)
    counts, edges = np.histogram(y, bins=min(len(y), 250), density=False)
    centres = (edges[:-1] + edges[1:]) / 2
    return np.exp(-.5 * ((xs[:, None] - centres) / h) ** 2) @ counts / (len(y) * h * np.sqrt(2*np.pi))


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


def sample_distribution(kind, rng, i):
    m = 2 if kind in ('boxpairs', 'split', 'paired', 'pair') else 1
    count = 4 if kind in ('split', 'pair', 'paired') else 5
    count = count
    categories = names(count)
    d = dict(categories=categories, series=[], ylabel='Response')
    for j in range(m):
        groups = []
        for k in range(len(d['categories'])):
            n = max(18, 50 - k * 4) if kind not in ('pair', 'paired') else 12
            mu = 0.39 + 0.21 * np.sin(0.82 * k + 0.34 * i) + 0.09 * j
            if kind in ('pair', 'paired') and j:
                values = d['series'][0]['samples'][k] + rng.normal(0.09, 0.04, n)
            else:
                values = rng.normal(mu, 0.095, n).clip(0, 1)
            groups.append(values)
        d['series'].append(dict(name=names(m)[j], samples=groups))
    return d


def plot_distribution(ax, d, kind):
    horizontal = kind == 'rain'
    categories, series = (d['categories'], d['series'])
    n, m = (len(categories), len(series))
    ax.grid(axis='x' if horizontal else 'y', lw=0.45, color=GRID, alpha=0.8)
    if 'benchmark' in d:
        ax.axhline(d['benchmark'], ls='--', lw=0.8, color=color(0))
    if kind in ('pair', 'paired'):
        for j in range(n):
            vals = np.array([s['samples'][j] for s in series], dtype=float)
            pos = j + (np.arange(m) - (m - 1) * 0.5) * 0.76 / m
            ax.plot(pos, vals, color='#858c90', lw=0.55, zorder=1)
    handles = []
    for j, s in enumerate(series):
        if len(s['samples']) != n:
            raise ValueError('每组的样本列数须与 categories 一致')
        base = color(j)
        handles.append(patches.Patch(facecolor=blend(base, PAPER, 0.45), edgecolor=base, label=s['name']))
        for k, values in enumerate(s['samples']):
            y = np.asarray(values, float)
            c = base if m > 1 else color(k)
            pos = k + (j - (m - 1) * 0.5) * 0.76 / m
            if kind in ('pair', 'paired'):
                ax.scatter(np.full(len(y), pos), y, s=11, fc=c, ec=PAPER, lw=0.3, zorder=2)
            if kind in ('violin', 'split', 'rain'):
                low, mid, high = np.percentile(y, [25, 50, 75])
                axis = np.linspace(y.min(), y.max(), 110)
                curve = density(y, axis)
                width = 0.39 * curve / max(curve.max(), 1e-10)
                if horizontal:
                    ax.fill_between(axis, k + 0.07, k + 0.07 + width, color=c, alpha=0.66, lw=0)
                    ax.plot([low, high], [k, k], lw=2.8, color=c)
                    ax.scatter([mid], [k], color=INK, s=10, zorder=3)
                else:
                    left, right = (k - width, k + width) if kind == 'violin' else (k - width, k) if j == 0 else (k, k + width)
                    ax.fill_betweenx(axis, left, right, facecolor=blend(c, PAPER, 0.31), ec=c, lw=0.65)
                    off = k if kind == 'violin' else k + (-0.09 if j == 0 else 0.09)
                    ax.plot([off, off], [low, high], color=INK, lw=1.45)
                    ax.plot(off, mid, 'o', mfc=PAPER, mec=INK, ms=2.7, mew=0.5)
            if kind in ('box', 'boxes', 'boxpairs', 'boxdots'):
                ax.boxplot([y], positions=[pos], widths=0.51 / m, manage_ticks=False, patch_artist=True, boxprops={'fc': blend(c, PAPER, 0.4), 'ec': c, 'lw': 0.85}, medianprops={'color': INK, 'lw': 1}, capprops={'color': c, 'lw': 0.75}, whiskerprops={'color': c, 'lw': 0.75}, flierprops={'marker': 'o', 'markersize': 1.9, 'markeredgewidth': 0.4, 'markeredgecolor': c, 'markerfacecolor': 'none'})
                if d.get('show_n'):
                    ax.text(pos, 0.03, str(len(y)), transform=ax.get_xaxis_transform(), ha='center', fontsize=5.8)
            if kind in ('strip', 'bees', 'boxdots', 'rain'):
                y = np.sort(y)
                offsets = np.sin(np.arange(len(y)) * 2.39996)
                if kind == 'bees':
                    intensity = density(y, y)
                    offsets *= intensity / max(intensity.max(), 1e-10)
                jitter = 0.23 * offsets if kind in ('strip', 'bees') else 0.09 * offsets
                if horizontal:
                    xvals, yvals = (y, k - 0.16 + jitter)
                else:
                    xvals, yvals = (pos + jitter - 0, y)
                ax.scatter(xvals, yvals, s=4.6, facecolor=color(k), edgecolor=PAPER, lw=0.22, alpha=0.75, zorder=3)
                if kind in ('bees', 'strip'):
                    ax.plot([pos - 0.22, pos + 0.22], [np.median(y)] * 2, lw=1, color=INK)
    if horizontal:
        ax.set_yticks(range(n), categories)
        ax.set_ylim(-0.52, n - 0.45)
    else:
        ax.set_xticks(range(n), categories)
        ax.set_xlim(-0.56, n - 0.44)
    if m > 1 and (not small(ax)) and (PANELS[0][1] == kind):
        ax.legend(handles=handles, fontsize=6, loc='upper right', ncol=m, handlelength=1.25)


def sample_graph(kind, rng, i):
    if kind == 'tree':
        pts = [[0.5, 0.93], [0.28, 0.55], [0.72, 0.55], [0.17, 0.16], [0.39, 0.16], [0.61, 0.16], [0.83, 0.16]]
        edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
    elif kind in ('chain', 'bridge', 'shortcuts'):
        pts = []
        edges = []
        for j in range(3):
            u = 0.18 + 0.32 * j
            a = np.arange(6) * np.pi / 3
            pts.extend(zip(u + 0.126 * np.cos(a), 0.5 + 0.32 * np.sin(a)))
            edges += [(j * 6 + k, j * 6 + (k + 1) % 6) for k in range(6)]
        edges.extend([(0, 9), (6, 15)])
        if kind == 'chain':
            edges.extend([(1, 8), (11, 16)])
        if kind == 'shortcuts':
            edges.extend([(3, 12), (2, 13), (4, 6)])
    elif kind == 'markov':
        pts = [[0.5, 0.81], [0.16, 0.2], [0.84, 0.2]]
        edges = [(j, k) for j in range(3) for k in range(3)]
        return dict(xy=pts, labels=['G', 'S', 'D'], edges=edges, weights=[0.65, 0.25, 0.1, 0.15, 0.65, 0.2, 0.12, 0.26, 0.62])
    elif kind == 'transit':
        pts = [(x, y) for x in np.linspace(0.08, 0.92, 6) for y in np.linspace(0.08, 0.92, 6)]
        edges = [(k, k + 1) for k in range(36) if k % 6 != 5] + [(0, 6), (10, 16), (14, 20), (21, 27), (26, 32)]
    else:
        count = 42 if kind == 'radial' else 15 if kind == 'arcs' else 9
        angle = np.arange(count) * 2 * np.pi / count
        if kind == 'arcs':
            pts = np.column_stack((np.linspace(0.06, 0.94, count), np.full(count, 0.18)))
        else:
            pts = np.column_stack((0.5 + 0.39 * np.cos(angle), 0.5 + 0.39 * np.sin(angle)))
        if kind == 'radial':
            pts = np.vstack((pts, np.column_stack((0.5 + 0.22 * np.cos(angle[::3]), 0.5 + 0.22 * np.sin(angle[::3]))), [0.5, 0.5]))
            edges = [(count + j // 3, j) for j in range(count)] + [(len(pts) - 1, count + j) for j in range(count // 3)]
        else:
            edges = [(j, k) for j in range(count) for k in range(j + 1, count) if rng.random() < 0.34]
    data = dict(xy=pts, edges=edges, weights=rng.uniform(0.25, 1, len(edges)), labels=names(len(pts)))
    return data


def plot_graph(ax, d, kind):
    schematic(ax)
    pts = np.asarray(d['xy'], float)
    labels = d['labels']
    if 'caption' in d:
        pts[:, 0] = 0.32 + 0.68 * pts[:, 0]
        ax.text(0.01, 0.5, d['caption'], fontsize=8, ha='left', va='center', weight='medium')
    if kind in ('network', 'chord', 'radial', 'markov'):
        ax.set_aspect('equal')
    if kind == 'radial':
        for radius in (0.41, 0.435, 0.46):
            for j in range(42):
                a = 360 * j / 42
                ax.add_patch(patches.Wedge((0.5, 0.5), radius, a, a + 360 / 42, width=0.022, fc=color(j // 7 + int(radius * 40)), ec=PAPER, lw=0.16))
    for j, ((a, b), weight) in enumerate(zip(d['edges'], d['weights'])):
        p, q = (pts[a], pts[b])
        c = color(a)
        if kind == 'markov':
            if a == b:
                centre = p + [0, 0.081 if a == 0 else -0.081]
                ax.add_patch(patches.Circle(centre, 0.045, ec=INK, lw=0.68, fc='none'))
                loc = centre + np.array([0.08, 0])
            else:
                arrow(ax, p, q, INK, 0.52 + 0.98 * weight, 0.19, shrinkA=11, shrinkB=11)
                v = q - p
                loc = (p + q) / 2 + 0.114 * np.array([v[1], -v[0]])
            ax.text(*loc, f'{weight:.2f}', fontsize=6, ha='center', va='center', backgroundcolor=PAPER)
        elif kind == 'chord':
            path = Shape([p, [0.5, 0.5], q], [Shape.MOVETO, Shape.CURVE3, Shape.CURVE3])
            ax.add_patch(patches.PathPatch(path, ec=c, fc='none', lw=0.65 + 5 * weight, alpha=0.45))
        elif kind == 'arcs':
            centre = (p + q) / 2
            ax.add_patch(patches.Arc(centre, abs(q[0] - p[0]), 1.65 * abs(q[0] - p[0]), theta1=0, theta2=180, color=c, alpha=0.58, lw=0.4 + weight))
        else:
            c = color(a // 6) if kind == 'transit' else blend(INK, PAPER, 0.43)
            ax.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=0.43 + weight, alpha=0.82, zorder=1)
    for j, (p, label) in enumerate(zip(pts, labels)):
        c = color(j)
        radius = 200 if kind == 'markov' else 12 if kind in ('radial', 'transit') else 34 if small(ax) else 59
        ax.scatter(*p, s=radius, fc=c, ec=PAPER, lw=0.58, zorder=3)
        if kind in ('network', 'markov', 'chord') and len(pts) <= 14:
            ax.text(*p, label, fontsize=5.3 if kind != 'markov' else 7, ha='center', va='center', color=INK if np.mean(colors.to_rgb(c)) > 0.64 else PAPER, zorder=4)


def sample_ribbon(kind, rng, i):
    amounts = rng.integers(3, 20, size=(4, 5))
    paths = []
    for a, b in np.ndindex(amounts.shape):
        route = [f'A{a + 1}', f'D{b + 1}']
        if kind == 'alluvial':
            route[1:1] = [f'B{1 + (a + b) % 2}', f'C{1 + b % 3}']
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
                ax.text(xx[k], y - size / 2, label, ha='center', va='center', fontsize=5, bbox=dict(fc=PAPER, ec=INK, lw=0.42, pad=0.7), zorder=4)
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
            ax.add_patch(patches.PathPatch(curve, fc=c, alpha=0.5 if bypath else 0.56, ec=INK if bypath else PAPER, lw=0.33 if bypath else 0.22))


def sample_assets(kind,rng,i):
    return dict(image="",caption="",scale_pixels=None,scale_label="",slot=i)


def plot_assets(ax, d, kind):
    schematic(ax)
    if not d['image']:
        if not d['_demo']:
            raise ValueError('真实模式需要 image 文件路径，或在源码中移除该面板。')
        i = d['slot']
        if kind == 'micro':
            ax.add_patch(patches.Rectangle((0, 0), 1, 1, fc='#141521', ec='#333333', lw=0.56))
            hues = ['#c4c8cd', '#898f98', '#777e85']
            for j in range(3):
                theta = np.linspace(0, 2 * np.pi, 93)
                radius = 0.27 + 0.051 * np.sin(5 * theta + i) + 0.055 * np.cos(3 * theta + 1.3 * j) + 0.03 * j
                ax.fill(0.5 + radius * np.cos(theta), 0.5 + radius * np.sin(theta), color=hues[(j + i) % len(hues)], alpha=0.51, lw=0.6)
            ink = PAPER
        else:
            themes = {'N138': ('2d657e', 'coast', '78ab70'), 'N146': ('667448', 'tree', 'd19a49'), 'N147': ('55974b', 'forest', '29462c'), 'N148': ('47523a', 'person', 'e1b244'), 'N149': ('a8a19a', 'town', '847153'), 'N161': ('cbd7d1', 'device', '484e57'), 'N163': ('56494a', 'device', 'cf3846'), 'N192': ('faf9ee', 'tree', '698662'), 'N306': ('8ca8b4', 'ground', '6a814a'), 'N309': ('494338', 'walker', 'd94537'), 'N320': ('dededf', 'cube', '858174'), 'N324': ('274477', 'wheel', 'd04a5c'), 'N349': ('485564', 'device', '969aa0'), 'S41': ('758397', 'walker', '252a34'), 'S50': ('416744', 'device', 'ef7a36'), 'S51': ('53684a', 'river', 'adc1aa'), 'S71': ('519acb', 'wave', 'a2ccdf'), 'S74': ('fbfaf9', 'chip', '433932')}
            bg, icon, fill = themes.get(ID, ('dfe9eb', 'device', '446187'))
            ax.add_patch(patches.Rectangle((0, 0), 100, 100, fc='#' + bg, ec=INK, lw=0.45))
            ax.set(xlim=(0, 100), ylim=(100, 0))
            symbol(ax, icon, 7 + i % 3 * 4, 7, 79, 84, '#' + fill, '#e0b164')
            ink = PAPER
        ax.text(0.04, 0.06, 'DEMO', color=ink, fontsize=4.4 if small(ax) else 6.1, transform=ax.transAxes, weight='bold', bbox=dict(fc=INK if ink == PAPER else PAPER, ec='none', alpha=0.77, pad=0.48))
        return
    picture = imread(d['_root'] / d['image'])
    rows, cols = picture.shape[:2]
    ax.set(xlim=(0, cols), ylim=(0, rows))
    ax.imshow(picture, extent=[0, cols, 0, rows], origin='upper', cmap='gray', interpolation='none')
    if d.get('scale_pixels'):
        x = cols * 0.06
        ax.plot([x, x + d['scale_pixels']], [rows * 0.08] * 2, color=PAPER, lw=2)
        ax.text(x, rows * 0.12, d['scale_label'], fontsize=6, color=PAPER)
    if d.get('caption'):
        ax.text(0.04, 0.96, d['caption'], transform=ax.transAxes, va='top', fontsize=6, color=PAPER)


def symbol(ax,kind,x,y,w,h,c,accent):
    """在矩形内绘制一个图元，坐标原点在左上方。"""
    from matplotlib.transforms import Affine2D
    tr=Affine2D().scale(w,h).translate(x,y)+ax.transData
    def block(a,b,u,v,fill,stroke="none",lw=.6):
        ax.add_patch(patches.Rectangle((a,b),u,v,facecolor=fill,edgecolor=stroke,lw=lw,transform=tr))
    def dot(a,b,r,fill,ec="none",lw=.55):
        ax.add_patch(patches.Circle((a,b),r,fc=fill,ec=ec,lw=lw,transform=tr))
    def poly(points,fill,edge="none",lw=.5):
        ax.add_patch(patches.Polygon(points,facecolor=fill,edgecolor=edge,lw=lw,transform=tr))
    def line(points,tone=INK,lw=.7,ls="-"):
        ax.plot(*np.asarray(points).T,c=tone,lw=lw,ls=ls,transform=tr,clip_on=True)
    soft=blend(c,PAPER,.76)
    shade=blend(c,INK,.36)
    if kind in ("box","round","solid","frame"):
        ax.add_patch(patches.FancyBboxPatch((0,0),1,1,boxstyle="round,pad=0,rounding_size="+(".115" if kind=="round" else ".012"),
                     fc=c if kind=="solid" else "none" if kind=="frame" else soft,ec=shade,lw=.76,transform=tr))
    elif kind in ("disc","hub","orbit","wheel","sun","cell","lens"):
        dot(.5,.5,.467,soft if kind!="orbit" else "none",shade,.86)
        if kind=="wheel":
            for j in range(6):
                ax.add_patch(patches.Wedge((.5,.5),.461,60*j,60*(j+1),width=.20,
                             fc=blend([accent,c,"#f1ca8a"][j%3],PAPER,.69),ec=shade,lw=.49,transform=tr))
                a=np.pi*(j+.5)/3
                dot(.5+.35*np.cos(a),.5+.35*np.sin(a),.044,c,PAPER)
        if kind in ("cell","lens","hub"):
            dot(.5,.5,.41,blend(c,PAPER,.91),c)
            for j in range(15):
                a=j*2.4
                r=.115+.233*(j%5)/4
                dot(.5+r*np.cos(a),.5+r*np.sin(a),.046 if kind!="lens" else .025,[accent,c,soft][j%3],shade,.21)
            if kind=="cell": dot(.45,.52,.115,accent,shade)
        if kind=="sun":
            dot(.5,.5,.31,c)
            for a in np.arange(12)*np.pi/6:
                line([(.5+.32*np.cos(a),.5+.32*np.sin(a)),(.5+.49*np.cos(a),.5+.49*np.sin(a))],shade,.9)
    elif kind in ("hex","diamond","triangle"):
        m={"hex":6,"diamond":4,"triangle":3}[kind]
        a=np.arange(m)*np.pi*2/m-np.pi/2
        poly(np.c_[.5+.48*np.cos(a),.5+.49*np.sin(a)],soft,shade,.8)
    elif kind in ("graph","mesh","cluster","nodegrid"):
        count=6 if kind=="graph" else 13 if kind=="cluster" else 16
        if kind in ("mesh","nodegrid"):
            p=np.array([(.115+j%4*.25,.115+j//4*.25) for j in range(count)])
        else:
            t=np.arange(count)*2.4
            r=np.linspace(.06,.45,count)
            p=np.c_[.5+r*np.cos(t),.5+r*np.sin(t)]
        for j,p0 in enumerate(p):
            for k in np.argsort(np.linalg.norm(p-p0,axis=1))[1:4]:
                if j<k: line([p0,p[k]],shade,.65)
        for j,p0 in enumerate(p): dot(*p0,.047 if count>6 else .072,c if j%3 else accent,shade)
    elif kind in ("wave","curve","spectrum","bands"):
        u=np.linspace(.04,.97,106)
        line([(.04,.04),(.04,.94),(.98,.94)],INK,.65)
        for j in range(3):
            if kind=="spectrum":
                v=.9-.2*j-.34*np.maximum(np.cos(u*(28+3*j)),0)**9
            elif kind=="wave":
                v=.22+j*.28+.093*np.sin(u*24+2*j)*np.cos(u*7)
            else:
                v=.9-.68*np.minimum(1,(u+.13)**(1+j))
            if kind=="bands": ax.fill_between(u,v-.06,v+.06,color=[c,shade,accent][j],lw=0,alpha=.26,transform=tr)
            line(np.c_[u,v],[c,accent,shade][j],.92)
    elif kind in ("grid","bars","table","heat"):
        if kind=="bars":
            for j in range(9):
                v=.18+.6*np.sin(j*.87+.33)**2
                block(.06+j*.097,.92-v,.077,v,[c,accent,shade][j%3])
            line([(.04,.05),(.04,.92),(.97,.92)])
        else:
            for j in range(6):
                for k in range(7):
                    fc=blend(c,accent,.5+.49*np.sin(5*j+k)) if kind=="heat" else shade if j==0 else blend(c,PAPER,.92-.16*(k%2))
                    block(k/7,j/6,1/7,1/6,fc,PAPER,.41)
                    if kind=="table": line([(k/7+.029,j/6+.083),(k/7+.112,j/6+.083)],PAPER if j==0 else INK,.4)
    elif kind in ("tank","film","stack","chip","cube","slab"):
        if kind=="tank":
            block(.075,.14,.85,.78,soft,shade)
            block(.085,.43,.83,.48,blend(c,PAPER,.4))
            for u in (.19,.74):
                block(u,.04,.06,.77,shade,INK)
            for j in range(26): dot(.29+.403*((j*.62)%1),.45+.4*((j*.51)%1),.016,accent)
        else:
            depth=4 if kind in ("film","stack") else 1
            for k in range(depth-1,-1,-1):
                v=k*.15+(.15 if depth==1 else 0)
                p=np.array([[.02,.26],[.58,.04],[.99,.18],[.42,.43]])+[0,v]
                tone=[c,accent,soft,shade][k%4]
                dy=.36 if kind=="cube" else .065
                poly([p[0],p[3],p[3]+[0,dy],p[0]+[0,dy]],blend(tone,INK,.33),INK,.22)
                poly([p[3],p[2],p[2]+[0,dy],p[3]+[0,dy]],blend(tone,INK,.56),INK,.22)
                poly(p,tone,shade,.48)
                if kind=="chip":
                    for q in range(7):
                        a=p[0]+(p[3]-p[0])*(q+.5)/7
                        line([a,a+np.array([.52,-.206])],"#ecc67a",1.2)
            if kind=="film":
                for j in range(15):
                    dot(.2+.56*((j*.67)%1),.15+.13*((j*.42)%1),.021,shade)
    elif kind in ("person","walker","seat"):
        dot(.49,.147,.093,soft,shade)
        poly([(.36,.28),(.64,.28),(.61,.58),(.39,.58)],c,shade)
        for sign in (-1,1):
            line([(.5+.13*sign,.3),(.5+.24*sign,.49),(.5+.3*sign,.58)],shade,1.52)
            line([(.5+.06*sign,.58),(.5+.105*sign,.75),(.5+.19*sign,.957)],shade,2.06)
        if kind=="seat":
            dot(.49,.72,.216,"none",INK,1.4)
            line([(.26,.38),(.34,.68),(.73,.68),(.83,.89)],accent,1.53)
    elif kind in ("tree","forest","farm"):
        for j in range(1 if kind=="tree" else 7):
            a=.5 if kind=="tree" else .09+.135*j
            r=.19 if kind=="tree" else .069
            b=.45 if kind=="tree" else .32+.078*np.sin(j)
            block(a-.104*r,b,.208*r,.88-b,"#77462b")
            for q in range(5):
                dot(a+r*.84*np.cos(1.24*q),b+r*.63*np.sin(1.24*q),r,[c,shade,c,soft,c][q%5])
            if kind=="tree":
                for q in range(7):
                    line([(a,.78),(.25+.09*q,.923),(.126+.134*q,.97)],"#76401e",.76)
    elif kind in ("town","plant","house"):
        for j in range(5 if kind!="house" else 1):
            a=.07+j*.177
            v=.17+.35*np.sin(j+1)**2
            width=.16 if kind!="house" else .81
            block(a,v,width,.91-v,[c,shade,soft][j%3],shade,.5)
            for q in range(3):
                block(a+.12*width,v+.1*q+.053,width*.74,.043,accent)
        if kind=="plant":
            block(.69,.06,.067,.54,shade)
            for k in range(4): block(.69,.13*k+.06,.067,.047,accent)
        if kind=="house":
            poly([(.04,.47),(.48,.11),(.92,.47)],accent,shade)
    elif kind in ("car","bus","device"):
        block(.073,.34,.84,.396,c,shade)
        block(.185,.128,.52,.324,soft,shade)
        if kind=="device":
            block(.22,.17,.45,.47,INK)
            line([(.23,.49),(.35,.49),(.42,.29),(.46,.54),(.51,.41),(.65,.41)],accent,.9)
        else:
            for u in (.26,.73): dot(u,.76,.123,INK)
    elif kind in ("road","coast","earth","river","ground","water","sky"):
        if kind=="road":
            line([(.62,-.14),(.17,.36),(.12,.48),(.18,.63),(.69,1.06)],"#343d4e",30)
            line([(.62,-.14),(.17,.36),(.12,.48),(.18,.63),(.69,1.06)],PAPER,.88,"--")
        elif kind=="river":
            t=np.linspace(.02,.99,80)
            line(np.c_[.42+.22*np.cos(7*t)+.08*np.sin(t*13),t],c,10)
        elif kind=="sky":
            for j in range(28):
                block(0,j/28,1,1.04/28,blend(c,PAPER,j/32))
        elif kind=="water":
            block(0,.06,1,.94,c)
            for j in range(7):
                u=np.linspace(.04,.96,60)
                line(np.c_[u,.14+.12*j+.035*np.sin(24*u+2*j)],soft,.48)
        else:
            u=np.linspace(0,1,56)
            t=.12+.64*u+.105*np.sin(8*u+.45)+.04*np.sin(u*22)
            if kind=="coast":
                block(0,.29,1,.71,accent)
                poly([(0,0),*zip(u,t),(1,1),(0,1)],"#937252")
                line(np.c_[u,t],c,4.1)
            else:
                block(0,0,1,1,accent)
                for j in range(4):
                    line(np.c_[u,.16+j*.177+.047*np.sin(u*15+j*.55)],soft,.64)
                block(0,.01,1,.096,c)
    elif kind=="barrier":
        line([(.02,.23),(.21,.7),(.49,.45),(.74,.84),(.99,.6)],INK,2.8)
        line([(.02,.23),(.21,.7),(.49,.45),(.74,.84),(.99,.6)],c,1.7)
    elif kind in ("path","filter","hourglass"):
        if kind=="hourglass":
            poly([(.12,.06),(.88,.06),(.49,.5),(.86,.92),(.14,.92),(.51,.5)],soft,shade,.8)
            poly([(.27,.218),(.73,.218),(.5,.504)],c)
            poly([(.198,.89),(.51,.735),(.802,.89)],accent)
            line([(.5,.49),(.5,.77)],c,.6)
        else:
            for j in range(6):
                v=.12+j*.15
                line([(.01,v),(.43,.5+(v-.5)*.24),(.76,.5-(v-.5)*.6),(.99,.5-(v-.5)*.77)],c,.76)
            for a in (.42,.77): ax.add_patch(patches.Ellipse((a,.5),.082,.82,fc=soft,ec=shade,lw=.65,alpha=.65,transform=tr))


HANDLERS = {
    'chord': (sample_graph, plot_graph),
    'micro': (sample_assets, plot_assets),
    'sankey': (sample_ribbon, plot_ribbon),
    'violin': (sample_distribution, plot_distribution),
}


if __name__ == "__main__":
    main()
