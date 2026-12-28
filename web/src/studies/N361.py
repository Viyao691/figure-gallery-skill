"""N361 · 城市绿地文献筛选双通道
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s44284-023-00020-6/figures/1

python N361.py --write-example demo.json
python N361.py --data demo.json --out result --format svg pdf png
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
ID = 'N361'
SEED = 361
PALETTE = ['#FFC000', '#48566C', '#9DC3E6', '#BC8C00']
SIZE = (13.121, 9.78)
PANELS = [
    ('a', 'reviewFilter', (0.004, 0.033, 0.992, 0.964)),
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


def sample_reviewFilter(rng):
    a = dict(title=['Identification of studies via databases and registers', 'Identification of studies via other methods'], labels=['Identification', 'Screening', 'Included', 'Records identified from', 'Records removed before\nscreening', 'Duplicates removed', 'Title and abstract screening', 'Records excluded', 'Studies sought for retrieval', 'Studies not retrieved', 'Studies assessed for eligibility', 'Studies excluded', 'Reports sought for retrieval', 'Reports not retrieved', 'Reports assessed for eligibility', 'Reports excluded', 'Studies included in review', 'Reports included in review', 'Excluded at critical appraisal', 'Included after appraisal', 'Cities', 'Sites'], first=[1807, 1010, 218, 21], second=[211, 82, 27, 41, 13, 11], first_names=['Index A', 'Index B', 'Catalogue C', 'Catalogue D'], second_names=['Search A', 'Search B', 'Search C', 'Sources D', 'Sources E', 'Sources F'], duplicate=[450, 85], screened_out=2051, missing=[16, 17, 19], unavailable=41, miss_names=['Duplicate studies', 'No full text', 'No access'], reasons=['Unrelated topic', 'Missing time information', 'Different exposure', 'No records', 'Insufficient detail', 'Review', 'Other reasons'], exclude=[[61, 82, 54, 78, 61, 23, 34], [31, 23, 10, 18, 42, 24, 13]], last=23, analyses=[204, 351])
    return dict(a=a)


def draw_reviewFilter(ax,d,i):
    drawing_board(ax,858,619);edge="#405269";t=d["labels"]
    def stage(x,y,w,h,label):
        plate_rect(ax,[x,y,w,h],fc=PAPER,ec=edge,lw=1.254)
        sheet_note(ax,x+7,y+h/2,label,10.379,ha="left",linespacing=1.126)
    def n(number):
        if number<0 or int(number)!=number:raise ValueError("筛选数量应为非负整数，请核对累计扣除数")
        return f" (n = {int(number):,})"
    def rows(k,values):
        if len(k)!=len(values):raise ValueError("各来源或理由需与数量一一对应")
        return "\n".join("    "+v+n(w) for v,w in zip(k,values))
    for j,x in enumerate([44,455]):
        plate_rect(ax,[x,594,397,23],d["title"][j],"#ffc000","#c79916",11.056)
    for j,(y,h) in enumerate([(478,111),(206,244),(2,191)]):plate_rect(ax,[3,y,24,h],t[j],"#9dc3e6",INK,11.338,1.24,rotation=90)
    stage(44,478,171,109,t[3]+"\n"+rows(d["first_names"],d["first"]))
    stage(257,478,184,109,t[4]+"\n"+t[5]+"\n"+n(d["duplicate"][0]))
    stage(455,463,197,124,t[3]+"\n"+rows(d["second_names"],d["second"]))
    stage(685,487,167,49,t[5]+"\n"+n(d["duplicate"][1]))
    a=sum(d["first"])-d["duplicate"][0];b=sum(d["second"])-d["duplicate"][1]
    for x,j,v,w in [(44,6,a,171),(257,7,d["screened_out"],184)]:
        stage(x,405,w,46,t[j]+"\n"+n(v))
    a-=d["screened_out"]
    for j,(x,u,w,m,missing) in enumerate([(44,257,184,a,sum(d["missing"])),(455,681,171,b,d["unavailable"])]):
        stage(x,331,171,48,t[8+j*4]+"\n"+n(m))
        stage(u,316 if not j else 331,w,63 if not j else 48,t[9+j*4]+"\n"+(rows(d["miss_names"],d["missing"]) if not j else n(missing)))
        stage(x,259,171,47,t[10+j*4]+"\n"+n(m-missing))
        stage(u,164,w,142,t[11+j*4]+"\n"+rows(d["reasons"],d["exclude"][j]))
    a-=sum(d["missing"])+sum(d["exclude"][0])
    b-=d["unavailable"]+sum(d["exclude"][1])
    stage(44,128,171,66,t[16]+"\n"+n(a)+"\n"+t[17]+"\n"+n(b))
    stage(257,104,184,45,t[18]+"\n"+n(d["last"]))
    stage(44,65,171,38,t[19]+"\n"+n(a+b-d["last"]))
    for j in range(2):stage(44+88*j,2,83,39,t[20+j]+"\n"+n(d["analyses"][j]))
    for y in [534,428,356,284,138]:wire(ax,[(215,y),(257,y)],edge,1.162,7.317)
    for y in [356,284]:wire(ax,[(626,y),(681,y)],edge,1.162,7.317)
    wire(ax,[(652,510),(685,510)],edge,1.162,7.317)
    for y,v in [(478,451),(405,379),(331,306),(259,194),(128,103)]:wire(ax,[(129,y),(129,v)],edge,1.162,7.317)
    for x in [85,173]:wire(ax,[(x,65),(x,41)],edge,1.162,7.317)
    for y,v in [(463,379),(331,306)]:wire(ax,[(542,y),(542,v)],edge,1.162,7.317)
    wire(ax,[(542,259),(542,161),(215,161)],edge,1.162,7.317)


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
    'reviewFilter': draw_reviewFilter,
}
EXAMPLE = sample_reviewFilter
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
