"""N263 · 各国电价的分组小倍图
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-75104-7/figures/2

python N263.py --write-example demo.json
python N263.py --data demo.json --out result --format svg pdf png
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


ID = 'N263'
SEED = 263
PALETTE = ['#D0ECDC', '#C74901', '#F5027C', '#D7BC8A']
SIZE = (13.58, 18.207)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'area', (0.017673, 0.893832, 0.120029, 0.095183)),
    ('b', 'area', (0.16053, 0.893832, 0.120029, 0.095183)),
    ('c', 'area', (0.303387, 0.893832, 0.120029, 0.095183)),
    ('d', 'area', (0.446244, 0.893832, 0.120029, 0.095183)),
    ('e', 'area', (0.589102, 0.893832, 0.120029, 0.095183)),
    ('f', 'area', (0.731959, 0.893832, 0.120029, 0.095183)),
    ('g', 'area', (0.874816, 0.893832, 0.120029, 0.095183)),
    ('h', 'area', (0.017673, 0.782721, 0.120029, 0.095183)),
    ('i', 'area', (0.16053, 0.782721, 0.120029, 0.095183)),
    ('j', 'area', (0.303387, 0.782721, 0.120029, 0.095183)),
    ('k', 'area', (0.446244, 0.782721, 0.120029, 0.095183)),
    ('l', 'area', (0.589102, 0.782721, 0.120029, 0.095183)),
    ('m', 'area', (0.731959, 0.782721, 0.120029, 0.095183)),
    ('n', 'area', (0.874816, 0.782721, 0.120029, 0.095183)),
    ('o', 'area', (0.017673, 0.67161, 0.120029, 0.095183)),
    ('p', 'area', (0.16053, 0.67161, 0.120029, 0.095183)),
    ('q', 'area', (0.017673, 0.560499, 0.120029, 0.095183)),
    ('r', 'area', (0.16053, 0.560499, 0.120029, 0.095183)),
    ('s', 'area', (0.303387, 0.560499, 0.120029, 0.095183)),
    ('t', 'area', (0.446244, 0.560499, 0.120029, 0.095183)),
    ('u', 'area', (0.589102, 0.560499, 0.120029, 0.095183)),
    ('v', 'area', (0.731959, 0.560499, 0.120029, 0.095183)),
    ('w', 'area', (0.017673, 0.449388, 0.120029, 0.095183)),
    ('x', 'area', (0.16053, 0.449388, 0.120029, 0.095183)),
    ('y', 'area', (0.303387, 0.449388, 0.120029, 0.095183)),
    ('z', 'area', (0.446244, 0.449388, 0.120029, 0.095183)),
    ('aa', 'area', (0.589102, 0.449388, 0.120029, 0.095183)),
    ('ab', 'area', (0.731959, 0.449388, 0.120029, 0.095183)),
    ('ac', 'area', (0.874816, 0.449388, 0.120029, 0.095183)),
    ('ad', 'area', (0.017673, 0.338276, 0.120029, 0.095183)),
    ('ae', 'area', (0.16053, 0.338276, 0.120029, 0.095183)),
    ('af', 'area', (0.303387, 0.338276, 0.120029, 0.095183)),
    ('ag', 'area', (0.446244, 0.338276, 0.120029, 0.095183)),
    ('ah', 'area', (0.589102, 0.338276, 0.120029, 0.095183)),
    ('ai', 'area', (0.731959, 0.338276, 0.120029, 0.095183)),
    ('aj', 'area', (0.874816, 0.338276, 0.120029, 0.095183)),
    ('ak', 'area', (0.017673, 0.227165, 0.120029, 0.095183)),
    ('al', 'area', (0.16053, 0.227165, 0.120029, 0.095183)),
    ('am', 'area', (0.303387, 0.227165, 0.120029, 0.095183)),
    ('an', 'area', (0.017673, 0.116054, 0.120029, 0.095183)),
    ('ao', 'area', (0.16053, 0.116054, 0.120029, 0.095183)),
    ('ap', 'area', (0.303387, 0.116054, 0.120029, 0.095183)),
    ('aq', 'area', (0.446244, 0.116054, 0.120029, 0.095183)),
    ('ar', 'area', (0.589102, 0.116054, 0.120029, 0.095183)),
    ('as', 'area', (0.731959, 0.116054, 0.120029, 0.095183)),
    ('at', 'area', (0.874816, 0.116054, 0.120029, 0.095183)),
    ('au', 'area', (0.017673, 0.015928, 0.120029, 0.084199)),
    ('av', 'area', (0.16053, 0.015928, 0.120029, 0.084199)),
    ('aw', 'area', (0.303387, 0.015928, 0.120029, 0.084199)),
    ('ax', 'area', (0.446244, 0.015928, 0.120029, 0.084199)),
    ('ay', 'area', (0.589102, 0.015928, 0.120029, 0.084199)),
]
MARKS = None
PROJECTION = {}
IMAGE_PANELS = []


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def sample_area(kind, rng, i):
    x = np.linspace(0, 1, 41)
    values = [rng.uniform(0.22, 0.71, len(x)) * (0.27 + x ** (j + 1)) for j in range(4)]
    colorset = ['#4e806b', '#92c9b3', '#eed2b9', '#e7b9b2']
    return dict(x=x, series=[dict(name=k, values=y) for k, y in zip(names(4), values)], styles=colorset)
    x = np.linspace(0, 24, 49)
    series = []
    for j, label in enumerate(names(4)):
        v = np.maximum(0, 0.5 + np.sin(x * (0.22 + 0.02 * j) + j + i * 0.28) + rng.normal(0, 0.061, len(x)))
        if kind == 'dispatch' and j == 3:
            v = -v
        series.append(dict(name=label, values=v))
    d = dict(x=x, series=series)
    if kind == 'dispatch':
        d['line'] = dict(name='Demand', values=1.6 + 0.62 * np.cos(0.35 * x))
    return d


def plot_area(ax, d, kind):
    x = np.asarray(d['x'], float)
    series = d['series']
    y = np.asarray([s['values'] for s in series], float)
    styles = d.get('styles', [color(i) for i in range(len(series))])
    ax.stackplot(x, np.maximum(0, y), colors=styles, labels=[s['name'] for s in series], alpha=0.88, linewidth=0)
    if np.min(y) < 0:
        ax.stackplot(x, np.minimum(0, y), colors=styles, alpha=0.88, linewidth=0)
        ax.axhline(0, lw=0.6, color=INK)
    if 'line' in d:
        ax.plot(x, d['line']['values'], color=INK, lw=0.92, label=d['line']['name'])
    ax.margins(x=0, y=0.025)
    if len(PANELS) > 24:
        ax.set_xticks([])
        ax.set_yticks([])
    if len(PANELS) <= 3:
        legend(ax)


HANDLERS = {
    'area': (sample_area, plot_area),
}


if __name__ == "__main__":
    main()
