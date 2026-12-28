"""N352 · 城市腹地的空间划分步骤
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s44284-024-00083-z/figures/3

python N352.py --write-example demo.json
python N352.py --data demo.json --out result --format svg pdf png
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
ID = 'N352'
SEED = 352
PALETTE = ['#111212', '#4D4D4D', '#888888', '#C3C4C4']
SIZE = (11.784, 9.221)
PANELS = [
    ('a', 'catchments', (0.011, 0.04, 0.977, 0.951)),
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


def sample_catchments(rng):
    return dict(a=dict(labels=['Extract urban\ncentres from\nGHS-SMOD', 'Determine urban\ntiers of the urban\ncentres', 'Group centres\nby urban tier', 'Towns and\ncities by size', 'Combine urban\ncentres by services', 'Providers of', 'activities', 'For each travel time cutoff', 'Determine catchments\nfor centres at each\ntravel time cutoff', 'Overlay catchments\nfor activity tiers', 'Classify\ncity-region\npatches', 'Catchments grouped\nby activity tier', 'City-region\npatches', 'City-region\npatch types'], types=['Towns', 'Small cities', 'Medium cities', 'Large cities'], depths=[4, 3, 2, 1], cutoffs=[1, 2, 3], unit='h'))


def page_stack(ax,x,y,w,h,label,n=1,fs=10.263):
    for k in range(n-1,-1,-1):
        a=x-w/2+6*k;b=y-h/2+6*k
        v=np.linspace(.0,1,54)
        p=[(a,b+h),(a+w,b+h)]+list(zip(a+w*v[::-1],b+4*np.cos(v[::-1]*np.pi+.18)))
        shape_fill(ax,p,PAPER,INK,.902,2.207-.127*k)
    sheet_note(ax,x,y,label,fs)


def draw_catchments(ax,d,i):
    drawing_board(ax,609,462)
    t=d["labels"];q=d["cutoffs"]
    for x,y,w,k in [(53,433,101,0),(53,350,101,1),(185,433,101,2),(452,433,110,4),(452,133,134,8),
                    (274,133,102,9),(117,133,101,10)]:
        plate_rect(ax,[x-w/2,y-25,w,50],t[k],PAPER,INK,10.391,.875)
    page_stack(ax,178,333,88,59,t[3],3)
    for x,y,w,k,n in [(117,39,76,13,1),(274,39,76,12,1),(446,31,119,11,len(q))]:
        page_stack(ax,x,y,w,48,t[k],n)
    wire(ax,[(1,175),(1,181),(608,181),(608,175)],INK,.938,0)
    sheet_note(ax,4,191,t[7]+" ("+", ".join(str(v)+d["unit"] for v in q)+")",9.582,ha="left")
    for path in [[(53,408),(53,375)],[(104,350),(119,350),(119,433),(134,433)],[(185,408),(185,376)],
          [(235,349),(258,349),(258,433),(397,433)],[(452,408),(452,394)],[(332,394),(575,394)],
          [(332,200),(575,200)],[(452,200),(452,158)],[(452,108),(452,56+6*(len(q)-1))],
          [(388,50),(353,50),(353,133),(325,133)],[(274,108),(274,64)],[(236,42),(194,42),(194,133),(168,133)],[(117,108),(117,64)]]:
        wire(ax,path,INK,1.046,0 if path[0][1] in [394,200,408] and path[-1][1] in [394,200] else 7.268,z=1.267)
    for j,x in enumerate([332,413,494,575]):
        depth=int(d["depths"][j])
        if not 1<=depth<=len(d["types"]):raise ValueError("层数超出给定类型")
        for k,label in enumerate(d["types"][-depth:]):
            plate_rect(ax,[x-33,363-13.71*k,66,13.71],label,PAPER,INK,8.096,.733)
        page_stack(ax,x,269,68,51,t[5]+"\n"+str(j+1)+"\n"+t[6],1,9.236)
        for a,b in [(394,376.7),(376.7-depth*13.71,294.5),(244,200)]:
            wire(ax,[(x,a),(x,b)],INK,.912,6.438 if a<377 and a>245 else 0,z=1.203)


DRAW = {
    'catchments': draw_catchments,
}
EXAMPLE = sample_catchments
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
