"""N173 · 降水站观测覆盖与局部放大
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10300-5/figures/1

python N173.py --write-example demo.json
python N173.py --data demo.json --out result --format svg pdf png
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


ID = 'N173'
SEED = 173
PALETTE = ['#9ECAE1', '#103C64', '#C6524B', '#4268AE']
SIZE = (7.163, 3.5)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'area', (0.068411, 0.545238, 0.327313, 0.377619)),
    ('b', 'world', (0.459947, 0.522381, 0.524695, 0.417619)),
    ('c', 'region', (0.043281, 0.091429, 0.191362, 0.265238)),
    ('d', 'region', (0.293281, 0.091429, 0.191362, 0.265238)),
    ('e', 'region', (0.543281, 0.091429, 0.191362, 0.265238)),
    ('f', 'region', (0.793281, 0.091429, 0.191362, 0.265238)),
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


def sample_area(kind, rng, i):
    x = np.linspace(0, 1, 131)
    vals = [(0.18 + 0.21 * j) * x ** (1.5 + j) + 0.13 * np.sin(4 * x) ** 2 for j in range(4)]
    styles = ['#405982', '#c15b5b', '#c1a95d', '#e9af52']
    return dict(x=x, series=[dict(name=k, values=y) for k, y in zip(names(len(vals)), vals)], styles=styles)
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


def sample_region(kind, rng, i):
    if kind == 'region':
        rings = list(REGIONS.values())[(i - 2) % len(REGIONS)]
        pts = np.array(max(rings, key=len))
        if i == 2:
            pts = pts[pts[:, 0] > -135]
        outline = (pts - pts.min(axis=0)) / np.ptp(pts, axis=0)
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

# Natural Earth 1:110m · 仅为示例外环，请用项目边界数据替换。
REGIONS = {'USA': [[[-122.84, 49], [-120, 49], [-117.03, 49], [-116.05, 49], [-113, 49], [-110.05, 49], [-107.05, 49], [-104.05, 49], [-100.65, 49], [-97.23, 49], [-95.16, 49], [-95.16, 49.38], [-94.82, 49.39], [-94.64, 48.84], [-94.33, 48.67], [-93.63, 48.61], [-92.61, 48.45], [-91.64, 48.14], [-90.83, 48.27], [-89.6, 48.01], [-89.27, 48.02], [-88.38, 48.3], [-87.44, 47.94], [-86.46, 47.55], [-85.65, 47.22], [-84.88, 46.9], [-84.78, 46.64], [-84.54, 46.54], [-84.6, 46.44], [-84.34, 46.41], [-84.14, 46.51], [-84.09, 46.28], [-83.89, 46.12], [-83.62, 46.12], [-83.47, 45.99], [-83.59, 45.82], [-82.55, 45.35], [-82.34, 44.44], [-82.14, 43.57], [-82.43, 42.98], [-82.9, 42.43], [-83.12, 42.08], [-83.14, 41.98], [-83.03, 41.83], [-82.69, 41.68], [-82.44, 41.68], [-81.28, 42.21], [-80.25, 42.37], [-78.94, 42.86], [-78.92, 42.97], [-79.01, 43.27], [-79.17, 43.47], [-78.72, 43.63], [-77.74, 43.63], [-76.82, 43.63], [-76.5, 44.02], [-76.38, 44.1], [-75.32, 44.82], [-74.87, 45], [-73.35, 45.01], [-71.51, 45.01], [-71.41, 45.26], [-71.08, 45.31], [-70.66, 45.46], [-70.31, 45.91], [-70, 46.69], [-69.24, 47.45], [-68.91, 47.19], [-68.23, 47.35], [-67.79, 47.07], [-67.79, 45.7], [-67.14, 45.14], [-66.96, 44.81], [-68.03, 44.33], [-69.06, 43.98], [-70.12, 43.68], [-70.65, 43.09], [-70.81, 42.87], [-70.83, 42.34], [-70.5, 41.8], [-70.08, 41.78], [-70.19, 42.15], [-69.88, 41.92], [-69.97, 41.64], [-70.64, 41.48], [-71.12, 41.49], [-71.86, 41.32], [-72.3, 41.27], [-72.88, 41.22], [-73.71, 40.93], [-72.24, 41.12], [-71.94, 40.93], [-73.34, 40.63], [-73.98, 40.63], [-73.95, 40.75], [-74.26, 40.47], [-73.96, 40.43], [-74.18, 39.71], [-74.91, 38.94], [-74.98, 39.2], [-75.2, 39.25], [-75.53, 39.5], [-75.32, 38.96], [-75.07, 38.78], [-75.06, 38.4], [-75.38, 38.02], [-75.94, 37.22], [-76.03, 37.26], [-75.72, 37.94], [-76.23, 38.32], [-76.35, 39.15], [-76.54, 38.72], [-76.33, 38.08], [-76.99, 38.24], [-76.3, 37.92], [-76.26, 36.97], [-75.97, 36.9], [-75.87, 36.55], [-75.73, 35.55], [-76.36, 34.81], [-77.4, 34.51], [-78.05, 33.93], [-78.55, 33.86], [-79.06, 33.49], [-79.2, 33.16], [-80.3, 32.51], [-80.86, 32.03], [-81.34, 31.44], [-81.49, 30.73], [-81.31, 30.04], [-80.98, 29.18], [-80.54, 28.47], [-80.53, 28.04], [-80.06, 26.88], [-80.09, 26.21], [-80.13, 25.82], [-80.38, 25.21], [-80.68, 25.08], [-81.17, 25.2], [-81.33, 25.64], [-81.71, 25.87], [-82.24, 26.73], [-82.71, 27.5], [-82.86, 27.89], [-82.65, 28.55], [-82.93, 29.1], [-83.71, 29.94], [-84.1, 30.09], [-85.11, 29.64], [-85.29, 29.69], [-85.77, 30.15], [-86.4, 30.4], [-87.53, 30.27], [-88.42, 30.38], [-89.18, 30.32], [-89.59, 30.16], [-89.41, 29.89], [-89.43, 29.49], [-89.22, 29.29], [-89.41, 29.16], [-89.78, 29.31], [-90.15, 29.12], [-90.88, 29.15], [-91.63, 29.68], [-92.5, 29.55], [-93.23, 29.78], [-93.85, 29.71], [-94.69, 29.48], [-95.6, 28.74], [-96.59, 28.31], [-97.14, 27.83], [-97.37, 27.38], [-97.38, 26.69], [-97.33, 26.21], [-97.14, 25.87], [-97.53, 25.84], [-98.24, 26.06], [-99.02, 26.37], [-99.3, 26.84], [-99.52, 27.54], [-100.11, 28.11], [-100.46, 28.7], [-100.96, 29.38], [-101.66, 29.78], [-102.48, 29.76], [-103.11, 28.97], [-103.94, 29.27], [-104.46, 29.57], [-104.71, 30.12], [-105.04, 30.64], [-105.63, 31.08], [-106.14, 31.4], [-106.51, 31.75], [-108.24, 31.75], [-108.24, 31.34], [-109.03, 31.34], [-111.02, 31.33], [-113.3, 32.04], [-114.81, 32.53], [-114.72, 32.72], [-115.99, 32.61], [-117.13, 32.54], [-117.3, 33.05], [-117.94, 33.62], [-118.41, 33.74], [-118.52, 34.03], [-119.08, 34.08], [-119.44, 34.35], [-120.37, 34.45], [-120.62, 34.61], [-120.74, 35.16], [-121.71, 36.16], [-122.55, 37.55], [-122.51, 37.78], [-122.95, 38.11], [-123.73, 38.95], [-123.87, 39.77], [-124.4, 40.31], [-124.18, 41.14], [-124.21, 42], [-124.53, 42.77], [-124.14, 43.71], [-124.02, 44.62], [-123.9, 45.52], [-124.08, 46.86], [-124.4, 47.72], [-124.69, 48.18], [-124.57, 48.38], [-123.12, 48.04], [-122.59, 47.1], [-122.34, 47.36], [-122.5, 48.18], [-122.84, 49]], [[-155.4, 20.08], [-155.22, 19.99], [-155.06, 19.86], [-154.81, 19.51], [-154.83, 19.45], [-155.22, 19.24], [-155.54, 19.08], [-155.69, 18.92], [-155.94, 19.06], [-155.91, 19.34], [-156.07, 19.7], [-156.02, 19.81], [-155.85, 19.98], [-155.92, 20.17], [-155.86, 20.27], [-155.79, 20.25], [-155.4, 20.08]], [[-156, 20.76], [-156.08, 20.64], [-156.41, 20.57], [-156.59, 20.78], [-156.7, 20.86], [-156.71, 20.93], [-156.61, 21.01], [-156.26, 20.92], [-156, 20.76]], [[-156.76, 21.18], [-156.79, 21.07], [-157.33, 21.1], [-157.25, 21.22], [-156.76, 21.18]], [[-158.03, 21.72], [-157.94, 21.65], [-157.65, 21.32], [-157.71, 21.26], [-157.78, 21.28], [-158.13, 21.31], [-158.25, 21.54], [-158.29, 21.58], [-158.03, 21.72]], [[-159.37, 22.21], [-159.35, 21.98], [-159.46, 21.88], [-159.8, 22.07], [-159.75, 22.14], [-159.6, 22.24], [-159.37, 22.21]], [[-166.47, 60.38], [-165.67, 60.29], [-165.58, 59.91], [-166.19, 59.75], [-166.85, 59.94], [-167.46, 60.21], [-166.47, 60.38]], [[-153.23, 57.97], [-152.56, 57.9], [-152.14, 57.59], [-153.01, 57.12], [-154.01, 56.73], [-154.52, 56.99], [-154.67, 57.46], [-153.76, 57.82], [-153.23, 57.97]], [[-140.99, 69.71], [-140.99, 69.71], [-140.99, 66], [-141, 60.31], [-140.01, 60.28], [-139.04, 60], [-138.34, 59.56], [-137.45, 58.91], [-136.48, 59.46], [-135.48, 59.79], [-134.94, 59.27], [-134.27, 58.86], [-133.36, 58.41], [-132.73, 57.69], [-131.71, 56.55], [-130.01, 55.92], [-129.98, 55.28], [-130.54, 54.8], [-130.54, 54.8], [-130.54, 54.8], [-131.09, 55.18], [-131.97, 55.5], [-132.25, 56.37], [-133.54, 57.18], [-134.08, 58.12], [-135.04, 58.19], [-136.63, 58.21], [-137.8, 58.5], [-139.87, 59.54], [-140.83, 59.73], [-142.57, 60.08], [-143.96, 60], [-145.93, 60.46], [-147.11, 60.88], [-148.22, 60.67], [-148.02, 59.98], [-148.57, 59.91], [-149.73, 59.71], [-150.61, 59.37], [-151.72, 59.16], [-151.86, 59.74], [-151.41, 60.73], [-150.35, 61.03], [-150.62, 61.28], [-151.9, 60.73], [-152.58, 60.06], [-154.02, 59.35], [-153.29, 58.86], [-154.23, 58.15], [-155.31, 57.73], [-156.31, 57.42], [-156.56, 56.98], [-158.12, 56.46], [-158.43, 55.99], [-159.6, 55.57], [-160.29, 55.64], [-161.22, 55.36], [-162.24, 55.02], [-163.07, 54.69], [-164.79, 54.4], [-164.94, 54.57], [-163.85, 55.04], [-162.87, 55.35], [-161.8, 55.89], [-160.56, 56.01], [-160.07, 56.42], [-158.68, 57.02], [-158.46, 57.22], [-157.72, 57.57], [-157.55, 58.33], [-157.04, 58.92], [-158.19, 58.62], [-158.52, 58.79], [-159.06, 58.42], [-159.71, 58.93], [-159.98, 58.57], [-160.36, 59.07], [-161.36, 58.67], [-161.97, 58.67], [-162.05, 59.27], [-161.87, 59.63], [-162.52, 59.99], [-163.82, 59.8], [-164.66, 60.27], [-165.35, 60.51], [-165.35, 61.07], [-166.12, 61.5], [-165.73, 62.07], [-164.92, 62.63], [-164.56, 63.15], [-163.75, 63.22], [-163.07, 63.06], [-162.26, 63.54], [-161.53, 63.46], [-160.77, 63.77], [-160.96, 64.22], [-161.52, 64.4], [-160.78, 64.79], [-161.39, 64.78], [-162.45, 64.56], [-162.76, 64.34], [-163.55, 64.56], [-164.96, 64.45], [-166.43, 64.69], [-166.85, 65.09], [-168.11, 65.67], [-166.71, 66.09], [-164.47, 66.58], [-163.65, 66.58], [-163.79, 66.08], [-161.68, 66.12], [-162.49, 66.74], [-163.72, 67.12], [-164.43, 67.62], [-165.39, 68.04], [-166.76, 68.36], [-166.2, 68.88], [-164.43, 68.92], [-163.17, 69.37], [-162.93, 69.86], [-161.91, 70.33], [-160.93, 70.45], [-159.04, 70.89], [-158.12, 70.82], [-156.58, 71.36], [-155.07, 71.15], [-154.34, 70.7], [-153.9, 70.89], [-152.21, 70.83], [-152.27, 70.6], [-150.74, 70.43], [-149.72, 70.53], [-147.61, 70.21], [-145.69, 70.12], [-144.92, 69.99], [-143.59, 70.15], [-142.07, 69.85], [-140.99, 69.71], [-140.99, 69.71]], [[-171.73, 63.78], [-171.11, 63.59], [-170.49, 63.69], [-169.68, 63.43], [-168.69, 63.3], [-168.77, 63.19], [-169.53, 62.98], [-170.29, 63.19], [-170.67, 63.38], [-171.55, 63.32], [-171.79, 63.41], [-171.73, 63.78]]], 'DEU': [[[14.12, 53.76], [14.35, 53.25], [14.07, 52.98], [14.44, 52.62], [14.69, 52.09], [14.61, 51.75], [15.02, 51.11], [14.57, 51], [14.31, 51.12], [14.06, 50.93], [13.34, 50.73], [12.97, 50.48], [12.24, 50.27], [12.42, 49.97], [12.52, 49.55], [13.03, 49.31], [13.6, 48.88], [13.24, 48.42], [12.88, 48.29], [13.03, 47.64], [12.93, 47.47], [12.62, 47.67], [12.14, 47.7], [11.43, 47.52], [10.54, 47.57], [10.4, 47.3], [9.9, 47.58], [9.59, 47.53], [8.52, 47.83], [8.32, 47.61], [7.47, 47.62], [7.59, 48.33], [8.1, 49.02], [6.66, 49.2], [6.19, 49.46], [6.24, 49.9], [6.04, 50.13], [6.16, 50.8], [5.99, 51.85], [6.59, 51.85], [6.84, 52.23], [7.09, 53.14], [6.91, 53.48], [7.1, 53.69], [7.94, 53.75], [8.12, 53.53], [8.8, 54.02], [8.57, 54.4], [8.53, 54.96], [9.28, 54.83], [9.92, 54.98], [9.94, 54.6], [10.95, 54.36], [10.94, 54.01], [11.96, 54.2], [12.52, 54.47], [13.65, 54.08], [14.12, 53.76]]], 'CHN': [[[109.48, 18.2], [108.66, 18.51], [108.63, 19.37], [109.12, 19.82], [110.21, 20.1], [110.79, 20.08], [111.01, 19.7], [110.57, 19.26], [110.34, 18.68], [109.48, 18.2]], [[80.26, 42.35], [80.18, 42.92], [80.87, 43.18], [79.97, 44.92], [81.95, 45.32], [82.46, 45.54], [83.18, 47.33], [85.16, 47], [85.72, 47.45], [85.77, 48.46], [86.6, 48.55], [87.36, 49.21], [87.75, 49.3], [88.01, 48.6], [88.85, 48.07], [90.28, 47.69], [90.97, 46.89], [90.59, 45.72], [90.95, 45.29], [92.13, 45.12], [93.48, 44.98], [94.69, 44.35], [95.31, 44.24], [95.76, 43.32], [96.35, 42.73], [97.45, 42.75], [99.52, 42.52], [100.85, 42.66], [101.83, 42.51], [103.31, 41.91], [104.52, 41.91], [104.96, 41.6], [106.13, 42.13], [107.74, 42.48], [109.24, 42.52], [110.41, 42.87], [111.13, 43.41], [111.83, 43.74], [111.67, 44.07], [111.35, 44.46], [111.87, 45.1], [112.44, 45.01], [113.46, 44.81], [114.46, 45.34], [115.99, 45.73], [116.72, 46.39], [117.42, 46.67], [118.87, 46.81], [119.66, 46.69], [119.77, 47.05], [118.87, 47.75], [118.06, 48.07], [117.3, 47.7], [116.31, 47.85], [115.74, 47.73], [115.49, 48.14], [116.19, 49.13], [116.68, 49.89], [117.88, 49.51], [119.29, 50.14], [119.28, 50.58], [120.18, 51.64], [120.74, 51.96], [120.73, 52.52], [120.18, 52.75], [121, 53.25], [122.25, 53.43], [123.57, 53.46], [125.07, 53.16], [125.95, 52.79], [126.56, 51.78], [126.94, 51.35], [127.29, 50.74], [127.66, 49.76], [129.4, 49.44], [130.58, 48.73], [130.99, 47.79], [132.51, 47.79], [133.37, 48.18], [135.03, 48.48], [134.5, 47.58], [134.11, 47.21], [133.77, 46.12], [133.1, 45.14], [131.88, 45.32], [131.03, 44.97], [131.29, 44.11], [131.14, 42.93], [130.63, 42.9], [130.64, 42.4], [129.99, 42.99], [129.6, 42.42], [128.05, 41.99], [128.21, 41.47], [127.34, 41.5], [126.87, 41.82], [126.18, 41.11], [125.08, 40.57], [124.27, 39.93], [122.87, 39.64], [122.13, 39.17], [121.05, 38.9], [121.59, 39.36], [121.38, 39.75], [122.17, 40.42], [121.64, 40.95], [120.77, 40.59], [119.64, 39.9], [119.02, 39.25], [118.04, 39.2], [117.53, 38.74], [118.06, 38.06], [118.88, 37.9], [118.91, 37.45], [119.7, 37.16], [120.82, 37.87], [121.71, 37.48], [122.36, 37.45], [122.52, 36.93], [121.1, 36.65], [120.64, 36.11], [119.66, 35.61], [119.15, 34.91], [120.23, 34.36], [120.62, 33.38], [121.23, 32.46], [121.91, 31.69], [121.89, 30.95], [121.26, 30.68], [121.5, 30.14], [122.09, 29.83], [121.94, 29.02], [121.68, 28.23], [121.13, 28.14], [120.4, 27.05], [119.59, 25.74], [118.66, 24.55], [117.28, 23.62], [115.89, 22.78], [114.76, 22.67], [114.15, 22.22], [113.81, 22.55], [113.24, 22.05], [111.84, 21.55], [110.79, 21.4], [110.44, 20.34], [109.89, 20.28], [109.63, 21.01], [109.86, 21.4], [108.52, 21.72], [108.05, 21.55], [107.04, 21.81], [106.57, 22.22], [106.73, 22.79], [105.81, 22.98], [105.33, 23.35], [104.48, 22.82], [103.5, 22.7], [102.71, 22.71], [102.17, 22.46], [101.65, 22.32], [101.8, 21.17], [101.27, 21.2], [101.18, 21.44], [101.15, 21.85], [100.42, 21.56], [99.98, 21.74], [99.24, 22.12], [99.53, 22.95], [98.9, 23.14], [98.66, 24.06], [97.6, 23.9], [97.72, 25.08], [98.67, 25.92], [98.71, 26.74], [98.68, 27.51], [98.25, 27.75], [97.91, 28.34], [97.33, 28.26], [96.25, 28.41], [96.59, 28.83], [96.12, 29.45], [95.4, 29.03], [94.57, 29.28], [93.41, 28.64], [92.5, 27.9], [91.7, 27.77], [91.26, 28.04], [90.73, 28.06], [90.02, 28.3], [89.48, 28.04], [88.81, 27.3], [88.73, 28.09], [88.12, 27.88], [86.95, 27.97], [85.82, 28.2], [85.01, 28.64], [84.23, 28.84], [83.9, 29.32], [83.34, 29.46], [82.33, 30.12], [81.53, 30.42], [81.11, 30.18], [79.72, 30.88], [78.74, 31.52], [78.46, 32.62], [79.18, 32.48], [79.21, 32.99], [78.81, 33.51], [78.91, 34.32], [77.84, 35.49], [76.19, 35.9], [75.9, 36.67], [75.16, 37.13], [74.98, 37.42], [74.83, 37.99], [74.86, 38.38], [74.26, 38.61], [73.93, 38.51], [73.68, 39.43], [73.96, 39.66], [73.82, 39.89], [74.78, 40.37], [75.47, 40.56], [76.53, 40.43], [76.9, 41.07], [78.19, 41.19], [78.54, 41.58], [80.12, 42.12], [80.26, 42.35]]], 'FRA': [[[-51.66, 4.16], [-52.25, 3.24], [-52.56, 2.5], [-52.94, 2.12], [-53.42, 2.05], [-53.55, 2.33], [-53.78, 2.38], [-54.09, 2.11], [-54.52, 2.31], [-54.27, 2.73], [-54.18, 3.19], [-54.01, 3.62], [-54.4, 4.21], [-54.48, 4.9], [-53.96, 5.76], [-53.62, 5.65], [-52.88, 5.41], [-51.82, 4.57], [-51.66, 4.16]], [[6.19, 49.46], [6.66, 49.2], [8.1, 49.02], [7.59, 48.33], [7.47, 47.62], [7.19, 47.45], [6.74, 47.54], [6.77, 47.29], [6.04, 46.73], [6.02, 46.27], [6.5, 46.43], [6.84, 45.99], [6.8, 45.71], [7.1, 45.33], [6.75, 45.03], [7.01, 44.25], [7.55, 44.13], [7.44, 43.69], [6.53, 43.13], [4.56, 43.4], [3.1, 43.08], [2.99, 42.47], [1.83, 42.34], [0.7, 42.8], [0.34, 42.58], [-1.5, 43.03], [-1.9, 43.42], [-1.38, 44.02], [-1.19, 46.01], [-2.23, 47.06], [-2.96, 47.57], [-4.49, 47.95], [-4.59, 48.68], [-3.3, 48.9], [-1.62, 48.64], [-1.93, 49.78], [-0.99, 49.35], [1.34, 50.13], [1.64, 50.95], [2.51, 51.15], [2.66, 50.8], [3.12, 50.78], [3.59, 50.38], [4.29, 49.91], [4.8, 49.99], [5.67, 49.53], [5.9, 49.44], [6.19, 49.46]], [[8.75, 42.63], [9.39, 43.01], [9.56, 42.15], [9.23, 41.38], [8.78, 41.58], [8.54, 42.26], [8.75, 42.63]]]}
HANDLERS = {
    'area': (sample_area, plot_area),
    'region': (sample_region, plot_region),
    'world': (sample_world, plot_world),
}


if __name__ == "__main__":
    main()
