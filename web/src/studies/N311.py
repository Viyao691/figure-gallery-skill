"""N311 · 旁观者与参与者的信任博弈
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-023-38592-5/figures/1

python N311.py --write-example demo.json
python N311.py --data demo.json --out result --format svg pdf png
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
ID = 'N311'
SEED = 311
PALETTE = ['#9747A1', '#47AE47', '#2B7AB8', '#E11414']
SIZE = (11.85, 4.135)
PANELS = [
    ('a', 'pairedChoices', (0.009, 0.061, 0.982, 0.919)),
]
MARKS = [[]]
DESIGN = {}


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


def sample_pairedChoices(rng):
    return dict(a=dict(labels=['Beneficiary', 'Helper', 'Punisher', 'Trustor'], colors=['#e8171b', '#1379bf', '#24a844', '#a638aa'], relations=[[1, 0], [2, 1], [3, 2]], labels_edge=['Share?', 'Punish?', ''], eyes=[1, 2], pairs=[[1, 3], [2, 3]], rounds=['Step 1    Send?', 'Step 2    Return?'], titles=['Third-party decision', 'Trust game']))


def social_player(ax,x,y,k,d):
    c=d["colors"][k]
    plate_rect(ax,[x-15.1,y+48,30.2,29.2],fc=PAPER,ec=c,r=-1,lw=1.99)
    for s in [-1,1]:
        plate_rect(ax,[x+s*6-2.9,y+61,5.8,5.4],fc=PAPER,ec=c,r=-1,lw=1.452)
    p=np.array([[-16,1],[-16,27],[-16,14],[-22,14],[-22,31],[-19,42],[-11,47],[0,48],[11,47],[19,42],
              [22,31],[22,14],[16,14],[16,27],[16,1],[0,1],[0,15],[0,1],[-16,1]])
    wire(ax,p+[x,y],c,1.98,0)
    sheet_note(ax,x,y-17,d["labels"][k],10.776,c,b=True)


def curly_title(ax,x,y,w,text,fs=10.92):
    q=w/2
    soft_path(ax,[(x-q,y),(x-q,y+15),(x-12,y),(x,y+18),(x+12,y),(x+q,y+15),(x+q,y)],INK,.821)
    sheet_note(ax,x,y+31,text,fs)


def draw_pairedChoices(ax,d,i):
    drawing_board(ax,728,245)
    pts=[32,148,267,378]
    for j,x in enumerate(pts):social_player(ax,x,77,j,d)
    for j,(a,b) in enumerate(d["relations"]):
        h=np.sign(pts[b]-pts[a]);x=(pts[a]+pts[b])/2
        wire(ax,[(pts[a]+h*31,103),(pts[b]-h*31,103)],INK,1.916,13.11)
        sheet_note(ax,x,126,d["labels_edge"][j],10.14)
        if j in d["eyes"]:
            y=87 if d["labels_edge"][j] else 127
            soft_path(ax,[(x-17,y),(x-7,y+10),(x+8,y+10),(x+17,y),(x+6,y-10),(x-7,y-10),(x-17,y)],INK,1.824)
            plate_rect(ax,[x-5,y-5,10,10],fc=INK,r=-1,lw=.446)
            for t in range(-3,4):wire(ax,[(x+t*4,y+7-.453*t*t),(x+t*5,y+11-.534*t*t)],INK,1.255,0)
    curly_title(ax,150,160,292,d["titles"][0])
    curly_title(ax,622,205,204,d["titles"][1])
    for j,(a,b) in enumerate(d["pairs"]):
        y=131-108*j
        for k,x in [(a,531),(b,694)]:social_player(ax,x,y,k,d)
        for n in (0,1):
            level=y+43-19*n
            wire(ax,[(660 if not n else 562,level),(562 if not n else 660,level)],INK,1.825,11.42)
            sheet_note(ax,611,level+(-16 if n else 15),d["rounds"][n],9.76,b=True)
        ax.add_patch(patches.FancyArrowPatch((441,119+14*(1-2*j)),(483,y+34),arrowstyle="simple,head_length=17,head_width=37,tail_width=19",
                     fc=PAPER,ec=INK,lw=1.41))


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


def soft_path(ax,p,c=INK,lw=1,ls="-",z=2,fc="none"):
    n=(len(p)-1)//3
    if not n or len(p)!=3*n+1:raise ValueError("三次曲线每段需两控制点和终点")
    b=patches.PathPatch(Shape(p,[Shape.MOVETO]+[Shape.CURVE4]*3*n),fc=fc,ec=c,lw=lw,ls=ls,zorder=z,capstyle="round")
    ax.add_patch(b)
    return b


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
    'pairedChoices': draw_pairedChoices,
}
EXAMPLE = sample_pairedChoices
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
