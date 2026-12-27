"""N139 · 光学计算机的系统与实物
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09430-z/figures/1

python N139.py --write-example demo.json
python N139.py --data demo.json --out result --format svg pdf png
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


ID = 'N139'
SEED = 139
PALETTE = ['#8BD1C4', '#49586B', '#ED6248', '#369BD3']
SIZE = (9.338, 8.265)
STEPS = ['Source', 'Optics', 'Sensor', 'Output']
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'optical', (0.033199, 0.751361, 0.955021, 0.22323)),
    ('b', 'photo', (0.033199, 0.488203, 0.288355, 0.22323)),
    ('c', 'micro', (0.366532, 0.488203, 0.288355, 0.22323)),
    ('d', 'layers', (0.699865, 0.488203, 0.288355, 0.22323)),
    ('e', 'flow', (0.033199, 0.225045, 0.455021, 0.22323)),
    ('f', 'photo', (0.533199, 0.225045, 0.455021, 0.22323)),
    ('g', 'signal', (0.052475, 0.078645, 0.264794, 0.099214)),
    ('h', 'photo', (0.366532, 0.038717, 0.288355, 0.1464)),
    ('i', 'scheme', (0.699865, 0.038717, 0.288355, 0.1464)),
]
MARKS = None
PROJECTION = {}
IMAGE_PANELS = ['micro', 'photo']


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
    bypath = False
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


def sample_technical(kind,rng,i):
    if kind=="street":
        return dict(roads=[.2,.5,.8],route=[[.08,.2],[.5,.2],[.5,.8],[.94,.8]])
    if kind=="body":
        return dict(sensors=[[.39,.51],[.5,.61],[.61,.42]],labels=names(3))
    if kind=="optical":
        return dict(lenses=[.26,.64],source=.2,focus=.82,rays=7)
    if kind=="structure":
        return dict(counts=[6,4],spacing=.119)
    if kind=="section" or kind=="scene":
        return dict(x=np.linspace(.035,.965,9),elevation=[.68,.73,.66,.59,.44,.39,.32,.22,.16],
                    water=.43,depths=[.084,.16],labels=["Surface","Water"])
    if kind=="roll":
        return dict(centres=[[.15,.34],[.37,.67],[.63,.36],[.85,.68]],radius=.13)
    return dict(labels=["Layer "+k for k in names(4)],offset=.153)


def plot_technical(ax,d,kind):
    schematic(ax)
    if kind in ("section","scene"):
        x,y=np.array(d["x"]),np.array(d["elevation"])
        ax.fill_between(x,y,1,fc=blend("#8dbddf",PAPER,.8),lw=0)
        ax.fill_between(x,0,y,fc="#b59c78",lw=0)
        for j,t in enumerate(sorted(d["depths"],reverse=True)):
            ax.fill_between(x,np.maximum(0,y-t),y,fc=blend(color(j),PAPER,.5),ec=PAPER,lw=.35)
        ax.fill_between(x,y,np.maximum(y,d["water"]),fc=blend("#2696c9",PAPER,.19),alpha=.84)
        ax.plot(x,y,color=INK,lw=.7)
        ax.plot([x[0],x[-1]],[d["water"]]*2,ls=":",color="#2975a1",lw=.7)
        for j,a in enumerate((.16,.38,.74)):
            arrow(ax,(a,.91),(a+.06,np.interp(a+.06,x,y)+.04),color(j),1)
        for j,label in enumerate(d["labels"]):
            ax.text(.13+.68*j,.84-.48*j,label,fontsize=5.5 if small(ax) else 7,ha="left")
    elif kind in ("layers","cutaway"):
        for j,label in enumerate(d["labels"]):
            y=.14+d["offset"]*j
            c=color(j)
            face=np.array([[.08,y],[.56,y-.043],[.73,y+.107],[.25,y+.149]])
            ax.add_patch(patches.Polygon(np.vstack([face[:3],face[:3][::-1]-[0,.038]]),fc=blend(c,INK,.32),ec=PAPER,lw=.5))
            ax.add_patch(patches.Polygon(face,fc=blend(c,PAPER,.35),ec=blend(c,INK,.1),lw=.5))
            ax.plot([.565,.737],[y+.053,y+.053],lw=.52,c=INK)
            ax.text(.747,y+.053,label,fontsize=5 if small(ax) else 6.6,va="center")
        if kind=="cutaway":
            arrow(ax,(.29,.9),(.29,.1),color(0),1.4)
            arrow(ax,(.49,.1),(.49,.9),color(1),1.4)
    elif kind=="optical":
        for a in d["lenses"]:
            ax.add_patch(patches.Ellipse((a,.5),.064,.77,fc=blend(color(0)),ec=color(0),lw=1,alpha=.6))
        for a in np.linspace(-.3,.3,d["rays"]):
            ax.plot([.05,d["lenses"][0],d["lenses"][-1],d["focus"],.96],
                    [.5+a*d["source"],.5+a,.5+a*.67,.5,.5-a*.4],color=color(1),lw=.76)
        ax.plot([0,1],[.5,.5],ls="--",lw=.5,color=INK)
    elif kind=="structure":
        ax.set_aspect("equal")
        m,n=d["counts"]
        for i in range(m):
            for j in range(n):
                x=.14+d["spacing"]*i
                y=.29+d["spacing"]*j
                if i+1<m:
                    ax.plot([x,x+d["spacing"]],[y,y],color=GRID,lw=2)
                if j+1<n:
                    ax.plot([x,x],[y,y+d["spacing"]],color=GRID,lw=2)
                ax.scatter([x],[y],s=53,c=color((i+j)%2),edgecolor=PAPER,lw=.6,zorder=3)
    elif kind=="street":
        for a in d["roads"]:
            for lw,c in [(7,"#c0ccd3"),(5,PAPER)]:
                ax.plot([.05,.95],[a,a],color=c,lw=lw)
                ax.plot([a,a],[.05,.95],color=c,lw=lw)
        pts=np.array(d["route"])
        ax.plot(*pts.T,color=color(0),lw=1.85)
        arrow(ax,pts[-2],pts[-1],color(0),1.5)
    elif kind=="body":
        ax.set_aspect("equal")
        ax.add_patch(patches.Circle((.5,.85),.068,fc=GRID,ec=INK,lw=.65))
        for chain in [[(.5,.765),(.5,.41)],[(.27,.39),(.5,.7),(.73,.39)],[(.34,.07),(.5,.42),(.66,.07)]]:
            ax.plot(*np.array(chain).T,lw=6.3,c="#b5c2c9")
        for j,((x,y),label) in enumerate(zip(d["sensors"],d["labels"])):
            ax.scatter([x],[y],fc=color(j),ec=PAPER,lw=.5,s=23,zorder=3)
            ax.text(x+.05,y,label,fontsize=6)
    elif kind=="roll":
        xy=np.array(d["centres"])
        ax.plot(*xy.T,lw=4,c=blend(color(1)))
        for j,p in enumerate(xy):
            ax.add_patch(patches.Circle(p,d["radius"],fc=blend(color(j)),ec=color(j),lw=.9,zorder=3))
            ax.scatter(*p,color=PAPER,s=14,zorder=4)
        arrow(ax,(.15,.92),(.85,.92),INK,1.1)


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
    'flow': (sample_ribbon, plot_ribbon),
    'layers': (sample_technical, plot_technical),
    'micro': (sample_assets, plot_assets),
    'optical': (sample_technical, plot_technical),
    'photo': (sample_assets, plot_assets),
    'scheme': (sample_scheme, plot_scheme),
    'signal': (sample_lines, plot_lines),
}


if __name__ == "__main__":
    main()
