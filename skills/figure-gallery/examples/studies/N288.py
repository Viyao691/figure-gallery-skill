"""N288 · 同一组出行记录的两种方向性
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-024-48909-7/figures/1

python N288.py --write-example demo.json
python N288.py --data demo.json --out result --format svg pdf png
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


ID = 'N288'
SEED = 288
PALETTE = ['#5C8ECB', '#5DB67B', '#BD1A23', '#0E6BA4']
SIZE = (6.9, 6.19)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'table', (0.050725, 0.792001, 0.181998, 0.164382)),
    ('b', 'network', (0.044928, 0.519385, 0.202288, 0.196691)),
    ('c', 'network', (0.044928, 0.269385, 0.202288, 0.196691)),
    ('d', 'network', (0.044928, 0.051694, 0.202288, 0.164382)),
    ('e', 'routes', (0.31968, 0.550078, 0.295957, 0.415997)),
    ('f', 'routes', (0.31968, 0.082387, 0.295957, 0.383689)),
    ('g', 'tracks', (0.688101, 0.550078, 0.295957, 0.415997)),
    ('h', 'tracks', (0.688101, 0.082387, 0.295957, 0.383689)),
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


def sample_matrix(kind, rng, i):
    if kind == 'matmul':
        return dict(left=rng.integers(1, 5, (4, 5)), right=rng.integers(1, 4, (5, 3)))
    m, n = {'table': (5, 4), 'tokens': (2, 7), 'matrix': (6, 6), 'tiles': (7, 12), 'corr': (9, 9), 'triangle': (8, 8), 'timediff': (14, 30)}.get(kind, (6, 10))
    z = rng.random((m, n))
    if kind in ('corr', 'triangle'):
        z = np.corrcoef(z)
    elif kind == 'matrix':
        z = 0.22 * z + np.eye(n) * 0.8
        z = z / z.sum(axis=1, keepdims=True)
    elif kind == 'timediff':
        z = np.sin(np.linspace(0, 8, n)) + z - 0.5
    if kind in ('table', 'tokens'):
        z = [[f'{v:.2f}' for v in row] for row in z] if kind == 'table' else [names(n), [str(int(u * 10)) for u in z[0]]]
    return dict(values=z, columns=names(n), rows=names(m), annotate=kind in ('corr', 'matrix', 'triangle'))


def plot_matrix(ax, d, kind):
    if kind == 'matmul':
        schematic(ax)
        left, right = (np.asarray(d['left']), np.asarray(d['right']))
        for k, z in enumerate((left, right, left @ right)):
            inner = ax.inset_axes([k * 0.355, 0.12, 0.276, 0.77])
            inner.pcolormesh(z, edgecolor=PAPER, lw=0.7, cmap=scale())
            inner.invert_yaxis()
            inner.set_axis_off()
            for (r, c), v in np.ndenumerate(z):
                inner.text(c + 0.5, r + 0.5, f'{v:g}', ha='center', va='center', fontsize=6, color=INK if v < np.mean(z) else PAPER)
        for u, t in ((0.317, '×'), (0.675, '=')):
            ax.text(u, 0.5, t, fontsize=12, ha='center', va='center')
        return
    if kind in ('table', 'tokens'):
        schematic(ax)
        cells = ax.table(cellText=d['values'], colLabels=d['columns'] if kind == 'table' else None, bbox=[0, 0.02, 1, 0.96], cellLoc='center')
        cells.auto_set_font_size(False)
        cells.set_fontsize(5.2 if small(ax) else 7)
        for (r, c), cell in cells.get_celld().items():
            cell.set_edgecolor(PAPER)
            cell.set_facecolor(blend(color(c if kind == 'tokens' else 0), PAPER, 0.52 if r == 0 else 0.87 + 0.07 * (r % 2)))
        return
    z = np.asarray(d['values'], float)
    m, n = z.shape
    if kind == 'triangle':
        z = np.ma.array(z, mask=np.triu(np.ones_like(z), 1))
    div = kind in ('corr', 'triangle', 'timediff') or z.min() < 0 < z.max()
    limit = float(np.max(np.abs(z)))
    cmap = scale(div)
    im = ax.pcolormesh(z, cmap=cmap, edgecolors='none' if kind == 'timediff' or n > 16 else PAPER, linewidth=0.35, vmin=d.get('min', -limit if div else 0), vmax=d.get('max', limit))
    ax.invert_yaxis()
    if kind != 'timediff':
        sx = max(1, int(np.ceil(n / (9 if small(ax) else 16))))
        sy = max(1, int(np.ceil(m / (10 if small(ax) else 17))))
        ax.set_xticks(np.arange(n)[::sx] + 0.5, d['columns'][::sx])
        ax.set_yticks(np.arange(m)[::sy] + 0.5, d['rows'][::sy])
        ax.tick_params(length=0, labelsize=5.5 if small(ax) else 6.5)
    if d.get('strip'):
        ax.set_axis_off()
    if d.get('bar'):
        bar = ax.inset_axes([1.025, 0, 0.027, 1])
        cb = ax.figure.colorbar(im, cax=bar)
        cb.solids.set_rasterized(False)
        cb.ax.tick_params(labelsize=4.6, length=1, pad=1)
    if d.get('bottomscale'):
        bar = ax.inset_axes([0, -0.15, 1, 0.042])
        cb = ax.figure.colorbar(im, cax=bar, orientation='horizontal')
        cb.solids.set_rasterized(False)
        cb.ax.tick_params(labelsize=5.2, length=1, pad=1)
    if d['annotate']:
        fs = min(7, ax.get_position().width * ax.figure.get_figwidth() * 22 / n)
        for r in range(m):
            for c in range(n):
                if np.ma.is_masked(z[r, c]):
                    continue
                rgba = im.cmap(im.norm(z[r, c]))
                ink = INK if np.dot(rgba[:3], [0.299, 0.587, 0.114]) > 0.56 else PAPER
                ax.text(c + 0.5, r + 0.5, format(z[r, c], d.get('fmt', '.2f')), color=ink, ha='center', va='center', fontsize=fs)
    ax.spines[:].set_visible(False)


def sample_region(kind, rng, i):
    if kind == 'region':
        a = np.linspace(0, 2 * np.pi, 151)
        shift = 0.0
        r = 0.388 + 0.052 * np.sin(7 * a + shift) + 0.036 * np.cos(4 * a + shift) + 0.021 * np.sin(17 * a) + 0.013 * np.cos(44 * a)
        outline = np.c_[0.5 + r * np.cos(a), 0.5 + r * np.sin(a)]
        count = 43
        gx, gy = np.meshgrid(np.linspace(-0.1, 1.1, count), np.linspace(-0.1, 1.1, count))
        grid = np.stack([gx, gy], -1) + np.random.default_rng(SEED).uniform(-0.38 / count, 0.38 / count, (count, count, 2))
        polys = np.stack([grid[:-1, :-1], grid[1:, :-1], grid[1:, 1:], grid[:-1, 1:]], axis=2).reshape(-1, 4, 2)
        poly = polys[Shape(outline).contains_points(polys.mean(axis=1), radius=0.15)]
        u, v = poly.mean(axis=1).T
        values = 0.42 * np.sin(u * 6 + i * 0.23) + 0.39 * np.cos(v * 7 - i * 0.33) + rng.normal(0, 0.2, len(poly))
        cmap = 'RdBu_r'
        return dict(polygons=poly, outline=outline, values=values, vmin=-1, vmax=1, colors=cmap)
    if kind == 'gridnet':
        count = 18
        nodes = np.random.default_rng(SEED).uniform(0.1, 1, (count, 2))
        dist = np.linalg.norm(nodes[None, :, :] - nodes[:, None, :], axis=2)
        edges = sorted({tuple(sorted((a, int(b)))) for a, v in enumerate(dist) for b in np.argsort(v)[1:4]})
        return dict(xy=nodes, edges=edges, capacity=rng.uniform(0.011, 0.043, len(nodes)), shares=rng.dirichlet([1, 2, 1], size=len(nodes)))
    paths = []
    count = 8
    for j in range(count):
        t = np.linspace(0, 1, 65)
        pts = np.c_[t, 0.45 + 0.22 * np.cos(t * 7 + i) + 0.23 * t + 0.04 * j] + rng.normal(0, 0.025, (len(t), 2))
        paths.append(dict(xy=pts))
    return dict(paths=paths)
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
    if kind in ('tracks', 'routes'):
        for j, s in enumerate(d['paths']):
            q = np.asarray(s['xy'])
            c = ['#134878', '#c75046', '#27948a', '#5089b4', '#aa6cae', '#c18b42'][j % 6]
            ax.plot(*q.T, lw=0.55, color=c, alpha=0.66)
            take = 10
            ax.scatter(*q[::take].T, s=5, fc=c, ec=PAPER, lw=0.3, zorder=3)
        ax.set(xticks=[], yticks=[])
        ax.spines[:].set_visible(False)
        return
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


HANDLERS = {
    'network': (sample_graph, plot_graph),
    'routes': (sample_region, plot_region),
    'table': (sample_matrix, plot_matrix),
    'tracks': (sample_region, plot_region),
}


if __name__ == "__main__":
    main()
