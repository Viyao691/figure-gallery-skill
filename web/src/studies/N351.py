"""N351 · 古文字修复的多任务网络
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-022-04448-z/figures/2

python N351.py --write-example demo.json
python N351.py --data demo.json --out result --format svg pdf png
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
ID = 'N351'
SEED = 351
PALETTE = ['#6ABEEA', '#FFCA37', '#DAEFFA', '#C385B9']
SIZE = (12.391, 7.378)
PANELS = [
    ('a', 'decipher', (0.01, 0.044, 0.98, 0.95)),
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


def sample_decipher(rng):
    a = dict(labels=['Inputs', 'Characters', 'Words', 'Positional\ninformation', 'Torso', 'Sparse multihead\nattention', 'Add and normalize', 'Feed forward', 'Outputs', 'Task heads', 'Restoration', 'Region', 'Date', 'Feedforward'], chars=list('–––ο το αθηναιων'), words=[[4, '[unk]'], [1, ''], [2, 'το'], [1, ''], [8, 'αθηναιων']], masked=[0, 1, 2], restored=['δ', 'η', 'μ'], layers=8, outputs=[[0.81, 0.56, 0.29, 0.13, 0.09, 0.05, 0.03], [0.09, 0.23, 0.65, 1, 0.88, 0.4, 0.16]])
    return dict(a=a)


def draw_decipher(ax,d,i):
    drawing_board(ax,594,350);t=d["labels"];gray="#dcdee2";blue="#1ca6e3";yellow="#f9c326";ink="#097196"
    if sum(n for n,s in d["words"])!=len(d["chars"]):raise ValueError("词跨度的合计与字符列数不一致")
    for k,y in enumerate([342,311,279,10,10,10,10,10,138]):
        if k<3 or k==8:sheet_note(ax,80,y,t[k],13.541,ha="right")
    dx=500/len(d["chars"])
    for j,c in enumerate(d["chars"]):
        x=90+j*dx
        plate_rect(ax,[x,295,dx,31],c,gray if j in d["masked"] else PAPER,"#c4c6c8",14.589,lw=.648)
        if j in d["masked"]:wire(ax,[(x+dx/2,252),(x+dx/2,127)],"#cccccc",.849,0,"--")
    x=90
    for n,s in d["words"]:
        plate_rect(ax,[x,264,n*dx,31],s,PAPER,"#c4c6c8",13.56,lw=.668)
        x+=n*dx
    sheet_note(ax,516,234,t[3],12.373,ha="left")
    plate_rect(ax,[486,226,18,18],r=-1,ec=ink,lw=1.071)
    u=np.linspace(-np.pi,np.pi,26)
    wire(ax,np.c_[495+u*2.446,235-4.1*np.sin(u)],ink,1.199,0)
    wire(ax,[(495,264),(495,244)],ink,1,7.3)
    sheet_note(ax,405,218,t[4],14.313,ha="left")
    sheet_note(ax,416,194,str(d["layers"])+"×",12.103)
    plate_rect(ax,[400,2,191,205],fc="none",ec="#c3c5c8")
    for x in [449,481,513,545]:wire(ax,[(495,226),(495,197),(x,197),(x,184)],ink,.99,7.103)
    for j,(y,h,c) in enumerate([(161,43,"#be4b9a"),(115,24,"#1eac23"),(75,24,blue),(35,24,"#1eac23")]):
        plate_rect(ax,[421,y-h/2,142,h],t[[5,6,7,6][j]],PAPER,c,12.671,1.106,r=5.447)
        if j<3:wire(ax,[(493,y-h/2),(493,127 if j==0 else y-28)],ink,.888,6.083)
    for y,k in [(197,161),(96,35)]:wire(ax,[(493,y),(579,y),(579,k),(564,k)],ink,.934,6.127)
    sheet_note(ax,309,139,t[9],13.332)
    for j,y in enumerate((107,64,19)):
        sheet_note(ax,80,y,t[10+j],12.883,ha="right")
        plate_rect(ax,[246,y-12,126,24],t[13],PAPER,blue,12.084,1.094,r=4.201)
        wire(ax,[(398,y),(375,y)],ink,1.04,7.475)
        wire(ax,[(240,y),(217 if j else 90+dx*len(d["restored"])+3,y)],ink,1.112,7.473)
        if not j:
            for k,c in enumerate(d["restored"]):plate_rect(ax,[90+dx*k,y-16,dx,32],c,gray,"#c4c6c8",14.711)
        else:
            plate_rect(ax,[90,y-16,125,32],ec="#bebfbf")
            v=d["outputs"][j-1];size=98/len(v)
            ax.bar(102+size*(np.arange(len(v))+.5),np.array(v)*23,bottom=y-12,width=.782*size,color=blue if j==1 else yellow,zorder=3)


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
    'decipher': draw_decipher,
}
EXAMPLE = sample_decipher
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
