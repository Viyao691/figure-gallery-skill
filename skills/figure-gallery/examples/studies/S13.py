"""S13 · 树种排放估计与分布示意
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13488892/figure/F4/

python S13.py --write-example demo.json
python S13.py --data demo.json --out result --format svg pdf png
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


ID = 'S13'
SEED = 1013
PALETTE = ['#B8D864', '#E73B2A', '#287306', '#67A756']
SIZE = (6.9, 8.573)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'agree', (0.071014, 0.672261, 0.407246, 0.296246)),
    ('b', 'agree', (0.571014, 0.672261, 0.407246, 0.296246)),
    ('c', 'worlddots', (0.044928, 0.253541, 0.93913, 0.341736)),
    ('d', 'photo', (0.044928, 0.037325, 0.272464, 0.177724)),
    ('e', 'photo', (0.378261, 0.037325, 0.272464, 0.177724)),
    ('f', 'photo', (0.711594, 0.037325, 0.272464, 0.177724)),
]
MARKS = None
PROJECTION = {}
IMAGE_PANELS = ['photo']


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


def coast():
    # Natural Earth 1:110m land，公有领域。此处仅为简化的陆地轮廓，坐标为经度与纬度。
    return COASTLINE


def sample_world(kind, rng, i):
    d = {'vmin': -1, 'vmax': 1, 'colorbar': len(PANELS) <= 2}
    if kind in ('world', 'ocean', 'choropleth'):
        lon = np.linspace(-180, 180, 101)
        lat = np.linspace(-89, 89, 51)
        x, y = np.meshgrid(lon, lat)
        a, b = (np.radians(x), np.radians(y))
        z = 0.7 * np.sin(2 * a + 1.13 * i) * np.cos(2 * b) + 0.23 * np.cos(3 * a + b) + rng.normal(0, 0.18, x.shape)
        if kind == 'choropleth':
            areas, values, codes = ([], [], [])
            for code, rings in COUNTRIES.items():
                if code == 'ATA':
                    continue
                v = rng.uniform(-1, 1)
                areas.extend(rings)
                values.extend([v] * len(rings))
                codes.extend([code] * len(rings))
            d.update(polygons=areas, values=values, codes=codes, vmin=-1)
        else:
            d.update(lon=lon, lat=lat, values=np.where(np.isnan(z), 0, z))
    else:
        cities = np.array([[-121, 38], [-83, 32], [-66, -9], [-47, -19], [-5, 42], [15, 52], [22, 6], [27, -21], [76, 24], [105, 37], [137, -25], [62, 55]])
        if kind == 'globechain':
            d.update(levels=['T1', 'T2', 'T3', 'T4'], steps=['F1', 'F2', 'F3'], phase=i)
        elif kind == 'flowmap':
            d['flows'] = [dict(origin=a, destination=b, weight=float(w)) for a, b, w in zip(cities, np.roll(cities, 3, axis=0), rng.uniform(0.2, 1.3, len(cities)))]
        elif kind == 'worldpies':
            d['sites'] = [dict(lon=a, lat=b, shares=rng.dirichlet([1, 1, 2])) for a, b in cities]
        else:
            n = 55 if kind == 'worlddots' else 180
            xy = np.repeat(cities, n, axis=0) + rng.normal(size=(n * len(cities), 2)) * [8, 5]
            d.update(lon=xy[:, 0], lat=xy[:, 1], values=rng.uniform(-1, 1, len(xy)), size=4 if kind == 'worlddots' else 1.25)
    if 'lon' in d and kind != 'world':
        p = rng.uniform([-170, -53], [166, 73], (3400, 2))
        select = np.zeros(len(p), bool)
        for coast_ring in coast():
            select |= Shape(coast_ring).contains_points(p)
        points = p[select]
        count = len(points)
        d.update(lon=points[:, 0], lat=points[:, 1], values=rng.uniform(-1, 1, count), size=4.9)
    d.update(map_style=map_style(i, kind))
    return d


def map_style(i,kind):
    # 地图颜色先选方法，再在 JSON 里按研究量纲改色标与边界。
    rounded=ID in "N19 N37 N39 N47 N80 N89 N91 N114 N115 N117 N136 N181 N182 N183 N201 N215 N224 N225 N226 N230 N240 N278 N279 N281 N282 N284 S21 S22 S24 S28 S30 S33 S34".split()
    whole=ID in "N89 N91 N114 N115 N211 N224 N225 N226 N278 N279 N281 N282 N284".split()
    sea,base,edge=PAPER,"#ebeded","#757b7c"
    cmap="RdBu_r"
    if ID=="N19":
        sea,base,edge="#e6e5e5","#97949d","#f7f7f7"
    elif ID=="N21":
        sea,base,edge="#dddddd","#929292",PAPER
        cmap=["RdYlBu","BrBG","RdBu_r"][i]
    elif ID=="N33":
        cmap=["Blues","OrRd","BuGn","RdPu"][i%4]
    elif ID=="N37":
        cmap,sea="Reds","#c0ebef"
    elif ID in ("N39","N80"):
        cmap,sea=("RdYlGn","#c2ecf0") if ID=="N39" else ("Reds","#e7f7f7")
    elif ID=="N47":
        cmap,base,sea="turbo","#e1edfa","#e8e8e8"
    elif ID=="N66":
        cmap="YlOrRd"
    elif ID=="N69":
        base,edge,cmap="#f7d8b7",PAPER,"Purples"
    elif ID=="N89":
        cmap="Blues" if i//5%2==0 else "PiYG"
    elif ID=="N91":
        cmap="RdBu_r" if i<6 else "PRGn"
    elif ID=="N115" and i%3==2:
        sea,base,whole="#ece6e2","#e4e1df",False
    elif ID=="N136":
        sea,base,edge="#5fa8b3","#706036","#592964"
    elif ID=="N170":
        cmap,sea=("RdPu","#fff3ef") if i==0 else ("GnBu","#f2faed")
    elif ID in ("N173","N175","N176","N183","N211"):
        cmap="Blues"
        if ID=="N173":
            cmap,sea="RdBu_r","#acd9ec"
    elif ID in ("N190","N182"):
        base,edge,cmap="#fafbfb","#54575e","turbo" if i==0 else "Blues"
    elif ID in ("N194","N196","N204") or ID=="S34":
        cmap="copper" if ID=="N194" and i%3==2 else "viridis"
    elif ID=="N195":
        base,edge,cmap="#292929","#333333","inferno"
    elif ID=="N198":
        cmap="inferno"
    elif ID=="N201":
        cmap,base="viridis","#bbb7b3"
    elif ID in ("N205","N222"):
        cmap="RdYlBu" if ID=="N205" else "Spectral"
    elif ID=="N212":
        cmap,base="Blues" if i<2 else "RdBu_r",PAPER
    elif ID=="N215":
        base,cmap="#c5c5c5","Blues"
    elif ID in ("N224","N225","N226"):
        cmap={"N224":"BrBG","N225":"PuOr","N226":"RdYlBu"}[ID]
        whole=i==0
    elif ID in ("N227","N274"):
        cmap="Set2"
    elif ID=="N278":
        cmap="plasma" if i>2 else "Greens"
    elif ID=="N284":
        cmap=["Oranges","pink","YlOrBr","Greys","Purples","Blues"][i//5] if i%5<3 else "RdBu_r"
    elif ID in ("S21","S22"):
        cmap="RdPu"
    elif ID=="S23":
        sea,base,edge="#003369","#bcbaba","#777777"
    elif ID=="S24":
        base,edge="#fcfcfc","#454545"
    elif ID in ("S28","S30"):
        sea,cmap="#cecece","YlOrRd" if (i<2 if ID=="S28" else i%2==0) else "RdBu_r"
    elif ID=="S33":
        sea,base,cmap="#e1eff7","#dcb0b1","Reds"
    elif ID=="S52":
        cmap="Spectral"
    return dict(rounded=rounded,global_field=whole,sea=sea,land=base,edge=edge,palette=cmap)


def globe_steps(ax,d):
    schematic(ax)
    y=np.linspace(.89,.09,len(d["levels"]))
    for j,(level,t) in enumerate(zip(d["levels"],y)):
        a=ax.inset_axes([.18,t-.089,.61,.18])
        a.set(xlim=(-1,1),ylim=(-1,1),aspect="equal")
        a.set_axis_off()
        u=np.linspace(-1,1,32)
        x,b=np.meshgrid(u,u)
        z=np.sin(6*x+13*b+j+d["phase"])+.32*np.sin(27*x-16*b)+2*b
        mark=patches.Circle((0,0),.946,fc="none",ec=INK,lw=.9,zorder=4)
        a.add_patch(mark)
        art=a.pcolormesh(x,b,z,cmap="magma",shading="auto")
        art.set_clip_path(mark)
        ax.text(.81,t,level,ha="center",va="center",fontsize=8)
        if j:
            arrow(ax,(.48,y[j-1]-.068),(.48,t+.065),lw=.85)
            labelbox(ax,(.48,(y[j-1]+t)/2),d["steps"][j-1],"#409755",.45,.048,8)


def plot_world(ax, d, kind):
    from matplotlib.collections import PolyCollection
    if kind == 'globechain':
        globe_steps(ax, d)
        return
    style = d['map_style']

    def project(x, y):
        return (x * (1 - 0.34 * (y / 90) ** 2) if style['rounded'] else x, y)

    def ring(p):
        return np.column_stack(project(*np.array(p).T))
    land = [ring(p) for p in coast()]
    clip = Shape.make_compound_path(*(Shape(np.vstack([p, p[0]]), closed=True) for p in land))
    ax.set(xlim=(-181, 181), ylim=(-89 if style['rounded'] else -62, 88), aspect='equal')
    ax.set_axis_off()
    lat = np.linspace(-88, 88, 50)
    frame = patches.Polygon(np.vstack([np.column_stack(project(np.full_like(lat, -180), lat)), np.column_stack(project(np.full_like(lat, 180), lat[::-1]))]), fc=style['sea'], ec=style['edge'] if style['rounded'] else 'none', lw=0.6, zorder=-3)
    ax.add_patch(frame)
    for t in range(-60, 70, 30):
        ax.plot(*project(np.array([-180, 180]), np.array([t, t])), color='#b9c1c3', lw=0.28, alpha=0.69, zorder=-1)
    for t in range(-120, 160, 60):
        ax.plot(*project(t + np.zeros(len(lat)), lat), color='#bbc3c5', lw=0.39, alpha=0.65, zorder=-1)
    ocean = kind == 'ocean'
    if 'view' in d:
        x0, x1, y0, y1 = d['view']
        ax.set(xlim=(x0, x1), ylim=(y0, y1), aspect='auto')
    base = style['land'] if not style['global_field'] else 'none'
    ax.add_collection(PolyCollection(land, facecolors=base, edgecolors=style['edge'], lw=0.44, zorder=3 if ocean or style['global_field'] else 0))
    from matplotlib import colormaps
    cmap = colormaps[style['palette']]
    norm = colors.Normalize(d['vmin'], d['vmax'])
    art = None
    if kind in ('world', 'ocean'):
        lon, lat = np.meshgrid(d['lon'], d['lat'])
        x, y = project(lon, lat)
        z = np.ma.array(d['values'], mask=d.get('mask', False))
        art = ax.contourf(x, y, z, levels=np.linspace(d['vmin'], d['vmax'], 14), extend='both', norm=norm, cmap=cmap)
        if ocean or style['global_field']:
            art.set_clip_path(frame)
        else:
            art.set_clip_path(clip, ax.transData)
            ax.add_collection(PolyCollection(land, facecolors='none', edgecolors=style['edge'], lw=0.32, zorder=2))
    elif kind == 'choropleth':
        areas = [ring(p) for p in d['polygons']]
        value = np.asarray(d['values'])
        art = PolyCollection(areas, array=value, norm=norm, cmap=cmap, edgecolor=PAPER, lw=0.33)
        ax.add_collection(art)
    elif kind == 'flowmap':
        for j, flow in enumerate(d['flows']):
            u, v = (project(*flow['origin']), project(*flow['destination']))
            arrow(ax, u, v, color(j), 0.38 + flow['weight'], 0.25 if u[0] < v[0] else -0.29, alpha=0.8)
            ax.plot(*u, marker='o', ms=3, markeredgecolor=PAPER, markeredgewidth=0.25, color=color(j))
    elif kind == 'worldpies':
        for p in d['sites']:
            centre = project(p['lon'], p['lat'])
            if 'at' in p:
                a, b = p['at']
                ax.plot([centre[0], a], [centre[1], b], color=INK, lw=0.5, zorder=1)
                centre = (a, b)
                y = b - p['radius'] - 3
                ax.text(a, y - 4, p['name'], ha='center', va='center', fontsize=5.7, zorder=6, bbox=dict(fc=PAPER, ec=INK, pad=1, lw=0.44))
                for k, v in enumerate(p['values']):
                    ax.add_patch(patches.Rectangle((a - 11 + k * 2.2, y), 2.2, 3, fc=colormaps['RdYlBu'](norm(v)), lw=0, zorder=5))
            edges = np.r_[0, np.cumsum(p['shares'])] * 360 / np.sum(p['shares'])
            for k, (a, b) in enumerate(zip(edges, edges[1:])):
                ax.add_patch(patches.Wedge(centre, p.get('radius', 6), a, b, fc=color(k), ec=PAPER, lw=0.57, zorder=4, clip_on=False))
    else:
        x, y = project(np.array(d['lon']), np.array(d['lat']))
        art = ax.scatter(x, y, c=d['values'], s=np.asarray(d['size']) * 2.4, cmap=cmap, norm=norm, edgecolors='none', alpha=0.82)
    if art is not None and d.get('colorbar'):
        side = False
        box = [1.018, 0.12, 0.029, 0.77] if side else [0.18, -0.06, 0.64, 0.041]
        cb = ax.figure.colorbar(art, cax=ax.inset_axes(box), orientation='vertical' if side else 'horizontal')
        cb.set_ticks(np.linspace(d['vmin'], d['vmax'], 3 if small(ax) else 5))
        cb.ax.tick_params(labelsize=4.4 if small(ax) else 5.4, length=1.5, pad=1)
        cb.outline.set_visible(False)
        cb.solids.set_rasterized(False)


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


COASTLINE = [
    [(-59.6, -80.0), (-59.9, -80.5), (-60.2, -81.0), (-62.3, -80.9), (-64.5, -80.9), (-65.7, -80.6), (-65.7, -80.5), (-66.3, -80.3), (-64.0, -80.3), (-61.9, -80.4), (-61.1, -80.0), (-60.6, -79.6), (-59.6, -80.0)],
    [(-159.2, -79.5), (-161.1, -79.6), (-162.4, -79.3), (-163.0, -78.9), (-163.1, -78.9), (-163.7, -78.6), (-163.7, -78.6), (-163.1, -78.2), (-161.2, -78.4), (-160.2, -78.7), (-159.5, -79.0), (-159.2, -79.5)],
    [(-45.2, -78.0), (-43.4, -79.5), (-46.5, -80.6), (-52.9, -81.0), (-51.9, -79.9), (-49.9, -78.8), (-48.7, -78.0), (-45.2, -78.0)],
    [(-121.2, -73.5), (-119.9, -73.7), (-118.7, -73.5), (-119.3, -73.8), (-120.2, -74.1), (-121.6, -74.0), (-122.6, -73.7), (-122.6, -73.7), (-122.4, -73.3), (-121.2, -73.5)],
    [(-125.6, -73.5), (-124.0, -73.9), (-124.6, -73.8), (-125.9, -73.7), (-127.3, -73.5), (-127.3, -73.5), (-126.6, -73.2), (-125.6, -73.5)],
    [(-99.0, -71.9), (-97.9, -72.1), (-96.8, -72.0), (-96.2, -72.5), (-97.0, -72.4), (-98.2, -72.5), (-99.4, -72.4), (-100.8, -72.5), (-101.8, -72.3), (-102.3, -71.9), (-102.3, -71.9), (-101.7, -71.7), (-100.4, -71.9), (-99.0, -71.9)],
    [(-68.5, -71.0), (-68.8, -72.2), (-72.4, -72.5), (-74.2, -72.4), (-73.9, -71.3), (-72.1, -71.2), (-71.7, -69.5), (-69.7, -69.3), (-68.7, -70.5)],
    [(-58.6, -64.2), (-60.6, -64.3), (-62.5, -65.1), (-62.1, -66.2), (-64.3, -66.8), (-65.7, -68.0), (-64.0, -68.9), (-62.6, -70.0), (-61.5, -71.1), (-61.0, -72.8), (-61.4, -74.1), (-63.7, -74.9), (-67.2, -75.8), (-70.6, -76.6), (-75.6, -76.7), (-75.4, -77.3), (-74.8, -78.2), (-78.0, -78.8), (-76.6, -79.9), (-71.4, -80.7), (-65.7, -81.5), (-59.7, -82.4), (-57.0, -82.9), (-51.5, -82.0), (-44.8, -81.8), (-40.8, -81.4), (-34.4, -80.9), (-28.5, -80.3), (-29.7, -79.3), (-35.6, -79.5), (-35.3, -78.1), (-31.0, -77.4), (-27.5, -76.5), (-23.9, -76.2), (-20.0, -75.7), (-16.6, -74.8), (-16.5, -73.9), (-14.4, -73.0), (-11.5, -72.0), (-9.1, -71.3), (-7.4, -71.3), (-5.5, -71.4), (-1.8, -71.2), (0.9, -71.3), (4.1, -70.9), (7.1, -70.2), (9.5, -70.0), (12.0, -70.6), (14.7, -70.0), (17.0, -69.9), (20.4, -70.0), (22.6, -70.7), (26.0, -70.5), (29.2, -70.2), (32.0, -69.7), (33.9, -68.5), (36.2, -69.2), (38.6, -69.8), (40.9, -68.9), (44.1, -68.3), (46.5, -67.6), (49.0, -67.1), (50.9, -66.5), (53.6, -65.9), (56.4, -66.0), (58.1, -67.0), (60.6, -67.7), (63.2, -67.8), (66.0, -67.7), (68.9, -67.9), (69.6, -69.7), (67.9, -70.7), (68.4, -71.4), (69.9, -72.3), (71.9, -71.3), (73.3, -70.4), (75.6, -69.7), (78.1, -69.1), (80.1, -68.1), (82.1, -67.4), (84.7, -67.2), (87.5, -66.9), (88.8, -67.0), (91.6, -67.1), (94.2, -67.1), (96.7, -67.2), (99.7, -67.2), (101.6, -66.3), (104.2, -66.0), (107.2, -67.0), (110.2, -66.7), (112.9, -66.1), (114.9, -66.4), (117.4, -66.9), (120.9, -67.2), (123.2, -66.5), (126.1, -66.6), (128.8, -66.8), (131.8, -66.4), (134.8, -66.2), (135.7, -65.6), (136.6, -66.8), (139.9, -66.9), (143.1, -66.8), (146.2, -67.2), (147.7, -68.1), (151.5, -68.7), (154.3, -68.6), (156.8, -69.4), (159.7, -70.0), (162.7, -70.7), (166.1, -70.8), (169.5, -71.2), (171.1, -72.1), (169.8, -73.2), (167.4, -74.2), (165.0, -75.1), (163.6, -76.2), (164.1, -77.5), (166.6, -78.3), (163.7, -79.1), (160.7, -80.2), (161.1, -81.3), (163.7, -82.4), (168.9, -83.3), (172.5, -84.1), (178.3, -84.5), (-180, -90), (-179.1, -84.1), (-176.9, -84.3), (-176.1, -84.1), (-174.4, -84.5), (-170.0, -83.9), (-167.0, -84.6), (-158.1, -85.4), (-148.5, -85.6), (-142.9, -84.6), (-150.9, -83.9), (-153.0, -82.8), (-154.5, -81.8), (-154.4, -81.2), (-148.9, -81.0), (-146.8, -79.9), (-151.6, -79.3), (-156.0, -78.7), (-158.4, -76.9), (-155.3, -77.2), (-151.3, -77.4), (-147.6, -76.6), (-146.5, -75.7), (-144.3, -75.5), (-140.2, -75.1), (-136.4, -74.5), (-133.7, -74.4), (-129.6, -74.5), (-125.4, -74.5), (-121.1, -74.5), (-117.5, -74.0), (-113.9, -73.7), (-112.3, -74.7), (-108.7, -74.9), (-104.9, -74.9), (-100.6, -75.3), (-101.3, -74.2), (-103.3, -73.4), (-101.6, -72.8), (-98.1, -73.2), (-95.0, -73.5), (-91.4, -73.4), (-88.4, -73.0), (-85.2, -73.5), (-81.5, -73.9), (-79.3, -73.5), (-76.2, -74.0), (-72.8, -73.4), (-68.9, -73.0), (-67.1, -72.0), (-67.9, -70.9), (-68.5, -69.7), (-67.6, -68.5), (-67.7, -67.3), (-66.1, -66.2), (-64.2, -65.2), (-62.0, -64.6), (-59.9, -64.0), (-57.8, -63.3), (-58.6, -64.2)],
    [(-67.8, -53.9), (-65.5, -55.2), (-67.3, -55.3), (-70.0, -55.2), (-73.3, -54.0), (-72.4, -53.7), (-70.3, -52.9), (-68.6, -52.6)],
    [(-58.5, -51.1), (-57.8, -51.5), (-58.0, -51.9), (-59.4, -52.2), (-59.9, -51.9), (-60.7, -52.3), (-61.2, -51.9), (-60, -51.2), (-59.1, -51.5), (-58.5, -51.1)],
    [(70.3, -49.7), (68.7, -49.8), (68.7, -49.2), (68.9, -48.8), (68.9, -48.6), (69.6, -48.9), (70.5, -49.1), (70.6, -49.3), (70.3, -49.7)],
    [(145.4, -40.8), (146.4, -41.1), (146.9, -41.0), (147.7, -40.8), (148.3, -40.9), (148.4, -42.1), (148.0, -42.4), (147.9, -43.2), (147.6, -42.9), (146.9, -43.6), (146.7, -43.6), (146.0, -43.5), (145.4, -42.7), (145.3, -42.0), (144.7, -41.2), (144.7, -40.7), (145.4, -40.8)],
    [(173.0, -40.9), (174.2, -41.3), (173.2, -43.0), (172.3, -43.9), (170.6, -45.9), (168.4, -46.6), (166.5, -45.9), (168.9, -43.9), (171.1, -42.5), (172.1, -41.0)],
    [(174.6, -36.2), (175.8, -36.8), (177.4, -38.0), (178.3, -38.6), (176.9, -39.4), (176.5, -40.6), (175.1, -41.4), (174.9, -39.9), (174.6, -38.8), (174.3, -36.7), (173.1, -35.2), (173.6, -35.0)],
    [(167.1, -22.2), (166.7, -22.4), (166.2, -22.1), (165.5, -21.7), (164.8, -21.1), (164.2, -20.4), (164.0, -20.1), (164.5, -20.1), (165.0, -20.5), (165.5, -20.8), (165.8, -21.1), (166.6, -21.7), (167.1, -22.2)],
    [(178.4, -17.3), (178.7, -17.6), (178.6, -18.2), (177.9, -18.3), (177.4, -18.2), (177.3, -17.7), (177.7, -17.4), (178.1, -17.5), (178.4, -17.3)],
    [(179.4, -16.8), (178.7, -17.0), (178.6, -16.6), (179.1, -16.4), (179.4, -16.4), (180, -16.1), (180, -16.6), (179.4, -16.8)],
    [(-179.9, -16.5), (-180, -16.6), (-180, -16.1), (-179.8, -16.0), (-179.9, -16.5)],
    [(167.8, -16.5), (167.5, -16.6), (167.2, -16.2), (167.2, -15.9), (167.8, -16.5)],
    [(167.1, -14.9), (167.3, -15.7), (167.0, -15.6), (166.8, -15.7), (166.6, -15.4), (166.6, -14.6), (167.1, -14.9)],
    [(50.1, -13.6), (50.4, -15.7), (49.7, -15.7), (49.5, -17.1), (48.5, -20.5), (47.1, -24.9), (44.8, -25.3), (43.7, -23.6), (43.4, -21.3), (44.4, -20.1), (44.0, -18.3), (44.4, -16.2), (45.9, -15.8), (47.7, -14.6), (48.3, -13.8), (49.2, -12.0), (50.1, -13.6)],
    [(143.6, -13.8), (144.9, -14.6), (145.5, -16.3), (146.2, -17.8), (147.5, -19.5), (148.7, -20.6), (150.1, -22.1), (150.9, -23.5), (152.9, -25.3), (153.1, -27.3), (153.3, -29.5), (152.9, -31.6), (151.3, -33.8), (150.3, -35.7), (150.0, -37.4), (147.4, -38.2), (145.5, -38.6), (144.5, -38.1), (142.2, -38.4), (140.0, -37.4), (139.1, -35.7), (138.2, -34.4), (137.4, -34.7), (137.8, -32.9), (136.0, -34.9), (134.6, -33.2), (133.0, -32.0), (129.5, -31.6), (126.1, -32.2), (124.0, -33.5), (122.2, -34.0), (119.9, -34.0), (118.5, -34.7), (116.6, -35.0), (115.0, -33.6), (115.7, -32.9), (115.2, -30.6), (114.6, -28.8), (114.0, -27.3), (113.8, -26.5), (114.2, -26.3), (113.6, -24.7), (113.7, -23.6), (114.1, -21.8), (115.5, -21.5), (117.2, -20.6), (118.8, -20.3), (119.8, -20.0), (121.7, -18.7), (122.3, -17.3), (123.9, -17.1), (124.3, -16.3), (125.2, -14.7), (126.1, -14.3), (127.1, -13.8), (129.0, -14.9), (129.9, -13.6), (130.6, -12.5), (132.6, -12.1), (132.4, -11.1), (134.4, -12.0), (135.9, -12.0), (137.0, -12.4), (136.0, -13.3), (135.4, -14.7), (137.1, -15.9), (138.6, -16.8), (140.2, -17.7), (141.3, -16.4), (141.6, -14.6), (141.7, -12.9), (141.9, -11.9), (142.5, -10.7), (143.1, -11.9), (143.6, -13.4)],
    [(162.1, -10.5), (162.4, -10.8), (161.7, -10.8), (161.3, -10.2), (161.9, -10.4), (162.1, -10.5)],
    [(120.7, -10.2), (120.3, -10.3), (119.0, -9.6), (119.9, -9.4), (120.4, -9.7), (120.8, -10.0), (120.7, -10.2)],
    [(160.9, -9.9), (160.5, -9.9), (159.8, -9.8), (159.6, -9.6), (159.7, -9.2), (160.4, -9.4), (160.7, -9.6), (160.9, -9.9)],
    [(161.7, -9.6), (161.5, -9.8), (160.8, -8.9), (160.6, -8.3), (160.9, -8.3), (161.3, -9.1), (161.7, -9.6)],
    [(124.4, -10.1), (123.6, -10.4), (123.5, -10.2), (123.6, -9.9), (124.0, -9.3), (125.0, -8.9), (125.1, -8.7), (125.9, -8.4), (126.6, -8.4), (127.0, -8.3), (127.3, -8.4), (127.0, -8.7), (125.9, -9.1), (125.1, -9.4), (124.4, -10.1)],
    [(117.9, -8.1), (118.3, -8.4), (118.9, -8.3), (119.1, -8.7), (118.0, -8.9), (117.3, -9.0), (116.7, -9.0), (117.1, -8.5), (117.6, -8.4), (117.9, -8.1)],
    [(122.9, -8.1), (122.8, -8.6), (121.3, -8.9), (119.9, -8.8), (119.9, -8.4), (120.7, -8.2), (121.3, -8.5), (122.0, -8.5), (122.9, -8.1)],
    [(159.9, -8.3), (159.9, -8.5), (159.1, -8.1), (158.6, -7.8), (158.2, -7.4), (158.4, -7.3), (158.8, -7.6), (159.6, -8.0), (159.9, -8.3)],
    [(157.5, -7.3), (157.3, -7.4), (156.9, -7.2), (156.5, -6.8), (156.5, -6.6), (157.1, -7.0), (157.5, -7.3)],
    [(108.6, -6.8), (112.6, -6.9), (115.7, -8.4), (112.6, -8.4), (109.4, -7.7), (106.5, -7.4), (106.1, -5.9), (108.5, -6.4)],
    [(134.7, -6.2), (134.2, -6.9), (134.1, -6.1), (134.3, -5.8), (134.5, -5.4), (134.7, -5.7), (134.7, -6.2)],
    [(155.9, -6.8), (155.6, -6.9), (155.2, -6.5), (154.7, -5.9), (154.5, -5.1), (154.7, -5.0), (154.8, -5.3), (155.1, -5.6), (155.5, -6.2), (156.0, -6.5), (155.9, -6.8)],
    [(152.0, -5.5), (150.8, -6.1), (148.9, -6.0), (149.3, -5.6), (150.1, -5.0), (151.1, -5.1), (152.1, -4.1), (152.0, -5.5)],
    [(127.2, -3.5), (126.9, -3.8), (126.2, -3.6), (126.0, -3.2), (127.0, -3.1), (127.2, -3.5)],
    [(130.5, -3.1), (130.8, -3.9), (130.0, -3.4), (129.2, -3.4), (128.6, -3.4), (127.9, -3.4), (128.1, -2.8), (129.4, -2.8), (130.5, -3.1)],
    [(153.1, -4.5), (152.8, -4.8), (152.6, -4.2), (152.4, -3.8), (152.0, -3.5), (151.4, -3.0), (150.7, -2.7), (150.9, -2.5), (151.5, -2.8), (151.8, -3.0), (152.2, -3.2), (152.6, -3.7), (153.0, -4.0), (153.1, -4.5)],
    [(134.1, -1.2), (136.3, -2.3), (139.2, -2.1), (142.7, -3.3), (145.8, -4.9), (147.9, -6.6), (148.1, -8.0), (149.3, -9.5), (150.8, -10.3), (149.8, -10.4), (147.1, -9.5), (144.7, -7.6), (143.4, -9.0), (141.0, -9.1), (138.9, -8.4), (138.7, -7.3), (136.0, -4.5), (133.4, -4.0), (132.8, -3.3), (133.8, -2.5), (131.8, -1.6), (131.9, -0.7), (134.1, -1.2)],
    [(125.2, 1.4), (122.7, 0.4), (120.0, -0.5), (123.3, -0.6), (122.4, -1.5), (122.3, -3.5), (122.6, -5.6), (121.7, -4.9), (120.9, -3.6), (120.4, -4.1), (119.4, -5.4), (119.1, -3.5), (119.3, -1.4), (120.9, 1.3), (124.1, 0.9)],
    [(128.7, 1.1), (128.6, 0.3), (128.1, 0.4), (128.0, -0.3), (128.4, -0.8), (128.1, -0.9), (127.7, -0.3), (127.4, 1.0), (127.6, 1.8), (127.9, 2.2), (128.0, 1.6), (128.6, 1.5), (128.7, 1.1)],
    [(105.8, -5.9), (102.6, -4.2), (100.9, -2.1), (99.0, 1.0), (97.2, 3.3), (95.3, 5.5), (98.4, 4.3), (100.6, 2.1), (103.1, 0.6), (104.0, -1.1), (104.9, -2.3), (105.9, -4.3)],
    [(117.9, 1.8), (117.5, 0.1), (116.5, -2.5), (114.9, -4.1), (113.3, -3.1), (111.0, -3.0), (109.6, -1.3), (109.1, 1.3), (111.2, 1.9), (113.0, 3.1), (114.6, 4.9), (116.7, 6.9), (117.7, 6.0), (119.1, 5.0), (117.9, 4.1), (117.9, 1.8)],
    [(126.4, 8.4), (126.2, 6.3), (125.7, 6.0), (123.9, 6.9), (123.3, 7.4), (121.9, 7.2), (123.5, 8.7), (124.8, 9.0), (126.2, 9.3)],
    [(81.2, 6.2), (80.3, 6.0), (79.9, 6.8), (79.7, 8.2), (80.1, 9.8), (80.8, 9.3), (81.3, 8.6), (81.8, 7.5), (81.6, 6.5), (81.2, 6.2)],
    [(-60.9, 10.1), (-61.8, 10), (-62.0, 10.1), (-61.7, 10.4), (-61.7, 10.8), (-61.1, 10.9), (-60.9, 10.9), (-60.9, 10.1)],
    [(124.0, 10.3), (123.6, 10.0), (123.3, 9.3), (123.0, 9.0), (122.4, 9.7), (122.6, 10.0), (122.8, 10.3), (122.9, 10.9), (123.5, 10.9), (123.3, 10.3), (124.1, 11.2), (124.0, 10.3)],
    [(118.5, 9.3), (117.2, 8.4), (117.7, 9.1), (118.4, 9.7), (119.0, 10.4), (119.5, 11.4), (119.7, 10.6), (119.0, 10.0), (118.5, 9.3)],
    [(121.9, 11.9), (122.5, 11.6), (123.1, 11.6), (123.1, 11.2), (122.6, 10.7), (122.0, 10.4), (122.0, 10.9), (122.0, 11.4), (121.9, 11.9)],
    [(125.5, 12.2), (125.8, 11.0), (125.0, 11.3), (125.0, 11.0), (125.3, 10.4), (124.8, 10.1), (124.8, 10.8), (124.5, 10.9), (124.3, 11.5), (124.9, 11.4), (124.9, 11.8), (124.3, 12.6), (125.2, 12.5), (125.5, 12.2)],
    [(121.5, 13.1), (121.3, 12.2), (120.8, 12.7), (120.3, 13.5), (121.2, 13.4), (121.5, 13.1)],
    [(121.3, 18.5), (122.3, 18.2), (122.3, 16.3), (121.7, 14.3), (124.0, 13.8), (124.1, 12.5), (122.7, 13.2), (120.6, 13.9), (120.7, 14.8), (119.9, 15.4), (120.4, 17.6)],
    [(-65.6, 18.2), (-65.8, 18.0), (-66.6, 18.0), (-67.2, 17.9), (-67.2, 18.4), (-67.1, 18.5), (-66.3, 18.5), (-65.8, 18.4), (-65.6, 18.2)],
    [(-76.9, 17.9), (-77.2, 17.7), (-77.8, 17.9), (-78.3, 18.2), (-78.2, 18.5), (-77.8, 18.5), (-77.6, 18.5), (-76.9, 18.4), (-76.4, 18.2), (-76.2, 17.9), (-76.9, 17.9)],
    [(-72.6, 19.9), (-70.8, 19.9), (-69.8, 19.3), (-68.8, 19.0), (-69.2, 18.4), (-70.1, 18.2), (-71.0, 18.3), (-71.7, 18.0), (-73.5, 18.2), (-74.4, 18.7), (-72.3, 18.7), (-73.4, 19.6)],
    [(110.3, 18.7), (109.5, 18.2), (108.7, 18.5), (108.6, 19.4), (109.1, 19.8), (110.2, 20.1), (110.8, 20.1), (111.0, 19.7), (110.6, 19.3), (110.3, 18.7)],
    [(-155.5, 19.1), (-155.7, 18.9), (-155.9, 19.1), (-155.9, 19.3), (-156.1, 19.7), (-156.0, 19.8), (-155.9, 20.0), (-155.9, 20.2), (-155.9, 20.3), (-155.8, 20.2), (-155.4, 20.1), (-155.2, 20.0), (-155.1, 19.9), (-154.8, 19.5), (-154.8, 19.5), (-155.2, 19.2), (-155.5, 19.1)],
    [(-156.1, 20.6), (-156.4, 20.6), (-156.6, 20.8), (-156.7, 20.9), (-156.7, 20.9), (-156.6, 21.0), (-156.3, 20.9), (-156.0, 20.8), (-156.1, 20.6)],
    [(-156.8, 21.2), (-156.8, 21.1), (-157.3, 21.1), (-157.3, 21.2), (-156.8, 21.2)],
    [(-157.7, 21.3), (-157.7, 21.3), (-157.8, 21.3), (-158.1, 21.3), (-158.3, 21.5), (-158.3, 21.6), (-158.0, 21.7), (-157.9, 21.7), (-157.7, 21.3)],
    [(-159.3, 22.0), (-159.5, 21.9), (-159.8, 22.1), (-159.7, 22.1), (-159.6, 22.2), (-159.4, 22.2), (-159.3, 22.0)],
    [(-79.7, 22.8), (-78.0, 22.3), (-76.2, 21.2), (-74.9, 20.7), (-75.0, 19.9), (-77.8, 19.9), (-78.1, 20.7), (-79.3, 21.6), (-81.8, 22.2), (-82.8, 22.7), (-84.1, 21.9), (-84.4, 22.2), (-83.3, 23.0), (-81.4, 23.1)],
    [(-77.5, 23.8), (-77.8, 23.7), (-78.0, 24.3), (-78.4, 24.6), (-78.2, 25.2), (-77.9, 25.2), (-77.5, 24.3), (-77.5, 23.8)],
    [(121.2, 22.8), (120.7, 22.0), (120.2, 22.8), (120.1, 23.6), (120.7, 24.5), (121.5, 25.3), (122.0, 25.0), (121.8, 24.4), (121.2, 22.8)],
    [(-77.8, 26.6), (-78.9, 26.4), (-79.0, 26.8), (-78.5, 26.9), (-77.8, 26.8), (-77.8, 26.6)],
    [(-77, 26.6), (-77.2, 25.9), (-77.4, 26.0), (-77.3, 26.5), (-77.8, 26.9), (-77.8, 27.0), (-77, 26.6)],
    [(134.6, 34.1), (134.8, 33.8), (134.2, 33.2), (133.8, 33.5), (133.3, 33.3), (133.0, 32.7), (132.4, 33.0), (132.4, 33.5), (132.9, 34.1), (133.5, 33.9), (133.9, 34.4), (134.6, 34.1)],
    [(34.6, 35.7), (33.9, 35.2), (34.0, 35.1), (34.0, 35.0), (33.0, 34.6), (32.5, 34.7), (32.3, 35.1), (32.7, 35.1), (32.8, 35.1), (32.9, 35.4), (33.7, 35.4), (34.6, 35.7)],
    [(23.7, 35.7), (24.2, 35.4), (25.0, 35.4), (25.8, 35.4), (25.7, 35.2), (26.3, 35.3), (26.2, 35.0), (24.7, 34.9), (24.7, 35.1), (23.5, 35.3), (23.7, 35.7)],
    [(15.5, 38.2), (15.2, 37.4), (15.3, 37.1), (15.1, 36.6), (14.3, 37.0), (13.8, 37.1), (12.4, 37.6), (12.6, 38.1), (13.7, 38.0), (14.8, 38.1), (15.5, 38.2)],
    [(9.2, 41.2), (9.8, 40.5), (9.7, 39.2), (9.2, 39.2), (8.8, 38.9), (8.4, 39.2), (8.4, 40.4), (8.2, 41.0), (8.7, 40.9), (9.2, 41.2)],
    [(141.0, 37.1), (140.3, 35.1), (135.8, 33.5), (133.3, 34.4), (132.0, 33.1), (130.2, 31.4), (129.4, 33.3), (131.9, 34.7), (135.7, 35.5), (138.9, 37.8), (139.9, 40.6), (141.9, 40.0), (141.0, 37.1)],
    [(9.6, 42.2), (9.2, 41.4), (8.8, 41.6), (8.5, 42.3), (8.7, 42.6), (9.4, 43.0), (9.6, 42.2)],
    [(143.9, 44.2), (144.6, 44.0), (145.3, 44.4), (145.5, 43.3), (144.1, 43.0), (143.2, 42.0), (141.6, 42.7), (141.1, 41.6), (140.0, 41.6), (139.8, 42.6), (140.3, 43.3), (141.4, 43.4), (141.7, 44.8), (142.0, 45.6), (143.1, 44.5), (143.9, 44.2)],
    [(-63.7, 46.6), (-62.9, 46.4), (-62.0, 46.4), (-62.5, 46.0), (-62.9, 46.0), (-64.1, 46.4), (-64.4, 46.7), (-64.0, 47.0), (-63.7, 46.6)],
    [(-61.8, 49.1), (-62.3, 49.1), (-63.6, 49.4), (-64.5, 49.9), (-64.2, 50.0), (-62.9, 49.7), (-61.8, 49.3), (-61.8, 49.1)],
    [(-123.5, 48.5), (-124.0, 48.4), (-125.7, 48.8), (-126.0, 49.2), (-126.9, 49.5), (-127.0, 49.8), (-128.1, 50.0), (-128.4, 50.5), (-128.4, 50.8), (-127.3, 50.6), (-126.7, 50.4), (-125.8, 50.3), (-125.4, 50.0), (-124.9, 49.5), (-123.9, 49.1), (-123.5, 48.5)],
    [(-56.1, 50.7), (-55.5, 49.9), (-54.5, 49.6), (-53.1, 48.7), (-53.1, 46.7), (-54.0, 47.6), (-56.0, 46.9), (-57.3, 47.6), (-58.8, 48.3), (-57.4, 50.7), (-55.4, 51.6)],
    [(-132.7, 54.0), (-132.7, 54.0), (-132.7, 54.0), (-132.7, 54.0), (-131.7, 54.1), (-132.0, 53.0), (-131.2, 52.2), (-131.6, 52.2), (-132.2, 52.6), (-132.5, 53.1), (-133.1, 53.4), (-133.2, 53.9), (-133.2, 54.2), (-132.7, 54.0)],
    [(143.6, 50.7), (142.6, 47.9), (142.7, 46.7), (142.0, 47.8), (142.2, 51.0), (142.6, 53.8), (142.9, 53.7), (143.6, 50.7)],
    [(-6.8, 52.3), (-8.6, 51.7), (-10.0, 51.8), (-9.2, 52.9), (-9.7, 53.9), (-8.3, 54.7), (-7.6, 55.1), (-6.7, 55.2), (-5.7, 54.6), (-6.2, 53.9), (-6.0, 53.2), (-6.8, 52.3)],
    [(12.7, 55.6), (12.1, 54.8), (11.0, 55.4), (10.9, 55.8), (12.4, 56.1), (12.7, 55.6)],
    [(-153.0, 57.1), (-154.0, 56.7), (-154.5, 57.0), (-154.7, 57.5), (-153.8, 57.8), (-153.2, 58.0), (-152.6, 57.9), (-152.1, 57.6), (-153.0, 57.1)],
    [(-3.0, 58.6), (-2.0, 57.7), (-2.1, 55.9), (0.2, 53.3), (1.6, 52.1), (0.6, 50.8), (-3.0, 50.7), (-5.2, 50.0), (-3.4, 51.4), (-4.2, 52.3), (-3.1, 53.4), (-4.8, 54.8), (-5.0, 55.8), (-6.1, 56.8), (-4.2, 58.6)],
    [(-165.6, 59.9), (-166.2, 59.8), (-166.8, 59.9), (-167.5, 60.2), (-166.5, 60.4), (-165.7, 60.3), (-165.6, 59.9)],
    [(-79.3, 62.2), (-79.7, 61.6), (-80.1, 61.7), (-80.4, 62.0), (-80.3, 62.1), (-79.9, 62.4), (-79.5, 62.4), (-79.3, 62.2)],
    [(-81.9, 62.7), (-83.1, 62.2), (-83.8, 62.2), (-84.0, 62.5), (-83.3, 62.9), (-81.9, 62.9), (-81.9, 62.7)],
    [(-171.7, 63.8), (-171.1, 63.6), (-170.5, 63.7), (-169.7, 63.4), (-168.7, 63.3), (-168.8, 63.2), (-169.5, 63.0), (-170.3, 63.2), (-170.7, 63.4), (-171.6, 63.3), (-171.8, 63.4), (-171.7, 63.8)],
    [(-85.2, 65.7), (-85.0, 65.2), (-84.5, 65.4), (-83.9, 65.1), (-82.8, 64.8), (-81.6, 64.5), (-81.6, 64.0), (-80.8, 64.1), (-80.1, 63.7), (-81.0, 63.4), (-82.5, 63.7), (-83.1, 64.1), (-84.1, 63.6), (-85.5, 63.1), (-85.9, 63.6), (-87.2, 63.5), (-86.4, 64.0), (-86.2, 64.8), (-85.9, 65.7), (-85.2, 65.7)],
    [(-14.5, 66.5), (-14.7, 65.8), (-13.6, 65.1), (-14.9, 64.4), (-17.8, 63.7), (-18.7, 63.5), (-20.0, 63.6), (-22.8, 64.0), (-21.8, 64.4), (-24.0, 64.9), (-22.2, 65.1), (-22.2, 65.4), (-24.3, 65.6), (-23.7, 66.3), (-22.1, 66.4), (-20.6, 65.7), (-19.1, 66.3), (-17.8, 66.0), (-16.2, 66.5), (-14.5, 66.5)],
    [(-75.9, 67.1), (-77.0, 67.1), (-77.2, 67.6), (-76.8, 68.1), (-75.9, 68.3), (-75.1, 68.0), (-75.1, 67.6), (-75.2, 67.4), (-75.9, 67.1)],
    [(-175.0, 66.6), (-171.9, 66.9), (-172.5, 65.4), (-173.9, 64.3), (-176.2, 65.4), (-178.9, 65.7), (-179.4, 65.4), (-177.6, 68.2)],
    [(-95.6, 69.1), (-96.3, 68.8), (-97.6, 69.1), (-98.4, 69.0), (-99.8, 69.4), (-98.9, 69.7), (-98.2, 70.1), (-97.2, 69.9), (-96.6, 69.7), (-96.3, 69.5), (-95.6, 69.1)],
    [(180, 70.8), (178.9, 70.8), (178.7, 71.1), (180, 71.5), (180, 70.8)],
    [(-178.7, 70.9), (-180, 70.8), (-180, 71.5), (-179.9, 71.6), (-179.0, 71.6), (-177.6, 71.3), (-177.7, 71.1), (-178.7, 70.9)],
    [(-90.5, 69.5), (-88.0, 68.6), (-86.3, 67.9), (-84.1, 69.8), (-81.2, 68.7), (-81.4, 67.1), (-85.8, 66.6), (-87.3, 64.8), (-90.7, 63.6), (-93.2, 62.0), (-94.7, 58.9), (-92.3, 57.1), (-88.0, 56.5), (-85.0, 55.3), (-82.4, 54.3), (-79.9, 51.2), (-79.1, 54.1), (-77.1, 55.8), (-77.3, 58.1), (-77.8, 60.8), (-75.7, 62.3), (-72.9, 62.1), (-69.6, 61.1), (-68.4, 58.8), (-65.2, 59.9), (-62.5, 58.2), (-60.5, 55.8), (-57.3, 54.6), (-55.8, 53.3), (-57.1, 51.4), (-61.7, 50.1), (-66.4, 50.2), (-70.0, 47.7), (-68.7, 48.3), (-64.2, 48.7), (-64.5, 46.2), (-60.5, 47.0), (-61.0, 45.3), (-65.4, 43.5), (-64.4, 45.3), (-67.0, 44.8), (-70.1, 43.7), (-70.8, 42.3), (-70.2, 42.1), (-70.6, 41.5), (-72.3, 41.3), (-72.2, 41.1), (-74.0, 40.6), (-74.0, 40.4), (-75.0, 39.2), (-75.3, 39.0), (-75.4, 38.0), (-75.7, 37.9), (-76.5, 38.7), (-76.3, 37.9), (-75.9, 36.6), (-77.4, 34.5), (-79.1, 33.5), (-80.9, 32.0), (-81.3, 30.0), (-80.5, 28.0), (-80.1, 25.8), (-81.2, 25.2), (-82.2, 26.7), (-82.7, 28.6), (-84.1, 30.1), (-85.8, 30.2), (-88.4, 30.4), (-89.4, 29.9), (-89.4, 29.2), (-90.9, 29.1), (-93.2, 29.8), (-95.6, 28.7), (-97.4, 27.4), (-97.1, 25.9), (-97.5, 25.0), (-97.9, 22.4), (-97.2, 20.6), (-95.9, 18.8), (-93.5, 18.4), (-91.4, 18.9), (-90.5, 20.7), (-88.5, 21.5), (-86.8, 21.3), (-87.6, 19.6), (-87.8, 18.3), (-88.3, 18.4), (-88.3, 17.6), (-88.2, 17.0), (-88.7, 16.2), (-88.5, 15.9), (-87.9, 15.9), (-87.4, 15.8), (-86.1, 15.9), (-85.4, 15.9), (-84.5, 15.9), (-83.8, 15.4), (-83.2, 14.9), (-83.4, 14.0), (-83.5, 12.9), (-83.7, 11.9), (-83.8, 11.1), (-83.0, 10.0), (-82.2, 9.0), (-81.4, 8.8), (-79.9, 9.3), (-79.1, 9.5), (-77.7, 8.9), (-76.1, 9.3), (-75.5, 10.6), (-74.2, 11.3), (-72.2, 12.0), (-71.1, 12.1), (-71.9, 11.4), (-72.1, 9.9), (-71.0, 9.9), (-70.2, 11.4), (-69.6, 11.5), (-68.2, 10.6), (-65.7, 10.2), (-64.3, 10.6), (-62.7, 10.4), (-60.8, 9.4), (-59.8, 8.4), (-58.5, 6.8), (-57.1, 6.0), (-55.0, 6.0), (-52.9, 5.4), (-51.3, 4.2), (-50.0, 1.7), (-50.4, -0.1), (-47.8, -0.6), (-44.4, -2.1), (-41.5, -2.9), (-37.2, -4.8), (-35.2, -5.5), (-35.1, -9.0), (-37.7, -12.2), (-39.0, -13.8), (-39.3, -17.9), (-40.8, -20.9), (-42.0, -23.0), (-45.4, -23.8), (-48.5, -25.9), (-48.7, -28.2), (-50.7, -31.0), (-52.7, -33.2), (-54.9, -35.0), (-57.1, -34.4), (-58.5, -34.4), (-56.7, -36.4), (-59.2, -38.7), (-62.1, -39.4), (-62.7, -41.0), (-65.1, -41.1), (-63.8, -42.0), (-65.2, -43.5), (-66.5, -45.0), (-66.6, -47.0), (-67.2, -48.7), (-69.1, -50.7), (-68.6, -52.3), (-70.8, -52.9), (-72.6, -53.5), (-75.3, -51.6), (-75.6, -48.7), (-75.6, -46.6), (-73.2, -44.5), (-73.7, -43.4), (-73.7, -39.9), (-73.6, -37.2), (-71.9, -33.9), (-71.4, -30.1), (-70.7, -25.7), (-70.2, -19.8), (-71.5, -17.4), (-76.0, -14.6), (-77.1, -12.2), (-79.4, -7.9), (-81.2, -6.1), (-81.1, -4.0), (-80.0, -2.2), (-80.8, -2.0), (-80.4, -0.3), (-79.5, 1.0), (-78.6, 1.8), (-77.9, 2.7), (-77.5, 4.1), (-77.3, 5.8), (-78.2, 7.5), (-78.4, 8.4), (-79.6, 8.9), (-80.4, 8.3), (-80.3, 7.4), (-81.1, 7.8), (-81.7, 8.1), (-82.8, 8.3), (-83.5, 8.4), (-83.6, 9.1), (-84.6, 9.6), (-84.9, 9.8), (-85.7, 9.9), (-85.7, 10.8), (-86.1, 11.4), (-87.2, 12.5), (-87.4, 12.9), (-87.8, 13.4), (-88.8, 13.3), (-90.1, 13.7), (-91.7, 14.1), (-93.9, 15.9), (-96.1, 15.8), (-98.0, 16.1), (-100.8, 17.2), (-102.5, 18.0), (-105.0, 19.3), (-105.4, 20.5), (-105.3, 21.4), (-106.0, 22.8), (-108.4, 25.2), (-109.3, 26.4), (-110.6, 27.9), (-112.2, 29.0), (-113.2, 30.8), (-114.2, 31.5), (-114.8, 30.9), (-113.6, 29.1), (-113.1, 28.4), (-112.5, 27.5), (-111.3, 25.7), (-110.7, 24.3), (-109.4, 23.4), (-110.0, 22.8), (-111.7, 24.5), (-112.3, 26.0), (-113.6, 26.6), (-115.1, 27.7), (-114.2, 28.1), (-115.5, 29.6), (-116.7, 31.6), (-117.9, 33.6), (-119.1, 34.1), (-120.6, 34.6), (-122.5, 37.6), (-123.7, 39.0), (-124.2, 41.1), (-124.1, 43.7), (-124.4, 47.7), (-123.1, 48.0), (-122.5, 48.2), (-124.9, 50.0), (-128.0, 51.7), (-129.3, 53.6), (-131.1, 55.2), (-133.5, 57.2), (-136.6, 58.2), (-140.8, 59.7), (-145.9, 60.5), (-148.0, 60.0), (-150.6, 59.4), (-151.4, 60.7), (-151.9, 60.7), (-153.3, 58.9), (-156.3, 57.4), (-158.4, 56.0), (-161.2, 55.4), (-164.8, 54.4), (-162.9, 55.3), (-160.1, 56.4), (-157.7, 57.6), (-158.2, 58.6), (-159.7, 58.9), (-161.4, 58.7), (-161.9, 59.6), (-164.7, 60.3), (-166.1, 61.5), (-164.6, 63.1), (-162.3, 63.5), (-161.0, 64.2), (-161.4, 64.8), (-163.5, 64.6), (-166.8, 65.1), (-164.5, 66.6), (-161.7, 66.1), (-164.4, 67.6), (-166.2, 68.9), (-162.9, 69.9), (-159.0, 70.9), (-155.1, 71.1), (-152.2, 70.8), (-149.7, 70.5), (-144.9, 70.0), (-141.0, 69.7), (-136.5, 68.9), (-132.9, 69.5), (-129.1, 69.8), (-127.4, 70.4), (-124.3, 69.4), (-121.5, 69.8), (-116.2, 68.8), (-115.3, 67.9), (-109.9, 68.0), (-108.8, 68.3), (-106.2, 68.8), (-103.2, 68.1), (-98.4, 67.8), (-96.1, 68.2), (-94.7, 68.1), (-96.5, 70.1), (-93.9, 71.8), (-92.4, 69.7)],
    [(-114.2, 73.1), (-111.1, 72.5), (-108.2, 71.7), (-107.5, 73.2), (-104.8, 71.7), (-101.0, 70.0), (-102.1, 69.1), (-106.0, 69.2), (-112.0, 68.6), (-115.2, 69.3), (-116.7, 70.1), (-112.4, 70.4), (-117.9, 70.5), (-117.7, 71.3), (-117.9, 72.7)],
    [(-104.5, 73.4), (-105.4, 72.8), (-106.9, 73.5), (-106.6, 73.6), (-105.3, 73.6), (-104.5, 73.4)],
    [(-76.3, 73.1), (-76.3, 72.8), (-77.3, 72.9), (-78.4, 72.9), (-79.5, 72.7), (-79.8, 72.8), (-80.9, 73.3), (-80.8, 73.7), (-80.4, 73.8), (-78.1, 73.7), (-76.3, 73.1)],
    [(-86.6, 73.2), (-82.3, 73.8), (-78.8, 72.4), (-74.2, 71.8), (-71.2, 70.9), (-67.0, 69.2), (-64.9, 67.8), (-62.2, 66.2), (-66.7, 66.4), (-67.1, 65.1), (-64.7, 63.4), (-68.8, 63.7), (-66.2, 61.9), (-72.2, 63.4), (-74.8, 64.7), (-78.6, 64.6), (-74.0, 65.5), (-72.7, 67.3), (-74.8, 68.6), (-77.3, 69.8), (-79.5, 69.9), (-87.1, 70.3), (-88.5, 71.2), (-89.4, 73.1), (-86.6, 73.2)],
    [(-100.4, 73.8), (-99.2, 73.6), (-97.4, 73.8), (-97.1, 73.5), (-98.1, 73.0), (-96.5, 72.6), (-96.7, 71.7), (-98.4, 71.3), (-99.3, 71.4), (-100.0, 71.7), (-102.5, 72.5), (-102.5, 72.8), (-100.4, 72.7), (-101.5, 73.4), (-100.4, 73.8)],
    [(143.6, 73.2), (142.1, 73.2), (140.0, 73.3), (139.9, 73.4), (140.8, 73.8), (142.1, 73.9), (143.5, 73.5), (143.6, 73.2)],
    [(-93.2, 72.8), (-94.3, 72.0), (-95.4, 72.1), (-96.0, 72.9), (-96.0, 73.4), (-95.5, 73.9), (-94.5, 74.1), (-92.4, 74.1), (-90.5, 73.9), (-92.0, 73.0), (-93.2, 72.8)],
    [(-120.5, 71.4), (-123.1, 70.9), (-123.6, 71.3), (-125.9, 71.9), (-125.6, 72.2), (-124.8, 73.0), (-123.9, 73.7), (-124.9, 74.3), (-121.5, 74.4), (-120.1, 74.2), (-117.6, 74.2), (-116.6, 73.9), (-115.5, 73.5), (-116.8, 73.2), (-119.2, 72.5), (-120.5, 71.8), (-120.5, 71.4)],
    [(150.7, 75.1), (149.6, 74.7), (148.0, 74.8), (146.1, 75.2), (146.4, 75.5), (148.2, 75.3), (150.7, 75.1)],
    [(-93.6, 75.0), (-94.2, 74.6), (-95.6, 74.7), (-96.8, 74.9), (-96.3, 75.4), (-94.9, 75.6), (-94.0, 75.3), (-93.6, 75.0)],
    [(145.1, 75.6), (144.3, 74.8), (140.6, 74.8), (139.0, 74.6), (137.0, 75.3), (137.5, 75.9), (138.8, 76.1), (141.5, 76.1), (145.1, 75.6)],
    [(-98.5, 76.7), (-97.7, 76.3), (-97.7, 75.7), (-98.2, 75), (-99.8, 74.9), (-100.9, 75.1), (-100.9, 75.6), (-102.5, 75.6), (-102.6, 76.3), (-101.5, 76.3), (-100.0, 76.6), (-98.6, 76.6), (-98.5, 76.7)],
    [(-108.2, 76.2), (-105.9, 76.0), (-109.7, 74.8), (-113.9, 74.7), (-117.7, 75.2), (-112.6, 76.1), (-110.5, 76.4), (-108.2, 76.2)],
    [(57.5, 70.7), (53.4, 71.2), (52.5, 72.2), (53.5, 73.7), (57.9, 75.6), (66.2, 76.8), (68.2, 76.2), (58.5, 74.3), (55.6, 71.5)],
    [(-94.7, 77.1), (-90.7, 76.4), (-89.2, 75.6), (-84.8, 75.7), (-80.1, 75.3), (-81.9, 74.4), (-88.2, 74.4), (-92.8, 75.4), (-96.0, 76.4), (-94.7, 77.1)],
    [(-116.2, 77.6), (-116.3, 76.9), (-117.1, 76.5), (-118.0, 76.5), (-119.9, 76.1), (-121.5, 75.9), (-122.9, 76.1), (-122.9, 76.1), (-121.2, 76.9), (-119.1, 77.5), (-117.6, 77.5), (-116.2, 77.6)],
    [(107.0, 77.0), (111.1, 76.7), (113.9, 75.3), (109.4, 74.2), (113.0, 74.0), (115.6, 73.8), (123.2, 73.0), (127.0, 73.6), (128.5, 72.0), (132.3, 71.8), (137.5, 71.3), (139.1, 72.4), (150.4, 71.6), (159.0, 70.9), (160.9, 69.4), (165.9, 69.5), (170.8, 69.0), (173.6, 69.8), (180, 69.0), (178.7, 64.5), (178.9, 63.3), (179.2, 62.3), (173.7, 61.7), (170.3, 59.9), (165.8, 60.2), (163.2, 59.2), (163.2, 57.6), (161.7, 55.3), (160.0, 53.2), (156.8, 51.0), (155.4, 55.4), (156.8, 57.8), (161.9, 60.3), (163.3, 62.5), (159.3, 61.8), (155.0, 59.1), (151.3, 59.5), (145.5, 59.3), (135.1, 54.7), (138.2, 53.8), (141.3, 53.1), (140.5, 50.0), (138.2, 46.3), (134.9, 43.4), (132.3, 43.3), (130.4, 42.3), (129.7, 40.9), (128.6, 40.2), (127.5, 39.3), (128.3, 38.6), (129.5, 35.6), (127.4, 34.5), (126.6, 35.7), (126.2, 37.7), (125.3, 37.7), (124.7, 38.1), (125.1, 38.8), (124.7, 39.7), (122.1, 39.2), (121.4, 39.8), (120.8, 40.6), (118.0, 39.2), (118.9, 37.9), (120.8, 37.9), (122.5, 36.9), (119.7, 35.6), (120.6, 33.4), (121.9, 30.9), (122.1, 29.8), (121.1, 28.1), (118.7, 24.5), (114.8, 22.7), (113.2, 22.1), (110.4, 20.3), (109.9, 21.4), (106.7, 20.7), (106.4, 18.0), (108.9, 15.3), (108.4, 11.0), (105.2, 8.6), (104.3, 10.5), (102.6, 12.2), (101.0, 13.4), (99.5, 10.8), (99.9, 9.2), (101.0, 6.9), (102.4, 6.1), (103.4, 4.2), (103.5, 2.8), (104.2, 1.3), (101.4, 2.8), (100.6, 4.8), (100.1, 6.5), (99.0, 7.9), (98.2, 8.4), (98.5, 10.7), (98.5, 13.1), (97.6, 16.1), (95.4, 15.7), (94.5, 17.3), (93.7, 19.7), (92.1, 21.2), (91.4, 22.8), (90.3, 21.8), (89.4, 22.0), (88.2, 21.7), (86.5, 20.2), (83.2, 17.7), (81.7, 16.3), (80.0, 15.1), (79.9, 12.1), (78.9, 9.5), (77.9, 8.3), (76.1, 10.3), (74.9, 12.7), (73.5, 16.0), (72.8, 20.4), (70.5, 20.9), (69.3, 22.8), (67.1, 24.7), (62.9, 25.2), (58.5, 25.6), (56.5, 27.1), (53.5, 26.8), (50.9, 28.8), (48.9, 30.3), (48.2, 29.5), (48.8, 27.7), (50.2, 26.7), (50.2, 25.6), (50.8, 24.8), (51.3, 26.1), (51.4, 24.6), (51.8, 24.0), (54.0, 24.1), (56.1, 26.1), (56.4, 25.9), (56.8, 24.2), (58.7, 23.6), (59.8, 22.5), (59.3, 21.4), (58.0, 20.5), (57.8, 19.1), (56.6, 18.6), (55.7, 17.9), (54.8, 17.0), (53.1, 16.7), (52.2, 15.6), (48.7, 14.0), (47.4, 13.6), (45.6, 13.3), (45.0, 12.7), (43.5, 12.6), (43.1, 14.1), (42.8, 15.3), (42.8, 16.3), (42.3, 17.5), (40.9, 19.5), (39.1, 21.3), (38.5, 23.7), (37.2, 24.9), (36.6, 25.8), (35.1, 28.1), (34.8, 29.0), (34.6, 29.1), (33.9, 27.6), (32.4, 29.9), (33.3, 27.7), (34.8, 25.0), (35.5, 23.1), (37.2, 21.0), (37.5, 18.6), (39.0, 16.8), (41.2, 14.5), (42.6, 13.0), (43.3, 12.0), (43.5, 11.3), (44.6, 10.4), (47.5, 11.1), (48.9, 11.4), (50.3, 11.7), (51.1, 11.7), (50.8, 10.3), (49.5, 6.8), (46.6, 2.9), (43.1, 0.3), (41.6, -1.7), (40.3, -2.6), (39.6, -4.3), (38.8, -6.5), (39.2, -7.7), (39.5, -9.1), (40.5, -10.8), (40.6, -14.2), (40.1, -16.1), (37.4, -17.6), (35.2, -19.6), (35.2, -21.3), (35.6, -22.1), (35.6, -23.7), (34.2, -24.8), (32.7, -26.1), (32.6, -27.5), (31.5, -29.3), (30.6, -30.4), (28.2, -32.8), (25.9, -33.7), (24.7, -34.0), (22.6, -33.9), (20.1, -34.8), (18.9, -34.4), (18.2, -33.9), (18.2, -32.4), (17.1, -29.9), (15.6, -27.8), (14.7, -25.4), (14.3, -22.1), (12.8, -19.7), (11.7, -17.3), (12.1, -14.9), (12.7, -13.1), (13.7, -11.3), (13.1, -9.8), (13.2, -8.6), (12.2, -6.3), (11.9, -5.0), (9.4, -2.1), (9.0, -0.5), (9.3, 1.2), (9.4, 3.7), (8.5, 4.5), (7.1, 4.5), (5.4, 4.9), (3.6, 6.3), (1.1, 5.9), (-2.0, 4.7), (-4.0, 5.2), (-6.5, 4.7), (-8.0, 4.4), (-10.8, 6.1), (-12.4, 7.3), (-13.2, 8.9), (-14.3, 10.0), (-14.8, 10.9), (-16.1, 11.5), (-16.6, 12.2), (-16.7, 13.6), (-17.2, 14.9), (-16.5, 16.7), (-16.3, 19.1), (-16.5, 20.6), (-17.0, 21.9), (-16.3, 23.0), (-15.1, 24.5), (-14.4, 26.3), (-12.6, 28.0), (-10.4, 29.1), (-9.4, 32.0), (-7.7, 33.7), (-5.9, 35.8), (-3.6, 35.4), (-1.2, 35.7), (1.5, 36.6), (5.3, 36.7), (7.7, 36.9), (10.2, 37.2), (11.1, 36.9), (10.9, 35.7), (10.3, 33.8), (11.5, 33.1), (13.9, 32.7), (16.6, 31.2), (19.6, 30.5), (20.1, 32.2), (22.9, 32.6), (23.9, 32.0), (26.5, 31.6), (28.9, 30.9), (31.0, 31.6), (32.2, 31.3), (34.3, 31.2), (34.8, 32.1), (35.1, 33.1), (36.0, 34.6), (35.8, 36.3), (34.7, 36.8), (31.7, 36.6), (29.7, 36.1), (27.0, 37.7), (26.2, 39.5), (29.2, 41.2), (33.5, 42.0), (38.3, 40.9), (41.6, 41.5), (40.9, 43.0), (38.7, 44.3), (37.4, 45.4), (39.1, 47.0), (37.4, 47.0), (35.0, 46.3), (36.5, 45.5), (33.9, 44.4), (32.5, 45.3), (33.3, 46.1), (30.7, 46.6), (29.6, 45.0), (28.6, 43.7), (28.0, 42.0), (28.8, 41.1), (26.4, 40.2), (25.4, 40.9), (24.4, 40.1), (22.8, 40.5), (23.4, 39.2), (24.0, 38.2), (23.4, 37.4), (22.5, 36.4), (21.1, 38.3), (20.2, 39.6), (19.4, 40.3), (19.5, 41.7), (18.9, 42.3), (16.9, 43.2), (15.4, 44.3), (14.3, 45.2), (13.7, 45.5), (13.1, 45.7), (12.3, 44.6), (14.0, 42.8), (16.2, 41.7), (17.5, 40.9), (18.3, 39.8), (16.4, 39.8), (16.6, 38.8), (15.7, 38.2), (15.7, 39.5), (14.7, 40.6), (12.9, 41.3), (10.5, 42.9), (8.9, 44.4), (7.4, 43.7), (3.1, 43.1), (2.1, 41.2), (0.1, 40.1), (-0.5, 38.3), (-2.1, 36.7), (-5.0, 36.3), (-6.2, 36.4), (-7.9, 36.8), (-8.7, 37.7), (-9.5, 38.7), (-9.0, 40.2), (-9.0, 41.5), (-9.4, 43.0), (-5.4, 43.6), (-1.9, 43.4), (-2.2, 47.1), (-4.6, 48.7), (-1.9, 49.8), (1.6, 50.9), (3.8, 51.6), (6.9, 53.5), (8.1, 53.5), (8.5, 55.0), (8.3, 56.8), (9.8, 57.4), (10.3, 56.9), (10.7, 56.1), (9.9, 55.0), (10.9, 54.0), (13.6, 54.1), (16.4, 54.5), (18.7, 54.4), (21.3, 55.2), (21.6, 57.4), (24.1, 57.0), (24.1, 58.3), (24.6, 59.5), (28.0, 59.5), (26.3, 60.4), (22.3, 60.4), (21.1, 62.6), (24.7, 64.9), (23.9, 66.0), (21.4, 64.4), (17.1, 61.3), (17.9, 59.0), (15.9, 56.1), (12.9, 55.4), (11.0, 58.9), (7.0, 58.1), (5.0, 62.0), (10.5, 64.5), (16.4, 68.6), (23.0, 70.2), (28.2, 71.2), (31.1, 69.6), (36.5, 69.1), (41.1, 66.8), (33.9, 66.8), (34.9, 64.4), (37.1, 64.3), (39.6, 64.5), (42.1, 66.5), (44.5, 66.8), (43.5, 68.6), (45.6, 67.6), (47.9, 66.9), (53.7, 68.9), (54.7, 68.1), (58.8, 68.9), (60.0, 69.5), (64.9, 69.2), (68.2, 69.1), (67.3, 69.9), (68.5, 71.9), (72.6, 72.8), (72.5, 71.1), (73.7, 68.4), (72.4, 66.2), (74.2, 67.3), (74.9, 69.0), (74.4, 70.6), (74.7, 72.8), (75.3, 71.3), (77.6, 72.3), (80.6, 72.6), (84.7, 73.8), (87.2, 75.1), (92.9, 75.8), (96.7, 75.9), (101.0, 76.9), (106.1, 77.4)],
    [(-93.8, 77.5), (-94.3, 77.5), (-96.2, 77.6), (-96.4, 77.8), (-94.4, 77.8), (-93.7, 77.6), (-93.8, 77.5)],
    [(-110.2, 77.7), (-112.1, 77.4), (-113.5, 77.7), (-112.7, 78.1), (-111.3, 78.2), (-109.9, 78.0), (-110.2, 77.7)],
    [(24.7, 77.9), (22.5, 77.4), (20.7, 77.7), (21.4, 77.9), (20.8, 78.3), (22.9, 78.5), (23.3, 78.1), (24.7, 77.9)],
    [(-109.7, 78.6), (-110.9, 78.4), (-112.5, 78.4), (-112.5, 78.6), (-111.5, 78.8), (-111.0, 78.8), (-109.7, 78.6)],
    [(-95.8, 78.1), (-97.3, 77.9), (-98.1, 78.1), (-98.6, 78.5), (-98.6, 78.9), (-97.3, 78.8), (-96.8, 78.8), (-95.6, 78.4), (-95.8, 78.1)],
    [(-100.1, 78.3), (-99.7, 77.9), (-101.3, 78.0), (-102.9, 78.3), (-105.2, 78.4), (-104.2, 78.7), (-105.4, 78.9), (-105.5, 79.3), (-103.5, 79.2), (-100.8, 78.8), (-100.1, 78.3)],
    [(105.1, 78.3), (99.4, 77.9), (101.3, 79.2), (102.1, 79.3), (102.8, 79.3), (105.4, 78.7), (105.1, 78.3)],
    [(18.3, 79.7), (21.5, 79.0), (19.0, 78.6), (18.5, 77.8), (17.6, 77.6), (17.1, 76.8), (15.9, 76.8), (13.8, 77.4), (14.7, 77.7), (13.2, 78.0), (11.2, 78.9), (10.4, 79.7), (13.2, 80.0), (13.7, 79.7), (15.1, 79.7), (15.5, 80.0), (17.0, 80.1), (18.3, 79.7)],
    [(25.4, 80.4), (27.4, 80.1), (25.9, 79.5), (23.0, 79.4), (20.1, 79.6), (19.9, 79.8), (18.5, 79.9), (17.4, 80.3), (20.5, 80.6), (21.9, 80.4), (22.9, 80.7), (25.4, 80.4)],
    [(51.1, 80.5), (49.8, 80.4), (48.9, 80.3), (48.8, 80.2), (47.6, 80.0), (46.5, 80.2), (47.1, 80.6), (44.8, 80.6), (46.8, 80.8), (48.3, 80.8), (48.5, 80.5), (49.1, 80.8), (50.0, 80.9), (51.5, 80.7), (51.1, 80.5)],
    [(99.9, 78.9), (97.8, 78.8), (95.0, 79.0), (93.3, 79.4), (92.5, 80.1), (91.2, 80.3), (93.8, 81.0), (95.9, 81.3), (97.9, 80.7), (100.2, 79.8), (99.9, 78.9)],
    [(-87.0, 79.7), (-89.0, 78.3), (-94.0, 78.8), (-95.0, 79.4), (-96.0, 80.6), (-94.7, 81.2), (-89.5, 80.5)],
    [(-68.5, 83.1), (-61.9, 82.6), (-66.8, 81.7), (-67.8, 80.9), (-73.2, 79.6), (-75.5, 79.2), (-76.3, 78.2), (-79.8, 77.2), (-77.9, 76.8), (-86.1, 76.3), (-89.6, 77.0), (-87.7, 78.0), (-88.0, 78.4), (-85.1, 79.3), (-84.2, 80.2), (-84.1, 80.6), (-90.2, 81.3), (-90.1, 82.1), (-85.5, 82.7), (-82.4, 82.9), (-76.2, 83.2), (-70.7, 83.2)],
    [(-27.1, 83.5), (-26.5, 82.3), (-27.9, 82.1), (-22.1, 81.7), (-15.8, 81.9), (-16.3, 80.6), (-17.7, 80.1), (-19.7, 77.6), (-21.7, 76.6), (-20.7, 75.2), (-20.4, 73.8), (-23.6, 73.3), (-24.3, 72.6), (-22.1, 71.5), (-24.3, 70.9), (-26.4, 70.2), (-25.0, 69.3), (-31.8, 68.1), (-36.4, 66.0), (-39.8, 65.5), (-41.2, 63.5), (-42.9, 61.1), (-46.3, 60.9), (-49.9, 62.4), (-52.3, 65.2), (-54.0, 67.2), (-51.1, 69.1), (-52.6, 69.4), (-54.8, 70.3), (-51.4, 70.6), (-55, 71.4), (-55.3, 73.0), (-58.6, 75.1), (-63.4, 76.2), (-69.7, 76.4), (-66.8, 77.4), (-73.2, 78.4), (-65.3, 79.8), (-63.7, 81.2), (-60.3, 82.0), (-53.0, 81.9), (-46.6, 82.0), (-46.8, 82.6), (-38.6, 83.5)],
]

HANDLERS = {
    'agree': (sample_scatter, plot_scatter),
    'photo': (sample_assets, plot_assets),
    'worlddots': (sample_world, plot_world),
}


if __name__ == "__main__":
    main()
