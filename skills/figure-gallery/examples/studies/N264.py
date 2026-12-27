"""N264 · 收入门槛与分层用电负担
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-75104-7/figures/3

python N264.py --write-example demo.json
python N264.py --data demo.json --out result --format svg pdf png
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


INK = "#1c2024"
GRID = "#dee1e3"
STYLE.update({"font.family": ["Arial", "DejaVu Sans", "Microsoft YaHei"] if sys.platform=="win32" else ["DejaVu Sans"], "text.color":INK,"axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK,"axes.edgecolor":INK,"axes.linewidth":.74,"hatch.linewidth":.36})
ID = 'N264'
SEED = 264
PALETTE = ['#9DD0CA', '#5B8580', '#854725', '#C96659']
SIZE = (6.9, 8.853)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'ridge', (0.071014, 0.073424, 0.907246, 0.896077)),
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
    return study_example(doc)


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
        main_axes=[]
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
            check_panel(data,kind,key)
            main_axes.append(ax)
            HANDLERS[kind][1](ax, data, kind)
            panel_style(ax,data,kind,i)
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
        style_legend(fig,main_axes)
        if demo:
            fig.text(.99, .04/SIZE[1], f"{ID}   /   " + ("TRANSFER TEST" if spec.get("_case") else "DEMO DATA   ·   STYLE STUDY"), ha="right",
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
    stem = ID + ("_trial" if spec.get("_case") else "_demo" if spec.get("_demo", False) else "")
    with rc_context(STYLE):
        fig = render(spec, root)
        for extension in args.format:
            target = args.out / (stem + "." + extension)
            meta = {"Creator": None, "Date": None} if extension == "svg" else (
                {"Creator": None, "Producer": None, "CreationDate": None} if extension == "pdf" else {"Software": None})
            fig.savefig(target, dpi=300, metadata=meta)
            print(target)


def sample_density(kind, rng, i):
    count = {'ridge': 8, 'marginal': 2, 'profile': 2}.get(kind, 3)
    if kind == 'ridge' and False:
        count = 3
    return dict(series=[dict(name=f'Year {j + 1}', values=rng.exponential(0.028 + j * 0.004, 1650)) for j in range(8)])
    if kind == 'profile':
        return dict(y=np.linspace(-80, 80, 81), series=[dict(name=n, x=np.cumsum(rng.normal(0, 0.2, 81))) for n in names(count)])
    return dict(series=[dict(name=n, values=rng.normal(0.5 + 0.16 * j, 0.23 + 0.03 * np.cos(j + i), 120)) for j, n in enumerate(names(count))])


def plot_density(ax, d, kind):
    for j, s in enumerate(d['series']):
        v = np.asarray(s['values'])
        u = np.linspace(0, v.max(), 175)
        z = density(v, u)
        ax.fill_between(u, j, j + 2 * z / max(z), fc=blend('#176858', PAPER, 0.068 * j), ec=INK, lw=0.39)
        ax.plot(u, j + np.zeros_like(u), color=INK, lw=0.5)
        if 'comparison' in s:
            other = np.asarray(s['comparison'])
            b = np.linspace(0, other.max(), 175)
            curve = density(other, b)
            ax.fill_between(-b, j, j + 2 * curve / max(curve), color='#999999', alpha=0.59)
        ax.text(0.61, j + 0.29, s['name'], fontsize=7, transform=ax.get_yaxis_transform())
    ax.set_yticks([])
    ax.spines['left'].set_visible(False)
    return
    if kind == 'profile':
        for j, s in enumerate(d['series']):
            c = color(j)
            if j and False:
                break
            ax.plot(s['x'], d['y'], color=c, lw=1)
        ax.grid(axis='y', lw=0.45, color=GRID)
        return
    all_y = np.concatenate([s['values'] for s in d['series']])
    pad = np.ptp(all_y) * 0.08
    grid = np.linspace(all_y.min() - pad, all_y.max() + pad, 150)
    for j, s in enumerate(d['series']):
        c = color(j)
        if kind == 'hist' and False:
            c = ['#97ccf4', '#f6d06f', '#ee99bb', '#64a990'][d['tint'] // 2 % 4]
            ax.hist(s['values'], bins=51, color=c, ec=PAPER, lw=0.12, alpha=0.9)
            continue
        if kind == 'hist':
            ax.hist(s['values'], bins=grid[::6], color=c, density=True, alpha=0.55, label=s['name'])
            continue
        height = density(s['values'], grid)
        if kind == 'marginal':
            ax.fill_betweenx(grid, 0, height, fc=c, alpha=0.42)
            ax.plot(height, grid, lw=0.85, c=c)
        elif kind == 'ridge':
            height = height / height.max() * 1.65
            c = blend(color(0), color(1), j / max(1, len(d['series']) - 1))
            z = len(d['series']) - j
            muted = False
            ax.fill_between(grid, j, j + height, fc=c, alpha=0.22 if muted else 0.88, lw=0, zorder=z)
            ax.plot(grid, j + height, lw=0.82, c=c if muted else PAPER, zorder=z + 0.1)
        else:
            ax.fill_between(grid, 0, height, fc=c, alpha=0.3, lw=0)
            ax.plot(grid, height, lw=1, c=c, label=s['name'])
    if kind == 'ridge':
        ax.set_yticks(range(len(d['series'])), [s['name'] for s in d['series']])
        ax.spines['left'].set_visible(False)
    if kind == 'density':
        legend(ax)


def study_example(doc):
    rng = np.random.default_rng(SEED + 1)
    for j, s in enumerate(doc['a']['series']):
        s['comparison'] = rng.lognormal(-0.7 + 0.04 * j, 0.33, 100 + j) * np.median(s['values'])
    return doc


def check_panel(d, kind, key):
    for s in d.get('series', []):
        if not isinstance(s, dict):
            continue
        if 'low' in s and 'value' in s:
            values = np.array([s['low'], s['value'], s['high']], float)
            if not np.isfinite(values).all() or (np.diff(values, axis=0) < 0).any():
                raise ValueError(key + ' 区间必须覆盖点估计，且端点和估计均须有限')
        if 'y' in s:
            x = s['x'] if 'x' in s else d['x']
            if len(s['y']) != len(x):
                raise ValueError(key + ' 横纵数据长度不一致')
            if kind in ('fit', 'multiFit', 'quadratic') and len(set(x)) < (3 if kind == 'quadratic' else 2):
                raise ValueError(key + ' 拟合需要不同横坐标')
            if 'lower' in s or 'upper' in s:
                lo, hi = (np.asarray(s['lower']), np.asarray(s['upper']))
                if len(lo) != len(x) or len(hi) != len(x) or (not (lo <= hi).all()):
                    raise ValueError(key + ' 包络上下界或长度错误')
        if 'samples' in s and 'categories' in d:
            if len(s['samples']) != len(d['categories']) or not all((len(v) for v in s['samples'])):
                raise ValueError(key + ' 分组和样本数量不匹配或有空组')
    if kind == 'zoom':
        x0, x1, y0, y1 = d['zoom']
        if x0 >= x1 or y0 >= y1 or (not any((x0 <= v <= x1 for v in d['x']))):
            raise ValueError(key + ' 放大窗范围无效')
    if kind in ('matrix', 'table') and np.shape(d['values']) != (len(d['rows']), len(d['columns'])):
        raise ValueError(key + ' 矩阵形状须与行列标记相符')


def panel_style(ax, d, kind, i):
    if kind in ('residual', 'fit', 'cloud', 'transition', 'table', 'clock', 'rankerr', 'variance', 'lag', 'citydensity'):
        ax.tick_params(direction='in', length=2.8)
    ax.xaxis.set_major_formatter(lambda x, _: f'{abs(x):g}')
    ax.axvline(0, color=INK, lw=0.5)
    if 'guide' in d:
        for item in d['guide']:
            ax.annotate(item['label'], xy=item['xy'], xytext=item['at'], textcoords='axes fraction', fontsize=7, ha='center', va='center', arrowprops=dict(arrowstyle='->', lw=0.78, color=INK))


def style_legend(fig, axes):
    """为同一语义的系列共用底部图例。"""


HANDLERS = {
    'ridge': (sample_density, plot_density),
}


if __name__ == "__main__":
    main()
