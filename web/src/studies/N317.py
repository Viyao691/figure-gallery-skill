"""N317 · 双层薄膜的自组装
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-024-07481-2/figures/1

python N317.py --write-example demo.json
python N317.py --data demo.json --out result --format svg pdf png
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
ID = 'N317'
SEED = 317
PALETTE = ['#FDE8DB', '#725C4F', '#93CC99', '#C72127']
SIZE = (12.655, 8.946)
PANELS = [
    ('a', 'polymerField', (0.01, 0.036, 0.978, 0.941)),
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


def sample_polymerField(rng):
    return dict(a=dict(fibers=[rng.normal(0, 1, (67, 24)) for _ in range(2)], tangles=rng.uniform(0.69, 1.43, (19, 5)), length=31, split=13, title=['Phase separation', 'Supported membrane', 'Upper segment', 'Lower segment', 'Interfacial displacement', 'Solution', 'Mixed layer', 'Membrane', 'Top phase', 'Bottom phase']))


def segment_knot(ax,x,y,r,coeff,c):
    a,b,u,v,w=coeff
    t=np.linspace(0,6*np.pi,276)
    p=x+r*(np.sin(a*t*1.862)+.45*np.cos(b*t*3.315)+.34*np.cos(u*t*1.879))
    q=y+r*(np.cos(w*t*2.959)-.5*np.cos(v*t*4.926)+.35*np.sin(t))
    ax.plot(p,q,lw=.66,color=c,zorder=2.61)


def film_tile(ax,x,y,w,open_gap=0):
    v=np.array([[x,y+31],[x+w*.426,y],[x+w,y+19],[x+w*.571,y+51]])
    q=v+[0,35]
    for j in (0,1):
        shape_fill(ax,[v[j],v[j+1],q[j+1],q[j]],["#715847","#f6d8c3"][j])
    shape_fill(ax,q,"#57616a" if open_gap else "#b7947d",INK,lw=.74)
    p=q+[0,open_gap]
    for j in (0,1):
        shape_fill(ax,[p[j],p[j+1],p[j+1]+[0,16],p[j]+[0,16]],["#56984e","#aec6b3"][j],alpha=.71)
    shape_fill(ax,p+[0,16],"#99c78f",alpha=.942)


def draw_polymerField(ax,d,i):
    drawing_board(ax,720,501);t=d["title"];red="#d2202d";blue="#1b6cb6";brown="#896d5a"
    coeff=d["tangles"]
    for j,(x,w) in enumerate([(18,190),(247,211)]):
        for k,c in enumerate(["#ffe6d6","#e0f1fa"]):plate_rect(ax,[x,215+133*k,w,133],fc=c,ec="none",z=1)
        sheet_note(ax,x+w/2,492,t[j],9.581)
    for j in range(2):sheet_note(ax,7,416-137*j,t[8+j],8.547,rot=90)
    for j,(x,y) in enumerate([(50,433),(166,427),(78,380),(147,386),(58,318),(115,304),(161,279),(54,249),(158,245),
            (288,452),(415,447),(302,249),(393,248)]):
        segment_knot(ax,x,y,10.694,coeff[j],red if y<350 else blue)
        if y>350:segment_knot(ax,x,y,8.21,coeff[j+1],brown)
    wire(ax,[(213,361),(240,361)],INK,.84,7.55)
    for j,mat in enumerate(d["fibers"]):
        for k,row in enumerate(mat):
            u=251+202.145*k/(len(mat)-1)
            x=u+1.762*np.cumsum(np.array(row)-np.mean(row))*.66
            y=np.linspace(293,406,len(row))+np.sin(k*2.786)*4.155+j*1.481
            for m,(a,b,c) in enumerate([(0,9,red),(8,16,brown),(15,len(y),blue)]):
                tone=blend(c,INK if (k+j)%2 else PAPER,.23)
                wire(ax,list(zip(x[a:b],y[a:b])),tone,1.49 if not j else .897,0,z=2.25+j*.239+k*.001)
    for j in range(2):
        u=465;v=418-112*j
        wire(ax,[(456,392-69*j),(473,392-69*j),(492,v+24)],INK,.892,0)
        sheet_note(ax,499,v+25,t[2+j],9.012,ha="left")
        x=np.linspace(502,702,158)
        for m in range(2):
            a=x[m*63:m*95+63]
            ax.plot(a,v-33+5.22*np.sin(a*.144),color=([blue,red][j] if not m else brown),lw=2.4)
            ax.plot(a[::6],v+2.99+6.42*np.cos(np.arange(len(a[::6]))*3.121),color=([blue,red][j] if not m else INK),lw=.842)
    film_tile(ax,2,28,167)
    film_tile(ax,541,28,175,45)
    for j,k in enumerate((0,1)):sheet_note(ax,55+586*j,14,t[5+2*k],9.474)
    plate_rect(ax,[187,5,313,165],fc="#e6f4fa",ec=INK)
    shape_fill(ax,[(187,5),(187,81),(500,81),(500,5)],"#ffe6d6",z=2.062)
    shape_fill(ax,[(297,81),(401,159),(426,169),(499,169),(499,81)],"#ecf3de",z=2.103)
    for j in range(d["length"]):
        x=195+297*j/(d["length"]-1)
        for k in range(3):
            y=np.linspace(58+14*k,72+14*k,21)
            u=x+1.511*np.sin(y*.97+j)
            if k==2 and j>d["split"]:
                turn=min(1,(j-d["split"])/6)
                u=u+turn*(y-86)*.416;y=y+turn*(y-86)*1.111
            wire(ax,list(zip(u,y)),[red,INK,blue][k],1.113,0)
    for j in range(14):
        segment_knot(ax,205+(j%7)*44 if j<7 else 213+(j%7)*29.97,26+7.37*np.sin(j) if j<7 else 134+9*np.sin(j),
                   7.527,coeff[(j+5)%len(coeff)],red if j<7 else blue)
    shape_fill(ax,[(75,150),(91,150),(86,104),(82,104)],"#454749",z=3.16)
    plate_rect(ax,[75,147,16,6],fc="#797774",ec=INK,r=-1,z=3.21)
    light_orb(ax,84,96,10.27,"#7aacc9",z=3.257)
    for y in [5,170]:wire(ax,[(84,96),(187,y)],INK,.844,0)
    wire(ax,[(505,88),(534,88)],INK,.88,8.981)
    sheet_note(ax,344,183,t[4],10.142)
    sheet_note(ax,611,189,t[6],9.417)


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
    'polymerField': draw_polymerField,
}
EXAMPLE = sample_polymerField
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
