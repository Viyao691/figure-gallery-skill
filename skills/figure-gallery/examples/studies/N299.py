"""N299 · 城市适应气候变化的生活场景
独立示例 · C 构图参考。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s44284-025-00354-3/figures/2

python N299.py --write-example demo.json
python N299.py --data demo.json --out result --format svg pdf png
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


ID = 'N299'
SEED = 299
PALETTE = ['#292A60', '#FBD395', '#F59A15', '#AAABC3']
SIZE = (7.76, 9.219)
# 每个版块可独立替换形状、色值、箭头和文字。坐标从左上角起算，横纵均为 0 到 100。
PLATE = {'0': {'background': '#fffbf7',
       'objects': [{'shape': 'graph', 'box': [8.6, 4, 33.81, 38], 'fill': '#da9660', 'accent': '#314468'},
                   {'shape': 'cluster', 'box': [57.6, 4, 33.81, 38], 'fill': '#edc05e', 'accent': '#da9660'},
                   {'shape': 'town', 'box': [8, 40, 77, 48], 'fill': '#edc05e', 'accent': '#314468'},
                   {'shape': 'solid', 'box': [82.5, 81.5, 15, 15], 'fill': '#314468', 'accent': '#da9660'}],
       'arrows': [],
       'labels': [[90, 89, '1', 7, '#ffffff']]},
 '1': {'background': '#fffbf7',
       'objects': [{'shape': 'graph', 'box': [8.6, 4, 33.81, 38], 'fill': '#da9660', 'accent': '#314468'},
                   {'shape': 'cluster', 'box': [57.6, 4, 33.81, 38], 'fill': '#edc05e', 'accent': '#da9660'},
                   {'shape': 'chip', 'box': [8, 40, 77, 48], 'fill': '#edc05e', 'accent': '#314468'},
                   {'shape': 'solid', 'box': [82.5, 81.5, 15, 15], 'fill': '#314468', 'accent': '#da9660'}],
       'arrows': [],
       'labels': [[90, 89, '2', 7, '#ffffff']]},
 '2': {'background': '#fffbf7',
       'objects': [{'shape': 'graph', 'box': [8.6, 4, 33.81, 38], 'fill': '#da9660', 'accent': '#314468'},
                   {'shape': 'cluster', 'box': [57.6, 4, 33.81, 38], 'fill': '#edc05e', 'accent': '#da9660'},
                   {'shape': 'cell', 'box': [8, 40, 77, 48], 'fill': '#edc05e', 'accent': '#314468'},
                   {'shape': 'solid', 'box': [82.5, 81.5, 15, 15], 'fill': '#314468', 'accent': '#da9660'}],
       'arrows': [],
       'labels': [[90, 89, '3', 7, '#ffffff']]},
 '3': {'background': '#fffbf7',
       'objects': [{'shape': 'graph', 'box': [8.6, 4, 33.81, 38], 'fill': '#da9660', 'accent': '#314468'},
                   {'shape': 'cluster', 'box': [57.6, 4, 33.81, 38], 'fill': '#edc05e', 'accent': '#da9660'},
                   {'shape': 'stack', 'box': [8, 40, 77, 48], 'fill': '#edc05e', 'accent': '#314468'},
                   {'shape': 'solid', 'box': [82.5, 81.5, 15, 15], 'fill': '#314468', 'accent': '#da9660'}],
       'arrows': [],
       'labels': [[90, 89, '4', 7, '#ffffff']]},
 '4': {'background': '#fffbf7',
       'objects': [{'shape': 'graph', 'box': [8.6, 4, 33.81, 38], 'fill': '#da9660', 'accent': '#314468'},
                   {'shape': 'cluster', 'box': [57.6, 4, 33.81, 38], 'fill': '#edc05e', 'accent': '#da9660'},
                   {'shape': 'town', 'box': [8, 40, 77, 48], 'fill': '#edc05e', 'accent': '#314468'},
                   {'shape': 'solid', 'box': [82.5, 81.5, 15, 15], 'fill': '#314468', 'accent': '#da9660'}],
       'arrows': [],
       'labels': [[90, 89, '5', 7, '#ffffff']]},
 '5': {'background': '#fffbf7',
       'objects': [{'shape': 'graph', 'box': [8.6, 4, 33.81, 38], 'fill': '#da9660', 'accent': '#314468'},
                   {'shape': 'cluster', 'box': [57.6, 4, 33.81, 38], 'fill': '#edc05e', 'accent': '#da9660'},
                   {'shape': 'chip', 'box': [8, 40, 77, 48], 'fill': '#edc05e', 'accent': '#314468'},
                   {'shape': 'solid', 'box': [82.5, 81.5, 15, 15], 'fill': '#314468', 'accent': '#da9660'}],
       'arrows': [],
       'labels': [[90, 89, '6', 7, '#ffffff']]},
 '6': {'background': '#fffbf7',
       'objects': [{'shape': 'graph', 'box': [8.6, 4, 33.81, 38], 'fill': '#da9660', 'accent': '#314468'},
                   {'shape': 'cluster', 'box': [57.6, 4, 33.81, 38], 'fill': '#edc05e', 'accent': '#da9660'},
                   {'shape': 'cell', 'box': [8, 40, 77, 48], 'fill': '#edc05e', 'accent': '#314468'},
                   {'shape': 'solid', 'box': [82.5, 81.5, 15, 15], 'fill': '#314468', 'accent': '#da9660'}],
       'arrows': [],
       'labels': [[90, 89, '7', 7, '#ffffff']]},
 '7': {'background': '#fffbf7',
       'objects': [{'shape': 'graph', 'box': [8.6, 4, 33.81, 38], 'fill': '#da9660', 'accent': '#314468'},
                   {'shape': 'cluster', 'box': [57.6, 4, 33.81, 38], 'fill': '#edc05e', 'accent': '#da9660'},
                   {'shape': 'stack', 'box': [8, 40, 77, 48], 'fill': '#edc05e', 'accent': '#314468'},
                   {'shape': 'solid', 'box': [82.5, 81.5, 15, 15], 'fill': '#314468', 'accent': '#da9660'}],
       'arrows': [],
       'labels': [[90, 89, '8', 7, '#ffffff']]},
 '8': {'background': '#fffbf7',
       'objects': [{'shape': 'graph', 'box': [8.6, 4, 33.81, 38], 'fill': '#da9660', 'accent': '#314468'},
                   {'shape': 'cluster', 'box': [57.6, 4, 33.81, 38], 'fill': '#edc05e', 'accent': '#da9660'},
                   {'shape': 'town', 'box': [8, 40, 77, 48], 'fill': '#edc05e', 'accent': '#314468'},
                   {'shape': 'solid', 'box': [82.5, 81.5, 15, 15], 'fill': '#314468', 'accent': '#da9660'}],
       'arrows': [],
       'labels': [[90, 89, '9', 7, '#ffffff']]},
 '9': {'background': '#fffbf7',
       'objects': [{'shape': 'graph', 'box': [8.6, 4, 33.81, 38], 'fill': '#da9660', 'accent': '#314468'},
                   {'shape': 'cluster', 'box': [57.6, 4, 33.81, 38], 'fill': '#edc05e', 'accent': '#da9660'},
                   {'shape': 'chip', 'box': [8, 40, 77, 48], 'fill': '#edc05e', 'accent': '#314468'},
                   {'shape': 'solid', 'box': [82.5, 81.5, 15, 15], 'fill': '#314468', 'accent': '#da9660'}],
       'arrows': [],
       'labels': [[90, 89, '10', 7, '#ffffff']]},
 '10': {'background': '#fffbf7',
        'objects': [{'shape': 'graph', 'box': [8.6, 4, 33.81, 38], 'fill': '#da9660', 'accent': '#314468'},
                    {'shape': 'cluster', 'box': [57.6, 4, 33.81, 38], 'fill': '#edc05e', 'accent': '#da9660'},
                    {'shape': 'cell', 'box': [8, 40, 77, 48], 'fill': '#edc05e', 'accent': '#314468'},
                    {'shape': 'solid', 'box': [82.5, 81.5, 15, 15], 'fill': '#314468', 'accent': '#da9660'}],
        'arrows': [],
        'labels': [[90, 89, '11', 7, '#ffffff']]},
 '11': {'background': '#fffbf7',
        'objects': [{'shape': 'graph', 'box': [8.6, 4, 33.81, 38], 'fill': '#da9660', 'accent': '#314468'},
                    {'shape': 'cluster', 'box': [57.6, 4, 33.81, 38], 'fill': '#edc05e', 'accent': '#da9660'},
                    {'shape': 'stack', 'box': [8, 40, 77, 48], 'fill': '#edc05e', 'accent': '#314468'},
                    {'shape': 'solid', 'box': [82.5, 81.5, 15, 15], 'fill': '#314468', 'accent': '#da9660'}],
        'arrows': [],
        'labels': [[90, 89, '12', 7, '#ffffff']]}}
# 面板名、画法、相对画布的 (左边距, 下边距, 宽度, 高度)
PANELS = [
    ('a', 'plate', (0.063144, 0.71548, 0.167526, 0.255233)),
    ('b', 'plate', (0.313144, 0.71548, 0.167526, 0.255233)),
    ('c', 'plate', (0.563144, 0.71548, 0.167526, 0.255233)),
    ('d', 'plate', (0.813144, 0.71548, 0.167526, 0.255233)),
    ('e', 'plate', (0.063144, 0.382146, 0.167526, 0.255233)),
    ('f', 'plate', (0.313144, 0.382146, 0.167526, 0.255233)),
    ('g', 'plate', (0.563144, 0.382146, 0.167526, 0.255233)),
    ('h', 'plate', (0.813144, 0.382146, 0.167526, 0.255233)),
    ('i', 'plate', (0.063144, 0.070507, 0.167526, 0.233538)),
    ('j', 'plate', (0.313144, 0.070507, 0.167526, 0.233538)),
    ('k', 'plate', (0.563144, 0.070507, 0.167526, 0.233538)),
    ('l', 'plate', (0.813144, 0.070507, 0.167526, 0.233538)),
]
MARKS = None
PROJECTION = {}
IMAGE_PANELS = []


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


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
    'plate': (sample_canvas, plot_canvas),
}


if __name__ == "__main__":
    main()
