"""N255 · 减排成本的分布与边际排序
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-023-06180-8/figures/2

python N255.py --write-example demo.json
python N255.py --data demo.json --out result --format svg pdf png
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


ID = 'N255'
SEED = 255
PALETTE = ['#FF9999', '#FFE699', '#E4E4FF', '#A2A2FF']
SIZE = (6.9, 5.761)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'step', (0.071014, 0.578108, 0.299403, 0.375028)),
    ('b', 'waterfall', (0.463171, 0.578108, 0.51509, 0.375028)),
    ('c', 'violin', (0.071014, 0.112822, 0.522631, 0.340314)),
    ('d', 'ring', (0.666109, 0.079843, 0.303456, 0.373292)),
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


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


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


def sample_columns(kind, rng, i):
    n = 5 if kind in ('dotbar', 'bars', 'stack', 'hshare') else 10 if kind == 'waterfall' else 15
    count = 2 if kind in ('bars', 'mirror', 'pyramid') else 3
    categories = names(n)
    if kind == 'waterfall':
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


def sample_pie(kind,rng,i):
    n=6 if kind=="segment" else 4
    return dict(values=rng.uniform(.05,1,n),labels=names(n))


def plot_pie(ax, d, kind):
    vals = d['values']
    schematic(ax)
    ax.set_aspect('equal')
    for j, v in enumerate(vals):
        radius = 0.12 + 0.11 * j
        ax.add_patch(patches.Wedge((0.5, 0.5), radius, 0, 360, width=0.089, fc='#dddddd'))
        ax.add_patch(patches.Wedge((0.5, 0.5), radius, 90 - 360 * v / sum(vals), 90, width=0.089, fc=color(j)))
    return
    width = {'ring': 0.37, 'segment': 0.58, 'pie': 1.0}[kind]
    ax.pie(vals, labels=d['labels'], labeldistance=0.76 if kind == 'pie' else 1.12, colors=[color(j) for j in range(len(vals))], startangle=90, counterclock=False, autopct='%1.0f%%' if not small(ax) and kind == 'pie' else None, pctdistance=0.45, textprops={'fontsize': 6}, wedgeprops=dict(width=width, ec=PAPER, lw=0.8))


HANDLERS = {
    'ring': (sample_pie, plot_pie),
    'step': (sample_lines, plot_lines),
    'violin': (sample_distribution, plot_distribution),
    'waterfall': (sample_columns, plot_columns),
}


if __name__ == "__main__":
    main()
