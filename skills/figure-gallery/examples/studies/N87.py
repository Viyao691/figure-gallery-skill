"""N87 · 三角矩阵与网络子结构验证
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-021-04086-x/figures/5

python N87.py --write-example demo.json
python N87.py --data demo.json --out result --format svg pdf png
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


ID = 'N87'
SEED = 87
PALETTE = ['#1B59BB', '#FED8E6', '#99BAEF', '#FB99AD']
SIZE = (6.9, 5.352)
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'triangle', (0.050725, 0.548581, 0.418841, 0.40097)),
    ('b', 'dotbar', (0.571014, 0.584082, 0.407246, 0.365469)),
    ('c', 'layersnet', (0.071014, 0.121452, 0.24058, 0.328099)),
    ('d', 'layersnet', (0.404348, 0.121452, 0.24058, 0.328099)),
    ('e', 'layersnet', (0.737681, 0.121452, 0.24058, 0.328099)),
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


def sample_glyphs(kind,rng,i):
    if kind=="species":
        return dict(categories=["Group "+str(j+1) for j in range(6)],strength=rng.random((5,6)))
    if kind=="transition":
        pts=[]
        for j in range(-14,15):
            for k in range(-13,14):
                if abs(k-9*np.sin(j/7))<max(1,8-.37*abs(j)):
                    pts.append([j,k,float(rng.uniform(.5,1)*(k-j*.47))])
        return dict(points=pts,xlabel="Transition rank",ylabel="Change")
    if kind=="equation":
        return dict(coefficients=[.8,.45,.29],filters=[1.,.6,.3],labels=["A","B","C"])
    points=np.array([(u,v) for v in range(4) for u in range(11)])
    return dict(xy=points,edges=rng.integers(0,len(points),(21,2)),group=i-2)


def plot_glyphs(ax,d,kind):
    if kind=="transition":
        x,y,v=np.asarray(d["points"]).T
        im=ax.scatter(x,y,c=v,cmap="turbo",s=13,lw=0,alpha=.8)
        ax.axhline(0,c=INK,lw=.62)
        cb=ax.figure.colorbar(im,cax=ax.inset_axes([1.025,0,.038,1]))
        cb.solids.set_rasterized(False)
        cb.ax.tick_params(labelsize=5)
        return
    schematic(ax)
    if kind=="equation":
        m=len(d["coefficients"])
        for col in range(3):
            for j,(label,w,f) in enumerate(zip(d["labels"],d["coefficients"],d["filters"])):
                x=.018+.346*col+.27*j/m
                y=.48 if col==0 else .38+j*.09
                ax.add_patch(patches.Rectangle((x,y),.068,.24*w*(f if col==2 else 1),fc=["#db8233","#78b645","#4782bb"][j%3],ec=INK,lw=.52))
                ax.text(x+.034,y-.052,label,ha="center",fontsize=7)
                if col:
                    ax.plot([x,x+.06,x+.06],[y+.26,y+.26,y+.19],c=INK,lw=.8)
            if col<2: ax.text(.31+.34*col,.5,"=",fontsize=15,weight="bold")
        return
    if kind=="layersnet":
        p=np.array(d["xy"])*[.089,.22]+[.05,.18]
        c=["#3978b5","#c5395b","#6c9762"][d["group"]%3]
        for j,(a,b) in enumerate(d["edges"]):
            arrow(ax,p[a],p[b],c,.63,.14,alpha=.56)
        ax.scatter(*p.T,s=11,c=c,lw=.26,ec=PAPER,zorder=4)
        return
    from matplotlib.transforms import Affine2D
    for j,label in enumerate(d["categories"]):
        ax.text((j+.5)/6,.978,label,fontsize=7.4,ha="center",va="top")
    for (r,j),intensity in np.ndenumerate(np.asarray(d["strength"])):
        x,y=(j+.5)/6,.826-r*.178
        tone="#c61d25" if intensity>.21 else "#2c86bf"
        tr=Affine2D().scale(.119,.123).translate(x,y)+ax.transData
        def blob(u,v,w,h,rot=0):
            ax.add_patch(patches.Ellipse((u,v),w,h,angle=rot,fc=tone,ec=INK,lw=.59,transform=tr))
        def path(points):
            ax.add_patch(patches.Polygon(points,fc=tone,ec=INK,lw=.59,transform=tr))
        if r==0:
            blob(-.06,0,.65,.49); blob(.21,.15,.41,.39)
            for k in (-1,1): blob(.08*k,-.21,.38,.13,21*k)
        elif r==1:
            path([(-.47,-.3),(-.08,.14),(.15,.18),(.39,.29),(.28,.08),(-.05,-.19)])
            blob(.22,.19,.25,.21)
        elif r==2:
            for k in (-.23,.18): path([(k,.04),(k+.047,-.39),(k+.121,.04)])
            blob(-.03,.03,.74,.34);blob(.3,.18,.26,.23)
        elif r==3:
            for k in (-1,1): blob(k*.18,.07,.31,.38,-32*k);blob(k*.14,-.16,.25,.25)
            blob(0,0,.08,.62)
        else:
            path([(-.05,-.47),(.05,-.47),(.05,-.25),(.39,-.25),(.2,.03),(.32,.03),
                  (0,.47),(-.32,.03),(-.2,.03),(-.39,-.25),(-.05,-.25)])
        ax.text(x,y-.074,f"{intensity:.2f}",ha="center",fontsize=6.2)


HANDLERS = {
    'dotbar': (sample_columns, plot_columns),
    'layersnet': (sample_glyphs, plot_glyphs),
    'triangle': (sample_matrix, plot_matrix),
}


if __name__ == "__main__":
    main()
