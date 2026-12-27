"""S67 · 三轨网络架构与性能排名
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC7612213/figure/F1/

python S67.py --write-example demo.json
python S67.py --data demo.json --out result --format svg pdf png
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


ID = 'S67'
SEED = 1067
PALETTE = ['#E1812B', '#430254', '#3174A1', '#3A923B']
SIZE = (6.9, 5.046)
STEPS = ['Input', 'Track A', 'Track B', 'Track C']
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'lattice', (0.044928, 0.523783, 0.93913, 0.434597)),
    ('b', 'rank', (0.071014, 0.128824, 0.407246, 0.317664)),
    ('c', 'rank', (0.571014, 0.128824, 0.407246, 0.317664)),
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


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


def labelbox(ax, xy, text, tint, w=.21, h=.15, fs=6.6):
    x, y = xy
    ax.add_patch(patches.FancyBboxPatch((x-w/2, y-h/2), w, h, boxstyle="round,pad=.006,rounding_size=.025",
                 fc=blend(tint, PAPER, .84), ec=tint, lw=.85, zorder=3))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, zorder=4)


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
    n = 6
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
    d['group'] = i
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
        c = [color(j) for j in range(len(x))]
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


def sample_scheme(kind,rng,i):
    # 所有节点、文字、坐标和有向连接都在 JSON 中，可改成自己研究的关系。
    labels=STEPS
    if kind in ("fork","join","feedback","pathmodel","exchange","hourglass"):
        labels=labels[:4]
    n=len(labels)
    groups=list(range(n))
    links=[(j,j+1) for j in range(n-1)]
    if kind=="column":
        pos=[(.5,b) for b in np.linspace(.87,.13,n)]
    elif kind in ("cycle","recycle","wheel","hub","flux"):
        centre=kind in ("wheel","hub","flux")
        m=n-int(centre)
        angle=np.pi/2-np.arange(m)*2*np.pi/m
        pos=list(zip(.5+.353*np.cos(angle),.5+.37*np.sin(angle)))
        if centre:
            pos.insert(0,(.5,.5))
            links=[(0,j) if kind=="wheel" or j>m/2 else (j,0) for j in range(1,n)]
        else:
            links.append((n-1,0))
    elif kind in ("fork","join","pathmodel","feedback"):
        pos=[(.14,.5),(.5,.81),(.5,.19),(.86,.5)]
        links=[(0,1),(0,2),(1,3),(2,3)]
        if kind=="join":
            pos=[(.14,.75),(.14,.25),(.51,.5),(.86,.5)]
            links=[(0,2),(1,2),(2,3)]
        if kind=="feedback":
            links.append((3,0))
    elif kind=="hourglass":
        pos=[(.15,.82),(.15,.18),(.53,.5),(.85,.5)]
        links=[(0,2),(1,2),(2,3)]
    elif kind=="lattice":
        labels=labels+["I","II","III"]
        pos=[(x,.78) for x in np.linspace(.14,.86,n)]+[(x,.21) for x in (.23,.5,.77)]
        links=[(j,n+k) for j in range(n) for k in range(3) if k!=j%3]
        groups=groups+[1,2,3]
    elif kind=="exchange":
        pos=[(.22,.75),(.78,.75),(.78,.25),(.22,.25)]
        links.append((3,0))
    else:
        pos=[(x,.52) for x in np.linspace(.12,.88,n)]
    return dict(nodes=[dict(label=s,x=x,y=y,group=g) for s,(x,y),g in zip(labels,pos,groups)],
                links=links)


def plot_scheme(ax,d,kind):
    schematic(ax)
    nodes=d["nodes"]
    width,height=ax.figure.get_size_inches()*np.array([ax.get_position().width,ax.get_position().height])
    vertical=kind=="column"
    bw=.74 if vertical else min(.216,.83/len(nodes)) if kind in ("sequence","pipeline","timeline","process","stages","scheme","boundary","icons") else .223
    bh=min(.158,.63/len(nodes)) if vertical else (.14 if kind in ("wheel","hub","flux","cycle","recycle","lattice") else .225)
    bw=d.get("box_width",bw)
    bh=d.get("box_height",bh)
    pts=np.array([(p["x"],p["y"]) for p in nodes],float)
    if kind=="boundary":
        ax.add_patch(patches.FancyBboxPatch((.23,.18),.54,.68,boxstyle="round,pad=.01,rounding_size=.04",
                     ec=color(1),fc=blend(color(1),PAPER,.92),ls="--",lw=1))
    if kind in ("feedback","cycle","recycle","wheel","flux","hub"):
        ax.add_patch(patches.Ellipse((.5,.5),.73,.76,ec=blend(color(0)),fc=blend(color(0),PAPER,.96),lw=.8))
    if kind=="timeline":
        ax.plot([.07,.93],[.29,.29],lw=.9,c=color(0))
        ax.scatter(pts[:,0],np.full(len(pts),.29),s=16,c=[color(p["group"]) for p in nodes],ec=PAPER,lw=.5)
    if kind=="hourglass":
        for x in [.16,.85]:
            ax.fill([x,.52,x],[.87,.5,.13],fc=blend(color(1)),alpha=.46,lw=0)
    for a,b in d["links"]:
        vec=pts[b]-pts[a]
        ratio=max(abs(vec[0])/bw,abs(vec[1])/bh)
        if ratio<=1:
            continue
        shift=vec*.51/ratio
        bend=.13 if kind in ("cycle","recycle") else (.09 if kind=="lattice" else 0)
        arrow(ax,pts[a]+shift,pts[b]-shift,blend(color(nodes[a]["group"]),INK,.32),.85,bend)
    for j,(p,xy) in enumerate(zip(nodes,pts)):
        x,y=xy
        c=color(p["group"])
        name=p["label"]
        fs=min(9,max(3.6,min(110*bw*width/max(1,len(name)),bh*height*37)))
        if kind=="icons":
            ax.add_patch(patches.Circle((x,.63),min(.069,bw/2),ec=c,fc=blend(c,PAPER,.7),lw=.8))
            ax.text(x,.28,name,ha="center",va="center",fontsize=fs)
        elif kind in ("pipeline","stages"):
            points=[(x-bw/2,y-bh/2),(x+.37*bw,y-bh/2),(x+bw/2,y),(x+.37*bw,y+bh/2),
                    (x-bw/2,y+bh/2),(x-.4*bw,y)]
            ax.add_patch(patches.Polygon(points,fc=blend(c,PAPER,.76),ec=c,lw=.86))
            ax.text(x,y,name,fontsize=fs,ha="center",va="center")
        else:
            labelbox(ax,xy,name,c,bw,bh,fs)


HANDLERS = {
    'lattice': (sample_scheme, plot_scheme),
    'rank': (sample_columns, plot_columns),
}


if __name__ == "__main__":
    main()
