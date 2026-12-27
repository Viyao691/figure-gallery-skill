"""N44 · 材料发现的闭环算法与证据组图
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-023-06735-9/figures/1

python N44.py --write-example demo.json
python N44.py --data demo.json --out result --format svg pdf png
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib import colors, patches, rc_context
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


ID = 'N44'
SEED = 44
PALETTE = ['#482364', '#6061AC', '#B5C6E0', '#68BD45']
SIZE = (6.9, 6.809)
# 每个版块可独立替换形状、色值、箭头和文字。坐标从左上角起算，横纵均为 0 到 100。
PLATE = {'0': {'background': '#ffffff',
       'objects': [{'shape': 'box', 'box': [3.75, 13.5, 19, 23], 'fill': '#939ca6', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [28.25, 13.5, 19, 23], 'fill': '#619ac9', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [52.75, 13.5, 19, 23], 'fill': '#ae8aca', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [77.25, 13.5, 19, 23], 'fill': '#939ca6', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [5.33, 62, 24, 24], 'fill': '#ae8aca', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [38, 62, 24, 24], 'fill': '#619ac9', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [70.67, 62, 24, 24], 'fill': '#939ca6', 'accent': '#da9660'}],
       'arrows': [[[22.75, 25], [28.25, 25], '#182e36', 0],
                  [[47.25, 25], [52.75, 25], '#182e36', 0],
                  [[71.75, 25], [77.25, 25], '#182e36', 0],
                  [[29.333333333333336, 74], [38, 74], '#182e36', 0],
                  [[61.99999999999999, 74], [70.66666666666666, 74], '#182e36', 0],
                  [[87, 37], [83, 62], '#182e36', 0],
                  [[17, 61], [13, 38], '#182e36', 0],
                  [[37, 37], [50, 62], '#182e36', 0]],
       'labels': [[13.25, 25, 'Candidate', 7, '#182e36'],
                  [37.75, 25, 'Search', 7, '#182e36'],
                  [62.25, 25, 'Select', 7, '#182e36'],
                  [86.75, 25, 'Assess', 7, '#182e36'],
                  [17.333333333333332, 74, 'Search space', 7, '#182e36'],
                  [50, 74, 'Parameters', 7, '#182e36'],
                  [82.66666666666666, 74, 'Score', 7, '#182e36']]},
 '2': {'background': '#ffffff',
       'objects': [{'shape': 'cluster', 'box': [0, 0, 29, 45], 'fill': '#ae8aca', 'accent': '#619ac9'},
                   {'shape': 'cluster', 'box': [32, 0, 29, 45], 'fill': '#75a864', 'accent': '#da9660'},
                   {'shape': 'cluster', 'box': [64, 0, 29, 45], 'fill': '#619ac9', 'accent': '#939ca6'},
                   {'shape': 'cluster', 'box': [0, 47, 29, 45], 'fill': '#d17b9d', 'accent': '#d17b9d'},
                   {'shape': 'cluster', 'box': [32, 47, 29, 45], 'fill': '#c85a56', 'accent': '#d17b9d'},
                   {'shape': 'cluster', 'box': [64, 47, 29, 45], 'fill': '#619ac9', 'accent': '#ae8aca'}],
       'arrows': [],
       'labels': []}}
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'plate', (0.071014, 0.771974, 0.907246, 0.188371)),
    ('b', 'bars', (0.071014, 0.360209, 0.407246, 0.306018)),
    ('c', 'plate', (0.571014, 0.360209, 0.407246, 0.306018)),
    ('d', 'hstack', (0.071014, 0.095465, 0.407246, 0.158997)),
    ('e', 'scatter', (0.571014, 0.095465, 0.407246, 0.158997)),
]
MARKS = None
PROJECTION = {}
IMAGE_PANELS = []


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def sample_columns(kind, rng, i):
    n = 5 if kind in ('dotbar', 'bars', 'stack', 'hshare') else 10 if kind == 'waterfall' else 15
    count = 2 if kind in ('bars', 'mirror', 'pyramid') else 3
    categories = names(n)
    if kind == 'waterfall' and False:
        return dict(categories=names(14), changes=np.r_[0.14, np.linspace(0.18, 0.42, 11), -0.56, 0.28], total_name='Net')
    if kind == 'waterfall' and False:
        return dict(categories=names(24), series=[dict(name=c, values=rng.normal(0, 0.22, 24) * np.repeat([0.45, 0.19, 0.37, 0.68, 2.5, 1.3], 4)) for c in names(7)])
    if kind == 'waterfall':
        return dict(categories=categories, changes=[9, -2, 3, -5, 2, 1, -1, -2, 0.4, -0.4], total_name='Net')
    if kind == 'rank':
        count = 1
    if kind == 'diverge':
        count = 1
    if kind == 'limitsBar':
        count = 2
    d = dict(categories=categories, series=[])
    for j, label in enumerate(names(count)):
        v = 0.16 + rng.random(n) * 0.57 + j * 0.045
        if kind == 'diverge':
            v -= 0.44
        if kind in ('balance', 'limitsBar') and j == 1:
            v *= -1
        if kind == 'rank':
            v = np.sort(v)[::-1]
        if kind == 'pyramid':
            v *= np.linspace(0.2, 1, n)
        if kind == 'dotbar':
            d['series'].append(dict(name=label, samples=rng.normal(v[:, None], 0.102, (n, 7))))
        elif d.get('replicates'):
            d['series'].append(dict(name=label, samples=rng.normal(v[:, None], 0.042, (n, 6))))
        else:
            d['series'].append(dict(name=label, values=v))
    if kind == 'stackline':
        d['line'] = dict(name='Target', values=1.35 + 0.34 * np.sin(np.linspace(0, 4, n)))
    return d


def plot_columns(ax, d, kind):
    labels = list(d['categories'])
    x = np.arange(len(labels))
    horiz = kind in ('pyramid', 'mirror', 'rank', 'hshare', 'hstack')
    ax.grid(axis='x' if horiz else 'y', color=GRID, lw=0.42, alpha=0.75)
    if kind == 'waterfall':
        delta = np.asarray(d['changes'], float)
        levels = np.r_[0, np.cumsum(delta)]
        width = 0.74
        if 'yerror' in d:
            scheme = ['#999999', '#ed8434', '#99ca58', '#d90e1b', '#335296', '#e56744', '#718892', '#00a8d4']
            ax.bar(x, delta, bottom=levels[:-1], width=0.83, color=scheme, yerr=d['yerror'], error_kw={'capsize': 2, 'ecolor': INK, 'lw': 0.86})
            ax.hlines(levels[1:-1], x[:-1] + 0.39, x[:-1] + 0.61, color=INK, lw=0.63, ls='--')
            ax.set_xticks(x, labels, rotation=35)
            return
        ax.bar(x, delta, bottom=levels[:-1], width=width, color=[color(0 if a >= 0 else 1) for a in delta], ec=PAPER, lw=0.45)
        ax.hlines(levels[1:], x + 0.5 * width, x + 1 - 0.5 * width, color=INK, lw=0.68, ls='--')
        ax.bar(len(x), levels[-1], width=width, color=INK)
        ax.axhline(0, color=INK, lw=0.65)
        ax.set_xticks(np.arange(len(x) + 1), labels + [d['total_name']])
        return
    series = d['series']
    m = len(series)
    positive = np.zeros(len(x))
    negative = np.zeros(len(x))
    if kind == 'hshare':
        total = np.sum([s['values'] for s in series], axis=0)
    for j, s in enumerate(series):
        c, name = (color(j), s['name'])
        hues = {'N51': ['#131313', '#49387c', '#af1404', '#1e9d9d', '#ffed00', '#75a64c', '#ee9400'], 'N65': ['#fc8153', '#a5eeae', '#a267c4', '#369bd5', '#777777', '#a02cb2', '#dc9edf'], 'N98': ['#f2ac1c', '#59a628', '#b5ce98', '#c1c6c5', '#00a7b9', '#c93c42'], 'N100': ['#159775', '#3eceb9', '#1e7c96', '#fa9020']}
        if ID in hues:
            c = hues[ID][j % len(hues[ID])]
        if kind in ('dotbar', 'bars', 'diverge'):
            pos = x + (j - (m - 1) * 0.5) * 0.81 / m
            kwargs = dict(color=c, label=name, width=0.74 / m, edgecolor=PAPER, linewidth=0.35)
            if kind == 'dotbar' or d.get('replicates'):
                groups = [np.asarray(vals, float) for vals in s['samples']]
                mean = [v.mean() for v in groups]
                sd = [v.std() for v in groups]
                ax.bar(pos, mean, yerr=sd, alpha=0.68, error_kw={'lw': 0.65, 'capsize': 1.7, 'capthick': 0.65, 'ecolor': INK}, **kwargs)
                for a, v in zip(pos, groups):
                    ax.scatter(a + 0.21 / m * np.sin(2.4 * np.arange(len(v))), v, s=6, alpha=0.85, ec=PAPER, lw=0.32, fc=INK, zorder=3)
            else:
                ax.bar(pos, s['values'], **kwargs)
            continue
        values = np.asarray(s['values'], float)
        if kind == 'hshare':
            values = np.divide(values, total, out=np.zeros_like(values), where=total != 0)
        if kind in ('pyramid', 'mirror') and j == 0:
            values = -values
        start = np.where(values >= 0, positive, negative)
        if horiz:
            ax.barh(x, values, left=start, height=0.74, color=c, label=name, edgecolor=PAPER, linewidth=0.33)
        else:
            ax.bar(x, values, bottom=start, width=0.84, color=c, label=name, edgecolor=PAPER, linewidth=0.28)
        positive += np.maximum(values, 0)
        negative += np.minimum(values, 0)
    if 'line' in d:
        trace = d['line']
        ax.plot(x, trace['values'], 'o-', lw=1, ms=2.5, color=INK, label=trace['name'])
    if horiz:
        ax.set_yticks(x, labels)
        ax.invert_yaxis()
        ax.axvline(0, color=INK, lw=0.6)
        if kind in ('pyramid', 'mirror'):
            ax.xaxis.set_major_formatter(lambda z, _: f'{abs(z):g}')
    else:
        step = max(1, len(x) // (4 if small(ax) else 8))
        ax.set_xticks(x[::step], labels[::step])
        ax.axhline(0, color=INK, lw=0.6)
    if m > 1 and d.get('legend', kind in ('bars', 'dotbar', 'stack') and len(PANELS) <= 3):
        legend(ax, columns=min(4, m))


def sample_scatter(kind, rng, i):
    if kind in ('embed', 'features'):
        rng = np.random.default_rng(SEED)
    k = {'cloud': 1, 'embed': 6, 'features': 6, 'fit': 1, 'multiFit': 4, 'agree': 1, 'joint': 2, 'jointbox': 2, 'volcano': 1, 'piescatter': 1}.get(kind, 3)
    n = {'cloud': 650, 'fit': 58, 'bubbles': 12, 'dots': 10, 'volcano': 460, 'piescatter': 13}.get(kind, 70)
    if kind == 'volcano':
        n = 1200
    if kind in ('features', 'embed'):
        n = 265
    d = dict(series=[], xlabel='X', ylabel='Y')
    if kind == 'volcano':
        d.update(cut_x=1, cut_y=1.3, xlabel='Log ratio', ylabel='Score')
    if kind == 'policy':
        d.update(cut_x=0.5, cut_y=0.5)
    for j, label in enumerate(names(k)):
        x = rng.uniform(0, 1, n)
        y = 0.15 + 0.58 * x + 0.11 * j + rng.normal(0, 0.09, n)
        if kind in ('cloud', 'embed', 'features', 'ellipse'):
            a = j * 2 * np.pi / k
            x = rng.normal(0.5 + 0.26 * np.cos(a), 0.092, n)
            y = rng.normal(0.5 + 0.21 * np.sin(a), 0.075, n) + 0.55 * (x - x.mean())
        elif kind == 'volcano':
            x = rng.normal(0, 0.87, n)
            y = 0.46 * x ** 2 + rng.exponential(0.42, n)
        elif kind == 'agree':
            y = x + rng.normal(0, 0.08, n)
        elif kind == 'multiFit':
            y = 0.03 + j * 0.13 + (0.69 - 0.09 * j) * x + rng.normal(0, 0.047, n)
        elif kind == 'quadratic':
            y = 0.05 + 0.18 * j + 0.52 * x * x + rng.normal(0, 0.058, n)
        elif kind in ('bubbles', 'dots', 'policy', 'piescatter'):
            y = rng.uniform(0.08, 0.95, n)
        s = dict(name=label, x=x, y=y)
        if kind == 'bubbles':
            s['area'] = rng.uniform(8, 145, n)
        if kind == 'features':
            s['signal'] = x ** 2 + y ** 2
        if kind == 'piescatter':
            s['shares'] = rng.dirichlet([1, 2, 3], size=n)
        d['series'].append(s)
    return d


def plot_scatter(ax, d, kind):
    if kind in ('joint', 'jointbox'):
        xhist = ax.inset_axes([0, 0.82, 0.8, 0.18])
        yhist = ax.inset_axes([0.82, 0, 0.18, 0.8])
        xhist.set_axis_off()
        yhist.set_axis_off()
        ax.set_axis_off()
        ax = ax.inset_axes([0, 0, 0.8, 0.8])
        ax.spines[['right', 'top']].set_visible(False)
        ax.tick_params(labelsize=5.5)
        if d.get('xlabel'):
            ax.set_xlabel(d['xlabel'], fontsize=6)
        if d.get('ylabel'):
            ax.set_ylabel(d['ylabel'], fontsize=6)
    if kind in ('features', 'embed'):
        ax.set_axis_off()
    if kind == 'features':
        all_x = np.concatenate([s['x'] for s in d['series']])
        all_y = np.concatenate([s['y'] for s in d['series']])
        for j, s in enumerate(d['series']):
            sub = ax.inset_axes([j % 3 / 3, 0.5 if j < 3 else 0, 0.326, 0.49])
            sub.scatter(all_x, all_y, s=0.68, c='#b1cbe5', lw=0)
            sub.scatter(s['x'], s['y'], c=s['signal'], s=1.25, cmap='OrRd', lw=0)
            sub.text(0.02, 0.92, s['name'], transform=sub.transAxes, fontsize=5.4)
            sub.set_axis_off()
        return
    if kind in ('agree', 'policy', 'multiFit', 'dots', 'bubbles'):
        ax.grid(color=GRID, lw=0.4)
    if kind == 'policy':
        ax.axvline(d['cut_x'], ls='--', lw=0.7, color=INK)
        ax.axhline(d['cut_y'], ls='--', lw=0.7, color=INK)
    if kind == 'volcano':
        for val in (-d['cut_x'], d['cut_x']):
            ax.axvline(val, lw=0.6, color=GRID, ls='--')
        ax.axhline(d['cut_y'], lw=0.7, color=INK, ls=':')
    for j, s in enumerate(d['series']):
        x, y = (np.asarray(s['x'], float), np.asarray(s['y'], float))
        c = color(j)
        if kind == 'volcano':
            c = np.where((np.abs(x) >= d['cut_x']) & (y >= d['cut_y']), '#cc1f26', '#222222')
        if kind == 'piescatter':
            for u, v, share in zip(x, y, s['shares']):
                ends = np.r_[0, np.cumsum(share)] * 360 / np.sum(share)
                for k, (a, b) in enumerate(zip(ends, ends[1:])):
                    ax.add_patch(patches.Wedge((u, v), 0.046, a, b, fc=color(k), ec=PAPER, lw=0.25))
            ax.set_aspect('equal', adjustable='datalim')
            ax.autoscale_view()
        else:
            thin = kind in ('cloud', 'embed', 'features', 'volcano')
            ax.scatter(x, y, s=s.get('area', 2.6 if thin else 10), color=c, label=s['name'], edgecolors='none' if thin else PAPER, linewidths=0.48, alpha=0.36 if kind == 'cloud' else 0.76)
        if kind in ('fit', 'multiFit', 'quadratic'):
            xx = np.linspace(x.min(), x.max(), 120)
            degree = 2 if kind == 'quadratic' else 1
            coef = np.polyfit(x, y, degree)
            fitted = np.polyval(coef, xx)
            ax.plot(xx, fitted, color=blend(c, INK, 0.32), lw=1.15)
            if kind in ('fit', 'multiFit') and len(x) > 2:
                sd = np.linalg.norm(y - np.polyval(coef, x)) / np.sqrt(len(x) - 2)
                se = sd * np.sqrt(1 / len(x) + (xx - x.mean()) ** 2 / np.sum((x - x.mean()) ** 2))
                ax.fill_between(xx, fitted - 1.96 * se, fitted + 1.96 * se, color=c, alpha=0.15, lw=0)
        if kind == 'ellipse':
            vals, vec = np.linalg.eigh(np.cov(x, y))
            angle = np.degrees(np.arctan2(*vec[:, 1][::-1]))
            ax.add_patch(patches.Ellipse((x.mean(), y.mean()), 4 * np.sqrt(vals[1]), 4 * np.sqrt(vals[0]), angle=angle, ec=c, fc='none', lw=1))
        if kind == 'joint':
            xhist.hist(x, bins=18, color=c, alpha=0.52)
            yhist.hist(y, bins=18, color=c, alpha=0.52, orientation='horizontal')
        if kind == 'jointbox':
            kw = dict(positions=[j + 1], widths=0.5, patch_artist=True, boxprops={'facecolor': blend(c), 'edgecolor': INK}, medianprops={'color': INK})
            xhist.boxplot(x, orientation='horizontal', **kw)
            yhist.boxplot(y, **kw)
    if kind in ('joint', 'jointbox'):
        xhist.set_xlim(ax.get_xlim())
        yhist.set_ylim(ax.get_ylim())
    if kind == 'agree':
        x0, x1 = ax.get_xlim()
        y0, y1 = ax.get_ylim()
        limits = [min(x0, y0), max(x1, y1)]
        ax.plot(limits, limits, ls='--', color=INK, lw=0.75)
        ax.set(xlim=limits, ylim=limits)
    if kind in ('multiFit', 'dots', 'bubbles', 'policy') and len(PANELS) < 4:
        legend(ax)


def sample_canvas(kind,rng,i):
    import copy
    return copy.deepcopy(PLATE[str(i)])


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


def plot_canvas(ax, d, kind):
    ax.set(xlim=(0, 100), ylim=(100, 0))
    ax.set_axis_off()
    if d.get('background'):
        ax.add_patch(patches.Rectangle((0, 0), 100, 100, fc=d['background'], lw=0, zorder=-1))
    for item in d['objects']:
        symbol(ax, item['shape'], *item['box'], item['fill'], item.get('accent', '#e99961'))
    for a, b, c, bend in d.get('arrows', []):
        arrow(ax, a, b, c, 1.06, bend, zorder=2.5)
    for x, y, label, pt, tone in d.get('labels', []):
        ax.text(x, y, label, fontsize=pt, ha='center', va='center', color=tone, zorder=4)


HANDLERS = {
    'bars': (sample_columns, plot_columns),
    'hstack': (sample_columns, plot_columns),
    'plate': (sample_canvas, plot_canvas),
    'scatter': (sample_scatter, plot_scatter),
}


if __name__ == "__main__":
    main()
