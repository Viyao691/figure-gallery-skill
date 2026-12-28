"""N345 · 候选生成与评分反馈闭环
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-023-06924-6/figures/1

python N345.py --write-example demo.json
python N345.py --data demo.json --out result --format svg pdf png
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
ID = 'N345'
SEED = 345
PALETTE = ['#678EC9', '#AAB8C1', '#D777AC', '#D9E3F2']
SIZE = (11.811, 6.241)
PANELS = [
    ('a', 'searchLoop', (0.01, 0.045, 0.977, 0.949)),
]
MARKS = [[]]
DESIGN = {}


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def shape_fill(ax,v,fc,ec="none",lw=.58,z=2,alpha=1,ls="-"):
    a=patches.Polygon(v,closed=True,fc=fc,ec=ec,lw=lw,zorder=z,alpha=alpha,linestyle=ls,joinstyle="round")
    ax.add_patch(a)
    return a


def light_orb(ax,x,y,r,c,ry=None,edge=None,z=3,steps=5):
    if ry is None:ry=r
    for j in range(steps):
        q=j/steps
        ax.add_patch(patches.Ellipse((x-.229*r*q,y+.314*ry*q),2*r*(1-.813*q),2*ry*(1-.813*q),
                    ec=(edge if edge is not None else blend(c,INK,.31)) if j==0 else "none",lw=.354,fc=blend(c,PAPER,.835*q**1.74),
                    zorder=z+.012*j))


def soft_path(ax,p,c=INK,lw=1,ls="-",z=2,fc="none"):
    n=(len(p)-1)//3
    if not n or len(p)!=3*n+1:raise ValueError("三次曲线每段需两控制点和终点")
    b=patches.PathPatch(Shape(p,[Shape.MOVETO]+[Shape.CURVE4]*3*n),fc=fc,ec=c,lw=lw,ls=ls,zorder=z,capstyle="round")
    ax.add_patch(b)
    return b


def dark_tip(ax,p,q,c=INK,s=4.6,z=3):
    """随画板缩放的尖箭头。"""
    v=np.array(q,dtype=float)-p;v=v/max(np.linalg.norm(v),1e-10)
    w=np.array([-v[1],v[0]])
    shape_fill(ax,[q,q-s*2.718*v+s*w,q-s*2.117*v,q-s*2.718*v-s*w],c,z=z)
    wire(ax,[p,q-2.376*s*v],c,.686,0,z=z)


def sample_searchLoop(rng):
    return dict(a=dict(labels=['FunSearch', 'Specification', 'Prompt', 'Pretrained LLM', 'Evaluation', 'New program', 'Programs\ndatabase'], scores=[0.34, 0.88, 0.27], minimum=0.67, graph=[2, 3, 2], archive=[3, 0, 1, 2], candidates=rng.integers(2, 9, (4, 6)), retrieved=[0, 3]))


def snippet_card(ax,x,y,w,h,lines,tone):
    plate_rect(ax,[x-w/2,y-h/2,w,h],fc=PAPER,ec="#5c87d8",lw=2.839,r=1.33,z=3.136)
    for j,f in enumerate(lines):
        b=y+h*(.354-.691*j/max(1,len(lines)-1))
        wire(ax,[(x-.367*w,b),(x-.318*w,b)],INK,.641,0,z=3.331)
        wire(ax,[(x-.276*w,b),(x+(.069*f-.231)*w,b)],tone,.882,0,z=3.42)


def draw_searchLoop(ax,d,i):
    drawing_board(ax,730,378);t=d["labels"];s=np.asarray(d["scores"])
    if not 1<=len(s)<=len(d["candidates"]) or np.any((s<0)|(s>1)) or max(s)<d["minimum"]:
        raise ValueError("请给出范围在 0 到 1 的分数，且至少一项通过阈值")
    tones=["#ffc72e","#09b491","#eb2b8a","#769ab8"]
    wire(ax,[(125,343),(125,352),(598,352),(598,343)],INK,.955,0)
    sheet_note(ax,365,368,t[0],14.046)
    for x,y,j in [(45,217,1),(176,77,2),(275,298,3),(489,329,4),(676,217,5),(386,19,6)]:
        sheet_note(ax,x,y,t[j],12.142)
    lines=d["candidates"]
    snippet_card(ax,45,179,46,51,lines[0],tones[3])
    snippet_card(ax,176,131,40,80,np.ravel(lines[:3]),tones[2])
    tone="#97adbb"
    tier_net(ax,243,215,66,63,d["graph"],c=tone,r=5.779)
    for j,n in enumerate(d["graph"]):
        for y in 246.5+31.5*n/max(d["graph"])*np.linspace(-1,1,n):
            light_orb(ax,243+66*j/(len(d["graph"])-1),y,5.58,"#9fb1be",edge=tone)
    for j,y in enumerate(np.linspace(296,178,len(s))):
        v=s[j];h=32 if len(s)<4 else 26
        snippet_card(ax,403,y,39,h*.642,lines[j],tones[j%4])
        wire(ax,[(333,246+(y-236)*.258),(373,y)],INK,1.052,8.826)
        wire(ax,[(433,y),(461,y)],INK,1.361,9.739)
        plate_rect(ax,[466,y-h/2,29,h],fc="#d7e9ed",r=2,lw=1.216)
        for k in range(5):
            plate_rect(ax,[470+4*k,y-4,2.84,2+v*(2*k+2)],fc=[tone,tones[0]][k%2],lw=.612)
        good=v>=d["minimum"]
        plate_rect(ax,[484,y-h/2-2,15,15],fc="#c9d93a" if good else "#e74e4a",lw=1.247,r=-1,z=3.19)
        check_mark(ax,491.5,y-h/2+5.49,good,INK,4.941)
    v=max(range(len(s)),key=lambda k:s[k])
    top=np.linspace(296,178,len(s))[v]
    p=[505,top];q=[506,64]
    soft_path(ax,[p,[580,top-12],[580,89],q],INK,1.475)
    dark_tip(ax,[520,73],q,INK,3.78)
    for x,y in [(558,(top+69)/2),(684,179)]:
        snippet_card(ax,x,y,41 if x<600 else 48,22 if x<600 else 41,lines[v],tones[v%4])
    for p,q in [((88,179),(129,179)),((187,176),(233,215)),((611,179),(646,179))]:
        wire(ax,[p,q],INK,1.274,9.75)
    plate_rect(ax,[257,45,231,43],fc=PAPER,ec="#d7d6c9",r=8,lw=2.139)
    xs=np.linspace(286,458,len(d["archive"]))
    for x,k in zip(xs,d["archive"]):snippet_card(ax,x,66,34,19,lines[k],tones[k%4])
    for j,k in enumerate(d["retrieved"]):
        y=141-22*j;x=xs[k]
        wire(ax,[(x,77),(x,y),(199,y)],INK,.958,8.063,"--")


def check_mark(ax,x,y,good,c=None,size=6,z=4):
    c=c if c is not None else ("#12815c" if good else "#ea1717")
    if good:
        wire(ax,np.array([[-.74,-.08],[-.24,-.63],[.89,.68]])*size+[x,y],c,size*.271,0,z=z)
    else:
        for k in (1,-1):wire(ax,np.array([[-.659,-.82*k],[.659,.82*k]])*size+[x,y],c,size*.237,0,z=z)


def tier_net(ax,x,y,w,h,layers,c=INK,r=3,full=True):
    for j,n in enumerate(layers):
        if n<1 or len(layers)<2:raise ValueError("给出至少两列，节点数为正数")
        xx=x+w*j/(len(layers)-1)
        t=np.linspace(-1,1,n) if n>1 else np.array([0.])
        ys=y+.5*h+.5*h*n/max(layers)*t
        if j:
            for a in last:
                for k,b in enumerate(ys):
                    if full or abs(a-b)<.517*h:wire(ax,[[left,a],[xx,b]],c,.388,0,z=2.21)
        for u in ys:plate_rect(ax,[xx-r,u-r,2*r,2*r],fc=PAPER,ec=c,lw=.722,r=-1,z=2.46)
        last=ys;left=xx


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
    'searchLoop': draw_searchLoop,
}
EXAMPLE = sample_searchLoop
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
