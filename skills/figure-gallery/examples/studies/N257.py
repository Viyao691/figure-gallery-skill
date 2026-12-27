"""N257 · 区域能源流向与协同收益
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-023-06180-8/figures/4

python N257.py --write-example demo.json
python N257.py --data demo.json --out result --format svg pdf png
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


ID = 'N257'
SEED = 257
PALETTE = ['#FF8989', '#FFE0E0', '#A7FFFF', '#85A3FF']
SIZE = (7.76, 4.414)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'trend', (0.063144, 0.601943, 0.167526, 0.336892)),
    ('b', 'region', (0.039948, 0.072493, 0.195876, 0.379934)),
    ('c', 'decay', (0.313144, 0.601943, 0.167526, 0.336892)),
    ('d', 'fan', (0.313144, 0.147251, 0.167526, 0.291584)),
    ('e', 'chord', (0.539948, 0.072493, 0.445876, 0.879934)),
]
MARKS = None
PROJECTION = {}
IMAGE_PANELS = []


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def scale(diverging=False, dark=False):
    stops = [INK, color(1), color(0), "#ffd677", PAPER] if dark else (
        [color(0), "#f6f7f6", color(1)] if diverging else ["#f6f8f9", blend(color(0)), color(0), blend(color(0), INK, .65)])
    return colors.LinearSegmentedColormap.from_list("local", stops)


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def legend(ax, columns=2):
    if small(ax):
        return
    handles, labels = ax.get_legend_handles_labels()
    if handles and len(handles) <= 6:
        ax.legend(loc="best", ncol=columns, fontsize=5.8, handlelength=1.3,
                  borderaxespad=.3, labelspacing=.3, columnspacing=.8, handletextpad=.45)


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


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


def sample_lines(kind, rng, i):
    n = 110 if kind in ('events', 'signal', 'ensemble', 'band', 'windows') else 38
    t = np.linspace(0, 1, n)
    k = {'signal': 5, 'step': 3, 'sigmoid': 6, 'residual': 2, 'fan': 4, 'ensemble': 13, 'tail': 1, 'events': 1, 'peak': 1, 'band': 1, 'error': 1, 'windows': 2}.get(kind, 3)
    k = k
    k = k
    d = dict(x=t, series=[], xlabel='Time', ylabel='Value')
    if kind in ('events', 'intervene'):
        d['events'] = [0.2, 0.43, 0.72, 0.82] if kind == 'events' else [0.44]
    if kind in ('windows', 'phases'):
        d['spans'] = [[0.08, 0.21], [0.42, 0.56], [0.75, 0.89]]
    if kind == 'tail':
        d.update(x=t * n + 1, xlabel='Rank', ylabel='Frequency', marks=[3, 14, 28])
    if kind == 'fan':
        d['split'] = 0.46
    for j, label in enumerate(names(k)):
        noise = rng.normal(0, 0.033, n)
        z = 0.42 + 0.1 * j + 0.16 * np.sin(10 * t + 0.6 * j) + noise
        if kind == 'trend':
            z = (0.3 + j * 0.15) * t + 0.15 + np.cumsum(noise) * 0.25
        elif kind == 'band':
            z = 0.25 + 0.35 * t + 0.12 * np.sin(7 * t + i) + noise * 0.65
        elif kind in ('peak', 'peaks', 'error'):
            z = 0.02 + 0.5 * np.exp(-((t - 0.33 - 0.12 * j) / 0.055) ** 2) + np.abs(noise) * 2
        elif kind == 'signal':
            z = np.sin(t * 29 + 0.6 * j) * 0.14 + noise + j + 0.5 * np.exp(-((t - 0.58) / 0.016) ** 2)
        elif kind == 'cum':
            z = np.cumsum(np.abs(noise) + 0.01 * j)
        elif kind == 'step':
            z = np.cumprod(1 - rng.choice([0.0, 0.035 + j * 0.02], n, p=[0.55, 0.45]))
        elif kind == 'intervene':
            z = j * 0.17 + np.where(t < 0.44, 0.32, 0.32 + (0.33 - 0.16 * j) * np.exp(-4 * (t - 0.44))) + noise
        elif kind == 'residual':
            z = np.exp(-t * 2) * np.sin(11 * t + j) * 0.15 + noise
        elif kind == 'windows':
            z = 0.52 + 0.32 * np.sin(6 * np.pi * t + j * np.pi)
        elif kind == 'sigmoid':
            z = 1 / (1 + np.exp(-(6 + 2 * j if i else 10) * (t - (0.5 if i else 0.35 + 0.06 * j))))
        elif kind == 'fan':
            z = 0.18 + 0.19 * t + 0.04 * np.sin(10 * t) + np.maximum(0, t - 0.46) * (0.55 * j - 0.3)
        elif kind == 'ensemble':
            z = 0.2 + 0.53 * (1 - np.exp(-4 * t)) + 0.28 * np.cumsum(noise) * np.exp(-t) + 0.4 * noise
        elif kind == 'decay':
            z = 0.1 + (0.85 - j * 0.08) * np.exp(-(2 + j * 1.9) * t)
        elif kind == 'tail':
            z = 1 / (1 + t * n) ** 1.08
        elif kind == 'response':
            z = 0.09 + (0.75 - 0.11 * j) * (1 - np.exp(-6 * t)) - 0.2 * t ** 2
        s = dict(name=label, y=z)
        if kind in ('band', 'intervene', 'fan', 'error'):
            err = 0.07 + 0.025 * np.cos(12 * t) if kind != 'fan' else 0.25 * np.maximum(0, t - 0.46)
            s.update(lower=z - err, upper=z + err)
        d['series'].append(s)
    return d


def plot_lines(ax, d, kind):
    x = np.asarray(d['x'], float)
    series = d['series']
    ax.grid(axis='y', lw=0.42, color=GRID, alpha=0.85)
    for start, end in d.get('spans', []):
        ax.axvspan(start, end, fc=color(0), alpha=0.28, lw=0)
    for k, pos in enumerate(d.get('events', [])):
        ax.axvline(pos, color=INK, ls='--', lw=0.7)
    if kind == 'residual':
        ax.axhline(0, color=INK, lw=0.7)
    if kind == 'fan':
        ax.axvline(d['split'], ls=':', lw=0.8, color=INK)
    for j, s in enumerate(series):
        y = np.asarray(s['y'], float)
        c = color(j)
        if kind == 'sigmoid':
            c = blend(color(0), PAPER, min(0.82, j / len(series)))
        if 'lower' in s:
            ax.fill_between(x, s['lower'], s['upper'], facecolor=c, alpha=0.19, lw=0)
        if kind == 'ensemble':
            ax.plot(x, y, color=blend(c, INK, 0.4), lw=0.55, alpha=0.29)
        elif kind in ('peak', 'peaks', 'error'):
            ax.vlines(x, 0, y, color=c, lw=0.6, alpha=0.8)
            ax.plot(x, y, color=c, label=s['name'], lw=0.9)
        elif kind == 'step':
            ax.step(x, y, where='post', color=c, label=s['name'], lw=1.25)
            if 'censored' in s:
                idx = np.asarray(s['censored'], int)
                ax.plot(x[idx], y[idx], '+', ms=3.2, color=c)
        else:
            ax.plot(x, y, color=c, label=s['name'], lw=0.9 if kind == 'signal' else 1.25, ls='--' if kind == 'windows' and j else '-', marker='o' if kind in ('residual', 'tail') else None, ms=2.4)
    if kind == 'tail':
        for pos in d['marks']:
            ax.axvline(pos, color=color(1), ls=':', lw=0.8)
    if kind == 'ensemble':
        ax.plot(x, np.mean([s['y'] for s in series], axis=0), color=INK, lw=1.4)
    if kind not in ('ensemble', 'sigmoid', 'windows', 'signal') and len(series) > 1:
        legend(ax)
    ax.margins(x=0.015)


def sample_region(kind, rng, i):
    if kind == 'region':
        rings = list(REGIONS.values())[(i - 0) % len(REGIONS)]
        pts = np.array(max(rings, key=len))
        outline = (pts - pts.min(axis=0)) / np.ptp(pts, axis=0)
        count = 43
        gx, gy = np.meshgrid(np.linspace(-0.1, 1.1, count), np.linspace(-0.1, 1.1, count))
        grid = np.stack([gx, gy], -1) + np.random.default_rng(SEED).uniform(-0.38 / count, 0.38 / count, (count, count, 2))
        polys = np.stack([grid[:-1, :-1], grid[1:, :-1], grid[1:, 1:], grid[:-1, 1:]], axis=2).reshape(-1, 4, 2)
        poly = polys[Shape(outline).contains_points(polys.mean(axis=1), radius=0.15)]
        u, v = poly.mean(axis=1).T
        values = 0.42 * np.sin(u * 6 + i * 0.23) + 0.39 * np.cos(v * 7 - i * 0.33) + rng.normal(0, 0.2, len(poly))
        cmap = 'Spectral_r'
        return dict(polygons=poly, outline=outline, values=values, vmin=-1, vmax=1, colors=cmap)
    if kind == 'gridnet':
        count = 18
        nodes = np.random.default_rng(SEED).uniform(0.1, 1, (count, 2))
        dist = np.linalg.norm(nodes[None, :, :] - nodes[:, None, :], axis=2)
        edges = sorted({tuple(sorted((a, int(b)))) for a, v in enumerate(dist) for b in np.argsort(v)[1:4]})
        return dict(xy=nodes, edges=edges, capacity=rng.uniform(0.011, 0.043, len(nodes)), shares=rng.dirichlet([1, 2, 1], size=len(nodes)))
    paths = []
    count = 11 if kind == 'cyclone' else 5
    for j in range(count):
        t = np.linspace(0, 1, 34)
        if kind == 'orbit':
            t = 2 * np.pi * t
            pts = np.column_stack([np.cos(t + j * 0.25), np.sin(t) * (0.3 + j * 0.14)])
        elif kind == 'cyclone':
            pts = np.column_stack([t + 0.28 * np.sin(4 * t), t * 0.74 + 0.05 * j]) + rng.normal(0, 0.011, (len(t), 2))
        else:
            pts = np.cumsum(rng.normal(0.015, 0.064, (18, 2)), axis=0)
        paths.append(dict(name=names(count)[j], xy=pts))
    return dict(paths=paths)


def plot_region(ax, d, kind):
    from matplotlib.collections import PolyCollection
    ax.set_aspect('equal', adjustable='datalim')
    if kind == 'region':
        if len(d['values']) != len(d['polygons']):
            raise ValueError('分区数量与数值数量不一致')
        art = PolyCollection(d['polygons'], array=np.asarray(d['values']), edgecolors='face' if 'outline' in d else PAPER, lw=0.22, cmap=d.get('colors', scale(True)), norm=colors.Normalize(d['vmin'], d['vmax']))
        ax.add_collection(art)
        if 'outline' in d:
            shape = patches.Polygon(d['outline'], fc='none', ec=INK, lw=0.6, zorder=3)
            ax.add_patch(shape)
            art.set_clip_path(shape)
            xx, yy = np.asarray(d['outline']).T
            ax.set(xlim=(xx.min() - 0.02, xx.max() + 0.02), ylim=(yy.min() - 0.02, yy.max() + 0.02))
            ax.set_aspect('equal', adjustable='box')
        else:
            ax.autoscale_view()
        ax.set_axis_off()
    elif kind == 'gridnet':
        pts = np.asarray(d['xy'])
        for a, b in d['edges']:
            ax.plot(*pts[[a, b]].T, color='#8d9d9d', lw=0.78, zorder=0)
        for pt, r, vals in zip(pts, d['capacity'], d['shares']):
            ang = np.r_[0, np.cumsum(vals)] * 360 / np.sum(vals)
            for j, (a, b) in enumerate(zip(ang, ang[1:])):
                ax.add_patch(patches.Wedge(pt, r, a, b, fc=color(j), ec=PAPER, lw=0.32))
        ax.autoscale_view()
        ax.set_axis_off()
    else:
        for j, s in enumerate(d['paths']):
            xy = np.asarray(s['xy'])
            ax.plot(*xy.T, lw=0.92, color=color(j), alpha=0.86)
            ax.scatter(*xy[[0, -1]].T, s=[5, 13], c=color(j), ec=PAPER, lw=0.4, zorder=2)
            if kind == 'routes':
                arrow(ax, xy[-2], xy[-1], color(j))
        if kind == 'orbit':
            ax.set_axis_off()
        else:
            ax.grid(color=GRID, lw=0.4)


def sample_graph(kind, rng, i):
    if kind == 'chord':
        return dict(labels=names(10), weights=rng.uniform(0.14, 0.94, (10, 10)))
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
    if kind == 'chord':
        ax.set_aspect('equal')
        w = np.asarray(d['weights'])
        n = len(w)
        for k, label in enumerate(d['labels']):
            lo = 360 * k / n
            c = ['#347bb2', '#ef8678'][k % 2]
            ax.add_patch(patches.Wedge((0.5, 0.5), 0.438, lo, lo + 360 / n - 2, width=0.043, fc=c, ec=PAPER, lw=0.6))
            t = np.deg2rad(lo + 180 / n)
            ax.text(0.5 + 0.47 * np.cos(t), 0.5 + 0.47 * np.sin(t), label, ha='center', va='center', fontsize=6)
            for q in np.argsort(w[k])[-3:]:
                if k == q:
                    continue
                u = (q + 0.5) * 2 * np.pi / n
                dy = 0.18 * w[k, q]
                points = np.array([[0.5 + 0.387 * np.cos(v), 0.5 + 0.387 * np.sin(v)] for v in [t - dy, u - dy, u + dy, t + dy]])
                p1, p2, p3, p4 = points
                curve = Shape([p1, [0.5, 0.5], p2, p3, [0.5, 0.5], p4, p1], [1, 3, 3, 2, 3, 3, 79])
                ax.add_patch(patches.PathPatch(curve, fc=c, alpha=0.46, lw=0.18, ec=PAPER))
        return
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


# Natural Earth 1:110m · 仅为示例外环，请用项目边界数据替换。
REGIONS = {'CHN': [[[109.48, 18.2], [108.66, 18.51], [108.63, 19.37], [109.12, 19.82], [110.21, 20.1], [110.79, 20.08], [111.01, 19.7], [110.57, 19.26], [110.34, 18.68], [109.48, 18.2]], [[80.26, 42.35], [80.18, 42.92], [80.87, 43.18], [79.97, 44.92], [81.95, 45.32], [82.46, 45.54], [83.18, 47.33], [85.16, 47], [85.72, 47.45], [85.77, 48.46], [86.6, 48.55], [87.36, 49.21], [87.75, 49.3], [88.01, 48.6], [88.85, 48.07], [90.28, 47.69], [90.97, 46.89], [90.59, 45.72], [90.95, 45.29], [92.13, 45.12], [93.48, 44.98], [94.69, 44.35], [95.31, 44.24], [95.76, 43.32], [96.35, 42.73], [97.45, 42.75], [99.52, 42.52], [100.85, 42.66], [101.83, 42.51], [103.31, 41.91], [104.52, 41.91], [104.96, 41.6], [106.13, 42.13], [107.74, 42.48], [109.24, 42.52], [110.41, 42.87], [111.13, 43.41], [111.83, 43.74], [111.67, 44.07], [111.35, 44.46], [111.87, 45.1], [112.44, 45.01], [113.46, 44.81], [114.46, 45.34], [115.99, 45.73], [116.72, 46.39], [117.42, 46.67], [118.87, 46.81], [119.66, 46.69], [119.77, 47.05], [118.87, 47.75], [118.06, 48.07], [117.3, 47.7], [116.31, 47.85], [115.74, 47.73], [115.49, 48.14], [116.19, 49.13], [116.68, 49.89], [117.88, 49.51], [119.29, 50.14], [119.28, 50.58], [120.18, 51.64], [120.74, 51.96], [120.73, 52.52], [120.18, 52.75], [121, 53.25], [122.25, 53.43], [123.57, 53.46], [125.07, 53.16], [125.95, 52.79], [126.56, 51.78], [126.94, 51.35], [127.29, 50.74], [127.66, 49.76], [129.4, 49.44], [130.58, 48.73], [130.99, 47.79], [132.51, 47.79], [133.37, 48.18], [135.03, 48.48], [134.5, 47.58], [134.11, 47.21], [133.77, 46.12], [133.1, 45.14], [131.88, 45.32], [131.03, 44.97], [131.29, 44.11], [131.14, 42.93], [130.63, 42.9], [130.64, 42.4], [129.99, 42.99], [129.6, 42.42], [128.05, 41.99], [128.21, 41.47], [127.34, 41.5], [126.87, 41.82], [126.18, 41.11], [125.08, 40.57], [124.27, 39.93], [122.87, 39.64], [122.13, 39.17], [121.05, 38.9], [121.59, 39.36], [121.38, 39.75], [122.17, 40.42], [121.64, 40.95], [120.77, 40.59], [119.64, 39.9], [119.02, 39.25], [118.04, 39.2], [117.53, 38.74], [118.06, 38.06], [118.88, 37.9], [118.91, 37.45], [119.7, 37.16], [120.82, 37.87], [121.71, 37.48], [122.36, 37.45], [122.52, 36.93], [121.1, 36.65], [120.64, 36.11], [119.66, 35.61], [119.15, 34.91], [120.23, 34.36], [120.62, 33.38], [121.23, 32.46], [121.91, 31.69], [121.89, 30.95], [121.26, 30.68], [121.5, 30.14], [122.09, 29.83], [121.94, 29.02], [121.68, 28.23], [121.13, 28.14], [120.4, 27.05], [119.59, 25.74], [118.66, 24.55], [117.28, 23.62], [115.89, 22.78], [114.76, 22.67], [114.15, 22.22], [113.81, 22.55], [113.24, 22.05], [111.84, 21.55], [110.79, 21.4], [110.44, 20.34], [109.89, 20.28], [109.63, 21.01], [109.86, 21.4], [108.52, 21.72], [108.05, 21.55], [107.04, 21.81], [106.57, 22.22], [106.73, 22.79], [105.81, 22.98], [105.33, 23.35], [104.48, 22.82], [103.5, 22.7], [102.71, 22.71], [102.17, 22.46], [101.65, 22.32], [101.8, 21.17], [101.27, 21.2], [101.18, 21.44], [101.15, 21.85], [100.42, 21.56], [99.98, 21.74], [99.24, 22.12], [99.53, 22.95], [98.9, 23.14], [98.66, 24.06], [97.6, 23.9], [97.72, 25.08], [98.67, 25.92], [98.71, 26.74], [98.68, 27.51], [98.25, 27.75], [97.91, 28.34], [97.33, 28.26], [96.25, 28.41], [96.59, 28.83], [96.12, 29.45], [95.4, 29.03], [94.57, 29.28], [93.41, 28.64], [92.5, 27.9], [91.7, 27.77], [91.26, 28.04], [90.73, 28.06], [90.02, 28.3], [89.48, 28.04], [88.81, 27.3], [88.73, 28.09], [88.12, 27.88], [86.95, 27.97], [85.82, 28.2], [85.01, 28.64], [84.23, 28.84], [83.9, 29.32], [83.34, 29.46], [82.33, 30.12], [81.53, 30.42], [81.11, 30.18], [79.72, 30.88], [78.74, 31.52], [78.46, 32.62], [79.18, 32.48], [79.21, 32.99], [78.81, 33.51], [78.91, 34.32], [77.84, 35.49], [76.19, 35.9], [75.9, 36.67], [75.16, 37.13], [74.98, 37.42], [74.83, 37.99], [74.86, 38.38], [74.26, 38.61], [73.93, 38.51], [73.68, 39.43], [73.96, 39.66], [73.82, 39.89], [74.78, 40.37], [75.47, 40.56], [76.53, 40.43], [76.9, 41.07], [78.19, 41.19], [78.54, 41.58], [80.12, 42.12], [80.26, 42.35]]]}
HANDLERS = {
    'chord': (sample_graph, plot_graph),
    'decay': (sample_lines, plot_lines),
    'fan': (sample_lines, plot_lines),
    'region': (sample_region, plot_region),
    'trend': (sample_lines, plot_lines),
}


if __name__ == "__main__":
    main()
