"""N368 · 博弈选择与网络关系更新
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-020-20436-1/figures/1

python N368.py --write-example demo.json
python N368.py --data demo.json --out result --format svg pdf png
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


ID = 'N368'
SEED = 368
PALETTE = ['#40B6C1', '#F55F58', '#94BC48', '#FCD7D5']
SIZE = (10.356, 7.094)
# 每个版块可独立替换形状、色值、箭头和文字。坐标从左上角起算，横纵均为 0 到 100。
PLATE = {'2': {'background': '#ffffff',
       'objects': [{'shape': 'table', 'box': [1, 7, 97, 84], 'fill': '#46a89c', 'accent': '#da9660'}],
       'arrows': [],
       'labels': []},
 '4': {'background': '#ffffff',
       'objects': [{'shape': 'table', 'box': [1, 6, 97, 88], 'fill': '#939ca6', 'accent': '#da9660'}],
       'arrows': [],
       'labels': []},
 '7': {'background': '#ffffff',
       'objects': [{'shape': 'table', 'box': [1, 6, 97, 88], 'fill': '#c85a56', 'accent': '#da9660'}],
       'arrows': [],
       'labels': []}}
STEPS = ['Choices', 'Payoff', 'Update', 'Network']
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'network', (0.029934, 0.639558, 0.292778, 0.330839)),
    ('b', 'network', (0.363267, 0.639558, 0.292778, 0.330839)),
    ('c', 'plate', (0.713981, 0.686077, 0.271534, 0.275862)),
    ('d', 'sequence', (0.029934, 0.394275, 0.459445, 0.198764)),
    ('e', 'plate', (0.547315, 0.440794, 0.438201, 0.143787)),
    ('f', 'network', (0.029934, 0.04511, 0.292778, 0.302646)),
    ('g', 'network', (0.363267, 0.04511, 0.292778, 0.302646)),
    ('h', 'plate', (0.713981, 0.091629, 0.271534, 0.247669)),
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


def sample_graph(kind, rng, i):
    if kind == 'tree':
        pts = [[0.5, 0.93], [0.28, 0.55], [0.72, 0.55], [0.17, 0.16], [0.39, 0.16], [0.61, 0.16], [0.83, 0.16]]
        edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
    elif kind in ('chain', 'bridge', 'shortcuts'):
        pts = []
        edges = []
        for j in range(3):
            u = 0.18 + 0.32 * j
            a = np.arange(6) * np.pi / 3
            pts.extend(zip(u + 0.126 * np.cos(a), 0.5 + 0.32 * np.sin(a)))
            edges += [(j * 6 + k, j * 6 + (k + 1) % 6) for k in range(6)]
        edges.extend([(0, 9), (6, 15)])
        if kind == 'chain':
            edges.extend([(1, 8), (11, 16)])
        if kind == 'shortcuts':
            edges.extend([(3, 12), (2, 13), (4, 6)])
    elif kind == 'markov':
        pts = [[0.5, 0.81], [0.16, 0.2], [0.84, 0.2]]
        edges = [(j, k) for j in range(3) for k in range(3)]
        return dict(xy=pts, labels=['G', 'S', 'D'], edges=edges, weights=[0.65, 0.25, 0.1, 0.15, 0.65, 0.2, 0.12, 0.26, 0.62])
    elif kind == 'transit':
        pts = [(x, y) for x in np.linspace(0.08, 0.92, 6) for y in np.linspace(0.08, 0.92, 6)]
        edges = [(k, k + 1) for k in range(36) if k % 6 != 5] + [(0, 6), (10, 16), (14, 20), (21, 27), (26, 32)]
    else:
        count = 42 if kind == 'radial' else 15 if kind == 'arcs' else 9
        angle = np.arange(count) * 2 * np.pi / count
        if kind == 'arcs':
            pts = np.column_stack((np.linspace(0.06, 0.94, count), np.full(count, 0.18)))
        else:
            pts = np.column_stack((0.5 + 0.39 * np.cos(angle), 0.5 + 0.39 * np.sin(angle)))
        if kind == 'radial':
            pts = np.vstack((pts, np.column_stack((0.5 + 0.22 * np.cos(angle[::3]), 0.5 + 0.22 * np.sin(angle[::3]))), [0.5, 0.5]))
            edges = [(count + j // 3, j) for j in range(count)] + [(len(pts) - 1, count + j) for j in range(count // 3)]
        else:
            edges = [(j, k) for j in range(count) for k in range(j + 1, count) if rng.random() < 0.34]
    data = dict(xy=pts, edges=edges, weights=rng.uniform(0.25, 1, len(edges)), labels=names(len(pts)))
    return data


def plot_graph(ax, d, kind):
    schematic(ax)
    pts = np.asarray(d['xy'], float)
    labels = d['labels']
    if 'caption' in d:
        pts[:, 0] = 0.32 + 0.68 * pts[:, 0]
        ax.text(0.01, 0.5, d['caption'], fontsize=8, ha='left', va='center', weight='medium')
    if kind in ('network', 'chord', 'radial', 'markov'):
        ax.set_aspect('equal')
    if kind == 'radial':
        for radius in (0.41, 0.435, 0.46):
            for j in range(42):
                a = 360 * j / 42
                ax.add_patch(patches.Wedge((0.5, 0.5), radius, a, a + 360 / 42, width=0.022, fc=color(j // 7 + int(radius * 40)), ec=PAPER, lw=0.16))
    for j, ((a, b), weight) in enumerate(zip(d['edges'], d['weights'])):
        p, q = (pts[a], pts[b])
        c = color(a)
        if kind == 'markov':
            if a == b:
                centre = p + [0, 0.081 if a == 0 else -0.081]
                ax.add_patch(patches.Circle(centre, 0.045, ec=INK, lw=0.68, fc='none'))
                loc = centre + np.array([0.08, 0])
            else:
                arrow(ax, p, q, INK, 0.52 + 0.98 * weight, 0.19, shrinkA=11, shrinkB=11)
                v = q - p
                loc = (p + q) / 2 + 0.114 * np.array([v[1], -v[0]])
            ax.text(*loc, f'{weight:.2f}', fontsize=6, ha='center', va='center', backgroundcolor=PAPER)
        elif kind == 'chord':
            path = Shape([p, [0.5, 0.5], q], [Shape.MOVETO, Shape.CURVE3, Shape.CURVE3])
            ax.add_patch(patches.PathPatch(path, ec=c, fc='none', lw=0.65 + 5 * weight, alpha=0.45))
        elif kind == 'arcs':
            centre = (p + q) / 2
            ax.add_patch(patches.Arc(centre, abs(q[0] - p[0]), 1.65 * abs(q[0] - p[0]), theta1=0, theta2=180, color=c, alpha=0.58, lw=0.4 + weight))
        else:
            c = color(a // 6) if kind == 'transit' else blend(INK, PAPER, 0.43)
            ax.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=0.43 + weight, alpha=0.82, zorder=1)
    for j, (p, label) in enumerate(zip(pts, labels)):
        c = color(j)
        radius = 200 if kind == 'markov' else 12 if kind in ('radial', 'transit') else 34 if small(ax) else 59
        ax.scatter(*p, s=radius, fc=c, ec=PAPER, lw=0.58, zorder=3)
        if kind in ('network', 'markov', 'chord') and len(pts) <= 14:
            ax.text(*p, label, fontsize=5.3 if kind != 'markov' else 7, ha='center', va='center', color=INK if np.mean(colors.to_rgb(c)) > 0.64 else PAPER, zorder=4)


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
    'network': (sample_graph, plot_graph),
    'plate': (sample_canvas, plot_canvas),
    'sequence': (sample_scheme, plot_scheme),
}


if __name__ == "__main__":
    main()
