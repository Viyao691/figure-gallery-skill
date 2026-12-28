"""N312 · 邻域半径与社区资源共享
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-019-08935-2/figures/1

python N312.py --write-example demo.json
python N312.py --data demo.json --out result --format svg pdf png
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib import colors, patches, rc_context
from matplotlib.figure import Figure
from matplotlib.image import imread
from matplotlib.lines import Line2D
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


INK = "#181b1e"
GRID = "#dfe1e4"
STYLE.update({"font.family": ["Arial","DejaVu Sans","Microsoft YaHei"] if sys.platform=="win32" else ["DejaVu Sans"], "text.color":INK,"axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK,"axes.edgecolor":INK,"axes.linewidth":.73,"hatch.linewidth":.36,"savefig.facecolor":"white"})
ID = 'N312'
SEED = 312
PALETTE = ['#d7c6b8', '#f9cc19', '#fb271d', '#cff5f8']
SIZE = (8.912, 9.429)
PANELS = [
    ('a', 'radiusNet', (0.082, 0.562, 0.39, 0.399)),
    ('b', 'radioHomes', (0.532, 0.563, 0.462, 0.42)),
    ('c', 'radiusNet', (0.082, 0.089, 0.39, 0.399)),
    ('d', 'radiusNet', (0.592, 0.089, 0.39, 0.399)),
]
MARKS = [[], [], [], []]
DESIGN = {'font': 8.85}


def color(i):
    return PALETTE[i % len(PALETTE)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def normalise(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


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


def sample_coverageGrid(rng):
    points = np.array([[0.68, 0.43], [0.49, 0.36], [0.714, 0.295], [0.88, 0.38], [0.96, 0.415], [0.714, 0.1], [0.32, 0.28], [0.165, 0.21], [0.17, 0.12], [0.33, 0.036], [0.18, 0.34], [0.125, 0.95], [0.034, 0.99], [0.209, 0.75], [0.107, 0.599], [0.407, 0.968], [0.565, 0.782], [0.686, 0.95], [0.813, 0.858], [0.968, 0.887]])
    rs = [0.25, 0.3, 0.35]
    a = dict(x=points[:, 0], y=points[:, 1], focus=0, radius=rs[0], name='A')
    return dict(a=a, b=dict(surface_from='a'), c=dict(position_source='a', focus=0, radius=rs[1], name=a['name']), d=dict(position_source='a', focus=0, radius=rs[2], name=a['name']))


def radius_graph(d):
    p=np.stack(paired(d),axis=1)
    k=int(d["focus"]);r=d["radius"]
    if not 0<=k<len(p) or r<=0:raise ValueError("中心点序号或邻接半径不合法")
    delta=np.linalg.norm(p[:,None]-p,axis=-1)
    adj=delta<=r
    return p,k,r,adj


def draw_radiusNet(ax,d,i):
    p,k,r,adj=radius_graph(d)
    ax.set(xlim=(-.093,1.094),ylim=(-.093,1.094),aspect="equal")
    ax.spines[:].set_visible(True)
    ax.add_patch(patches.Circle(p[k],r,fc=color(3),ec="#777777",ls=":",lw=.82))
    for a,b in zip(*np.where(np.triu(adj,1))):
        strong=k in [a,b]
        ax.plot(*p[[a,b]].T,c=INK if strong else "#848484",lw=1.59 if strong else .631)
    ax.scatter(*p.T,s=64,c=[color(2 if j==k else int(v)) for j,v in enumerate(adj[k])],ec=INK,lw=.58,zorder=4)
    ax.text(*(p[k]+[.041,.061]),d["name"],fontsize=10.2,ha="center",bbox=dict(fc=color(3),pad=.42,ec="none"),zorder=5)
    ax.set_xticks(np.arange(6)/5);ax.set_yticks(np.arange(6)/5)
    axis_names(ax,dict(title=f"Radius {r:.2f}",xlabel="x",ylabel="y"),10.114)


def signal_house(ax,x,y,r,tone):
    shape_fill(ax,np.array([[-1,0],[-1,1],[-1.34,1],[0,2.31],[1.34,1],[1,1],[1,0]])*r+[x,y],tone)
    for a in (-.39,.066):
        for b in (.29,.727):plate_rect(ax,[x+a*r,y+b*r,.331*r,.331*r],fc=PAPER,ec="none")
    for s in [.44,.716,.978]:
        ax.add_patch(patches.Arc((x,y+2.341*r),s*r*1.28,s*r*1.13,theta1=37,theta2=143,lw=1.44,ec=INK))
    plate_rect(ax,[x-.071*r,y+2.37*r,.142*r,.142*r],fc=INK,r=-1)


def draw_radioHomes(ax,d,i):
    p,k,r,adj=radius_graph(d)
    drawing_board(ax,289,261)
    center=np.array([145,119]);pts=(p-p[k])*92.5/r+center
    for x in (65,184,236):
        for dx in (-3.6,3.6):wire(ax,[(x+dx,1),(x+dx,257)],"#a7a7a7",.698,0,z=.81)
    for y in (49,115,205):
        for dy in (-3.6,3.6):wire(ax,[(1,y+dy),(287,y+dy)],"#a7a7a7",.698,0,z=.81)
    ax.add_patch(patches.Circle(center,92.5,fc=color(3),ec="#667875",lw=.65,ls=":",alpha=.854,zorder=1))
    used=[]
    for j in sorted(range(len(p)),key=lambda j:-int(adj[k,j])):
        x,y=pts[j]
        if not (16<x<273 and 19<y<236):continue
        if not adj[k,j] and any(np.linalg.norm(pts[j]-t)<38 for t in used):continue
        used.append(pts[j])
        if adj[k,j] and j!=k and np.linalg.norm(pts[j]-center)>47:
            q=(pts[j]-center)/np.linalg.norm(pts[j]-center)
            wire(ax,[center+q*24,pts[j]-q*23],INK,1.37,8.44)
        signal_house(ax,x,y-14,14.39,color(2 if j==k else int(adj[k,j])))
    sheet_note(ax,169,131,d["name"],10.774)
    if len(ax.figure.axes)>1:
        src=ax.figure.axes[0]
        for sign in [-1,1]:
            con=patches.ConnectionPatch(p[k]+[0,r*sign],center+[0,92.5*sign],"data","data",
                         axesA=src,axesB=ax,lw=.533,ec="#888888",zorder=1)
            ax.figure.add_artist(con)


def plate_rect(ax,box,label="",fc=PAPER,ec=INK,fs=8.23,lw=.71,r=.0,tc=INK,bold=False,z=2,rotation=0,pattern="-"):
    x,y,w,h=box
    style=dict(fc=fc,ec=ec,lw=lw,zorder=z,ls=pattern)
    if r<0:a=patches.Ellipse((x+w/2,y+h/2),w,h,**style)
    elif r==0:a=patches.Rectangle((x,y),w,h,**style)
    else:a=patches.FancyBboxPatch((x,y),w,h,boxstyle=f"round,pad=0,rounding_size={r}",**style)
    ax.add_patch(a)
    if label:
        ax.text(x+.5*w,y+.5*h,label,fontsize=fs,color=tc,ha="center",va="center",rotation=rotation,
                weight="bold" if bold else "normal",zorder=z+.4,linespacing=1.16)
    return a


def wire(ax,pts,c=INK,lw=.851,head=6.53,ls="-",z=3,bend=0,alpha=1):
    v=np.asarray(pts,float)
    if len(v)>2 or not head:
        ax.plot(*(v[:-1] if head else v).T,color=c,lw=lw,ls=ls,zorder=z,alpha=alpha)
    if head:
        ax.add_patch(patches.FancyArrowPatch(v[-2],v[-1],connectionstyle=f"arc3,rad={bend}",arrowstyle="-|>",
                    mutation_scale=head,shrinkA=.0,shrinkB=.413,color=c,lw=lw,zorder=z,ls=ls,alpha=alpha))


def sheet_note(ax,x,y,s,fs=8.41,c=INK,b=False,ha="center",va="center",rot=0,ital=False,z=4,**kw):
    return ax.text(x,y,s,fontsize=fs,color=c,ha=ha,va=va,rotation=rot,style="italic" if ital else "normal",
                  weight="bold" if b else "normal",zorder=z,**kw)


def drawing_board(ax,w,h):
    """制图坐标以左下为原点。矢量图元共享等比例坐标，字号另用点指定。"""
    schematic(ax)
    ax.set(xlim=(0,w),ylim=(0,h))
    ax.set_aspect("equal",adjustable="box")


def shape_fill(ax,v,fc,ec="none",lw=.58,z=2,alpha=1,ls="-"):
    a=patches.Polygon(v,closed=True,fc=fc,ec=ec,lw=lw,zorder=z,alpha=alpha,linestyle=ls,joinstyle="round")
    ax.add_patch(a)
    return a


def page_sample():
    """生成固定随机种子的可编辑演示值。"""
    doc = EXAMPLE(np.random.default_rng(SEED))
    doc["_demo"] = True
    return doc


def page_check(spec):
    if not isinstance(spec,dict):
        raise ValueError("需要按面板组织的 JSON 输入")
    if type(spec.get("_demo")) is not bool:
        raise ValueError("_demo 需为布尔值")
    for key,kind,rect in PANELS:
        if not isinstance(spec.get(key),dict):
            raise ValueError("缺少面板 "+key)
    json.dumps(spec,default=normalise,allow_nan=False)


def page_paint(ax,data,index=0):
    """在指定轴内画一个组件。面板定位和字母标注由调用方设置。"""
    key,kind,rect=PANELS[index]
    with rc_context(STYLE):
        fs=data.get('font',DESIGN.get('font',7.7))
        if getattr(ax,"name","rectilinear")=="rectilinear":
            ax.spines[["top","right"]].set_visible(False)
            ax.xaxis.set_major_locator(MaxNLocator(5))
            ax.yaxis.set_major_locator(MaxNLocator(5))
        ax.tick_params(labelsize=fs,pad=2)
        ax.set_axisbelow(True)
        DRAW[kind](ax,data,index)
        return ax


def page_data(spec,index,root=Path(".")):
    """读取本面板和它引用的同页字段。演示标记与素材目录统一取自整页。"""
    key,kind,rect=PANELS[index]
    d=dict(spec[key])
    if source:=d.get("surface_from"):
        d.update(spec[source])
    if loc:=d.get("position_source"):
        d.update(x=spec[loc]["x"],y=spec[loc]["y"])
    d.update(_demo=spec.get("_demo",False),_root=root)
    return d


def page_render(spec,root=Path(".")):
    """只按给出的数据绘制。相对素材路径以输入文件所在目录为准。"""
    page_check(spec)
    demo=spec["_demo"]
    with rc_context(STYLE):
        fig=Figure(figsize=SIZE,facecolor=PAPER)
        for i,(key,kind,rect) in enumerate(PANELS):
            d=page_data(spec,i,root)
            ax=fig.add_axes(rect,projection=DESIGN.get("proj",{}).get(kind))
            page_paint(ax,d,i)
            if MARKS[i]:
                x,y,*label=MARKS[i]
                default=label[0] if label else key.upper() if ID.startswith("S") else key
                fig.text(x,y,d.get("panel_label",default),fontsize=d.get("letter_size",DESIGN.get('letter',10)),
                         va="top",weight="bold",color=DESIGN.get('letter_color',INK))
        if DESIGN.get("same_y"):
            limits=np.array([ax.get_ylim() for ax in fig.axes]);lo,hi=limits.min(),limits.max()
            for a in fig.axes:a.set_ylim(lo,hi)
        if demo:
            fig.text(.99,.036/SIZE[1],ID+"   /   "+"DEMO DATA",
                     ha="right",va="bottom",color="#596b77",fontsize=DESIGN.get("foot",6.2))
        return fig


def vector(values,label='数据',minimum=1):
    arr=np.asarray(values,float)
    if arr.ndim!=1 or len(arr)<minimum or not np.isfinite(arr).all():
        raise ValueError(label+" 应是一维有限数值，长度至少为 "+str(minimum))
    return arr


def paired(s):
    x=vector(s['x'],'横坐标')
    y=vector(s['y'],'纵坐标')
    if len(x)!=len(y):
        raise ValueError('横坐标和纵坐标长度不同')
    return x,y


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


DRAW = {
    'radioHomes': draw_radioHomes,
    'radiusNet': draw_radiusNet,
}
EXAMPLE = sample_coverageGrid
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
