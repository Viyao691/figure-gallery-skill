"""N154 · 补贴路径与回收收益的权衡
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10905-w/figures/5

python N154.py --write-example demo.json
python N154.py --data demo.json --out result --format svg pdf png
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


ID = 'N154'
SEED = 154
PALETTE = ['#FF9102', '#2AA7DE', '#CA0E12', '#D84E51']
SIZE = (7.76, 5.548)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'fan', (0.063144, 0.581116, 0.167526, 0.370214)),
    ('b', 'fan', (0.313144, 0.581116, 0.167526, 0.370214)),
    ('c', 'fan', (0.563144, 0.581116, 0.167526, 0.370214)),
    ('d', 'fan', (0.813144, 0.581116, 0.167526, 0.370214)),
    ('e', 'xyerror', (0.063144, 0.117168, 0.167526, 0.334162)),
    ('f', 'xyerror', (0.313144, 0.117168, 0.167526, 0.334162)),
    ('g', 'xyerror', (0.563144, 0.117168, 0.167526, 0.334162)),
    ('h', 'xyerror', (0.813144, 0.117168, 0.167526, 0.334162)),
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
    k = 3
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
        z = 0.08 + 0.39 * t ** (3 + j * 0.7) * (3 if j == 0 else 1 / j) + 0.021 * j
        d['split'] = 0.02
        s = dict(name=label, y=z)
        if kind in ('band', 'intervene', 'fan', 'error'):
            err = 0.07 + 0.025 * np.cos(12 * t) if kind != 'fan' else 0.25 * np.maximum(0, t - 0.46)
            err = 0.047 * t * (j % 3 + 1) / 2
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


def sample_intervals(kind, rng, i):
    horizontal = kind == 'forest'
    n = 9 if horizontal else 6
    m = 1 if horizontal else 2
    d = dict(categories=names(n), series=[], reference=0)
    for j, name in enumerate(names(m, 'Method ')):
        estimate = rng.normal(0.03, 0.19, n)
        half = rng.uniform(0.035, 0.17, n)
        d['series'].append(dict(name=name, value=estimate, low=estimate - half, high=estimate + half))
    return d


def plot_intervals(ax, d, kind):
    horizontal = kind == 'forest'
    series, labels = (d['series'], d['categories'])
    x = np.arange(len(labels))
    m = len(series)
    if d.get('headings') and horizontal:
        if len(d['headings']) != len(labels):
            raise ValueError('headings 与分组数量须一致，延续上一模型时填写空字符串')
        ticks, positions, headings = ([], [], [])
        for head, name in zip(d['headings'], labels):
            if head:
                headings.append(len(ticks))
                ticks.append(head)
            positions.append(len(ticks))
            ticks.append(name)
        ax.set_yticks(range(len(ticks)), ticks)
        ax.set_ylim(len(ticks) - 0.45, -0.55)
        for k in headings:
            ax.get_yticklabels()[k].set_weight('bold')
        ax.grid(color='#e2e2e2', lw=0.56)
        ax.spines[:].set_visible(True)
        ax.tick_params(length=0, pad=4, labelcolor='#444444')
        ax.axvline(d['reference'], color='#333333', lw=0.62)
        for j, s in enumerate(series):
            y = np.asarray(positions) + (j - (m - 1) / 2) * 0.65 / m
            ax.hlines(y, s['low'], s['high'], lw=5, color=color(2 * j), alpha=0.87)
            ax.scatter(s['value'], y, s=19, fc=color(2 * j + 1), ec='none', zorder=3, label=s['name'])
        ax.xaxis.set_major_locator(MaxNLocator(5, steps=[1, 2, 5, 10]))
        ax.margins(x=0.065)
        if m > 1:
            legend(ax)
        return
    if d.get('shade'):
        for k in x[::2]:
            ax.axvspan(k - 0.5, k + 0.5, fc='#eff1f1', lw=0)
    (ax.axvline if horizontal else ax.axhline)(d['reference'], color=INK, lw=0.65, ls='--')
    ax.grid(axis='x' if horizontal else 'y', color=GRID, lw=0.5, alpha=0.62)
    for j, s in enumerate(series):
        z = np.asarray(s['value'], float)
        bounds = np.array([z - s['low'], s['high'] - z])
        pos = x + (j - (m - 1) / 2) * 0.8 / m
        kw = dict(fmt=['o', 's', '^', 'D', 'v'][j % 5], label=s['name'], color=color(j), ms=3.5, markeredgewidth=0.45, markeredgecolor=PAPER, elinewidth=0.9, capsize=2)
        if horizontal:
            if m == 1 and False:
                for k, (lo, hi) in enumerate(zip(s['low'], s['high'])):
                    c = color(k // 5)
                    ax.plot([lo, hi], [k, k], color=blend(c), lw=2.3)
                    ax.scatter([z[k]], [k], s=15, fc=c, ec=PAPER, lw=0.5, zorder=3)
            else:
                ax.errorbar(z, pos, xerr=bounds, **kw)
        else:
            ax.errorbar(pos, z, yerr=bounds, **kw)
    if horizontal:
        ax.set_yticks(x, labels)
        ax.set_ylim(len(labels) - 0.5, -0.5)
    else:
        ax.set_xticks(x, labels)
        ax.set_xlim(-0.5, len(labels) - 0.5)
    if m > 1:
        legend(ax, columns=2)


HANDLERS = {
    'fan': (sample_lines, plot_lines),
    'xyerror': (sample_intervals, plot_intervals),
}


if __name__ == "__main__":
    main()
