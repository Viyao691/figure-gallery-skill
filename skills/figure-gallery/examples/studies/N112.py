"""N112 · 四类未来情景的分部门雷达图
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41560-025-01898-3/figures/3

python N112.py --write-example demo.json
python N112.py --data demo.json --out result --format svg pdf png
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib import colors, rc_context
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

INK, GRID, PAPER = "#243344", "#d6dee4", "#ffffff"
STYLE = {"font.family": ["DejaVu Sans", "Microsoft YaHei"] if sys.platform == "win32" else ["DejaVu Sans"],
         "font.size": 7.5, "axes.linewidth": .65, "axes.edgecolor": INK,
         "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
         "xtick.major.width": .55, "ytick.major.width": .55,
         "xtick.major.size": 2.4, "ytick.major.size": 2.4,
         "svg.fonttype": "none", "pdf.fonttype": 42, "ps.fonttype": 42,
         "lines.solid_capstyle": "round", "legend.frameon": False}


ID = 'N112'
SEED = 112
PALETTE = ['#DA7844', '#64449F', '#2475BD', '#55A84F']
SIZE = (8.2, 5.721)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'radar', (0.042683, 0.545445, 0.181707, 0.407361)),
    ('b', 'table', (0.292683, 0.545445, 0.181707, 0.407361)),
    ('c', 'radar', (0.542683, 0.545445, 0.181707, 0.407361)),
    ('d', 'table', (0.792683, 0.545445, 0.181707, 0.407361)),
    ('e', 'radar', (0.042683, 0.080403, 0.181707, 0.372404)),
    ('f', 'table', (0.292683, 0.080403, 0.181707, 0.372404)),
    ('g', 'radar', (0.542683, 0.080403, 0.181707, 0.372404)),
    ('h', 'table', (0.792683, 0.080403, 0.181707, 0.372404)),
]
MARKS = None
PROJECTION = {'radar': 'polar'}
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


def sample_polar(kind, rng, i):
    n = {'clock': 24, 'radar': 6, 'boundaryRose': 9, 'limits': 12}.get(kind, 10)
    n = 5
    series = [dict(name=label, values=rng.uniform(0.35, 1.5, n)) for label in names(3 if kind in ('radar', 'rose') else 1)]
    d = dict(categories=names(n) if kind != 'clock' else list(map(str, range(24))), series=series)
    if kind == 'clock' and False:
        d.update(hours=rng.uniform(0, 2 * np.pi, 7), size=rng.uniform(0.24, 0.8, 7))
    if kind == 'boundaryRose':
        d['boundary'] = 0.54
        d['series'][0]['values'] = rng.uniform(0.26, 0.72, n)
        d['series'][0]['values'][[0, 3, 4, 7]] = [0.94 + 0.1 * i, 1.24, 0.89, 0.92]
        d['levels'] = [0.45, 0.69, 0.91]
        return d
    if kind == 'limits':
        d['series'][0]['values'] = rng.uniform(0.01, 0.26, n)
        d['series'][0]['values'][[0, 4, 6, 8, 10]] = [[0.01, 0.48, 1.75][i], 0.59, 0.76, 0.43, 0.65]
        d['inside'] = rng.uniform(0.1, 0.75, n)
    if kind in ('limits', 'rose', 'boundaryRose'):
        d['boundary'] = 1.0
    return d


def plot_polar(ax, d, kind):
    labels = d['categories']
    n = len(labels)
    ang = np.arange(n) * 2 * np.pi / n
    width = 2 * np.pi / n
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.spines['polar'].set_visible(False)
    ax.grid(color=GRID, lw=0.55)
    ax.set_yticklabels([])
    step = 3 if kind == 'clock' else 1
    ax.set_xticks(ang[::step], labels[::step])
    ax.tick_params(labelsize=5.8, pad=0)
    series = d['series']
    if kind == 'boundaryRose':
        ax.set(ylim=(0, 1.45))
        for j, (low, high) in enumerate(zip([0] + list(d['levels']), list(d['levels']) + [np.inf])):
            vals = np.asarray(series[0]['values'])
            ax.bar(ang, np.clip(vals - low, 0, high - low), width=width * 0.99, bottom=low, fc=['#669b48', '#f1d421', '#f3a326', '#d7681d'][j], ec='none')
        theta = np.linspace(0, 2 * np.pi, 150)
        for a in ang - width * 0.5:
            ax.plot([a, a], [0, 1.37], c=INK, lw=0.82)
        for r in d['levels']:
            ax.plot(theta, [r] * 150, c=INK, lw=0.48)
        ax.grid(False)
        return
    if kind == 'limits':
        ax.set_ylim(0, 2.04)
        ax.grid(False)
    for j, s in enumerate(series):
        y = np.asarray(s['values'])
        if kind == 'radar':
            a = np.r_[ang, ang[0]]
            vals = np.r_[y, y[0]]
            ax.fill(a, vals, color=color(j), alpha=0.12)
            ax.plot(a, vals, 'o-', lw=0.98, ms=2.5, c=color(j), label=s['name'])
        elif kind == 'limits':
            edge = d['boundary']
            inner = np.asarray(d['inside'])
            ax.bar(ang, [0.28] * n, bottom=edge - 0.28, width=width, color='#7cab54', lw=0)
            ax.bar(ang, y, bottom=edge, width=width * 0.97, color='#c0003b', lw=0)
            ax.bar(ang, inner * 0.55, bottom=edge - 0.28 - inner * 0.55, width=width * 0.94, color='#bc1545', lw=0)
            for radius, c in ((0.76, '#276f42'), (0.98, '#285c2c'), (0.69, '#24643c')):
                ax.plot(np.linspace(0, 2 * np.pi, 125), [radius] * 125, c=c, lw=1.15)
        else:
            dx = width / len(series)
            pos = ang + dx * (j - (len(series) - 1) / 2)
            ax.bar(pos, y, width=dx * 0.92, fc=color(j), ec=PAPER, lw=0.35, alpha=0.9, label=s['name'])
    if 'boundary' in d:
        ax.plot(np.linspace(0, 2 * np.pi, 150), [d['boundary']] * 150, color=INK, lw=0.7, ls='--')
    if len(PANELS) == 1 and len(series) > 1:
        ax.legend(loc='upper left', bbox_to_anchor=(0.85, 0.99), fontsize=6)


HANDLERS = {
    'radar': (sample_polar, plot_polar),
    'table': (sample_matrix, plot_matrix),
}


if __name__ == "__main__":
    main()
