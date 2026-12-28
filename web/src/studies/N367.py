"""N367 · 从交互事件到时变网络
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-020-16088-w/figures/1

python N367.py --write-example demo.json
python N367.py --data demo.json --out result --format svg pdf png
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
ID = 'N367'
SEED = 367
PALETTE = ['#e21e0e', '#3888ca', '#49ad10', '#b240b8', '#fc7b02', '#fcda00', '#b1440a', '#f075af']
SIZE = (11.484, 8.742)
PANELS = [
    ('a', 'eventStrip', (0.013, 0.285, 0.32, 0.695)),
    ('b', 'interactionWindows', (0.362, 0.282, 0.626, 0.695)),
    ('c', 'groupedRounds', (0.018, 0.036, 0.965, 0.204)),
]
MARKS = [[0.003, 0.996], [0.352, 0.996], [0.005, 0.245]]
DESIGN = {'letter': 14.506}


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


def axis_poly(ax,x,y,r,n=6,turn=0):
    t=np.linspace(0,2*np.pi,n,endpoint=False)+np.deg2rad(turn)
    return np.c_[x+r*np.cos(t),y+r*np.sin(t)]


def sample_temporal(rng):
    pairs = [[1, 4], [2, 4], [4, 7], [6, 7], [1, 5], [1, 4], [0, 4], [3, 5], [1, 2], [2, 4], [6, 7], [3, 5]]
    xy = [[0.24, 0.231], [0.28, 0.847], [0.02, 0.537], [0.911, 0.878], [0.518, 0.546], [0.63, 1], [0.581, 0.074], [1, 0.39]]
    a = dict(series=[dict(pairs=pairs, positions=xy)], labels=['Players', 'Social interactions'])
    b = dict(series_source='a', windows=[12, 6, 4, 3], title='Temporal networks')
    c = dict(series_source='a', interval=4, labels=['Rounds', 'Network changes', 'Evolutionary process'])
    return dict(a=a, b=b, c=c)


def contact_network(ax,pairs,xy,x,y,w,h,dot=4.164):
    q=np.array(xy)*[w,h]+[x,y]
    for a,b in sorted({tuple(sorted(pair)) for pair in pairs}):
        wire(ax,[q[a],q[b]],"#424242",.788,0)
    for k,(u,v) in enumerate(q):
        plate_rect(ax,[u-dot,v-dot,2*dot,2*dot],fc=color(k),ec=PAPER,lw=.41,r=-1,z=3.161)


def draw_eventStrip(ax,d,i):
    a=d["series"][0];p=a["pairs"];n=len(p);m=len(a["positions"])
    drawing_board(ax,196,312)
    sheet_note(ax,28,297,d["labels"][0],10.021)
    xs=np.linspace(68,185,m)
    for j,x in enumerate(xs):
        wire(ax,[(x,282),(x,28)],color(j),.975,0)
        plate_rect(ax,[x-4.836,291,9.672,9.672],fc=color(j),ec="none",r=-1)
    for j,(u,v) in enumerate(p):
        y=276-242*j/(n-1)
        sheet_note(ax,53,y,str(j+1),9.778,ha="right")
        wire(ax,[(xs[u],y),(xs[v],y)],INK,.975,0)
        for k in [u,v]:plate_rect(ax,[xs[k]-4.279,y-4.279,8.558,8.558],fc=color(k),ec="none",r=-1,z=3.229)
    wire(ax,[(22,230),(22,103)],INK,1.317,10.533)
    sheet_note(ax,12,166,"t",13.571,ital=True)
    sheet_note(ax,23,52,f"T = {n}",10.543,rot=90)
    sheet_note(ax,112,11,d["labels"][1],12.016)


def draw_interactionWindows(ax,d,i):
    drawing_board(ax,388,312);a=d["series"][0];p=a["pairs"]
    h=286/len(d["windows"])
    for j,step in enumerate(d["windows"]):
        v=298-(j+1)*h+9
        plate_rect(ax,[11,v,375,h],fc=PAPER,ec="#dddddd",lw=.678,z=.321)
        wire(ax,[(43,v),(43,v+h)],"#e5e5e5",.792,0)
        sheet_note(ax,26,v+h/2,"Δt = "+str(step),10.755,rot=90)
        spans=[p[n:n+int(step)] for n in range(0,len(p),int(step))]
        for k,rows in enumerate(spans):
            w=343/len(spans);r=min(58,w*.716)
            contact_network(ax,rows,a["positions"],43+w*(k+.5)-r/2,v+.211*h,r,h*.54,4.867)
    sheet_note(ax,204,9,d["title"],12.376)


def draw_groupedRounds(ax,d,i):
    drawing_board(ax,618,92);a=d["series"][0];p=a["pairs"];t=d["labels"]
    m=int(d["interval"])
    for j,x in enumerate([83,299,515]):
        contact_network(ax,p[j*m:(j+1)*m],a["positions"],x-30,48,60,37,5.103)
        sheet_note(ax,x,31,t[0]+f" {j*m+1} – {min(len(p),m*(j+1))}",12.588)
        if j<2:
            wire(ax,[(x+79,70),(x+139,70)],INK,1.257,9.3)
            sheet_note(ax,x+109,52,t[1],10.275)
    sheet_note(ax,307,9,t[2],12.333)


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
    if source:=d.get("series_source"):
        d["series"]=spec[source]["series"]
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


DRAW = {
    'eventStrip': draw_eventStrip,
    'groupedRounds': draw_groupedRounds,
    'interactionWindows': draw_interactionWindows,
}
EXAMPLE = sample_temporal
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
