"""S09 · 三种注意力机制的空间范围
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13101865/figure/F6/

python S09.py --write-example demo.json
python S09.py --data demo.json --out result --format svg pdf png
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
ID = 'S09'
SEED = 1009
PALETTE = ['#E92B2B', '#6D9EEB', '#C3C2FE', '#290700']
SIZE = (12.681, 6.384)
PANELS = [
    ('a', 'patchAttention', (0.007, 0.042, 0.282, 0.874)),
    ('b', 'patchAttention', (0.302, 0.042, 0.293, 0.874)),
    ('c', 'patchAttention', (0.617, 0.042, 0.377, 0.874)),
]
MARKS = [[0.132, 0.996], [0.438, 0.996], [0.792, 0.996]]
DESIGN = {'letter': 15.41}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def sample_windows3(rng):
    doc = {}
    for j, key in enumerate('abc'):
        title = ['Column concatenation', 'Local attention', 'Cross-level attention']
        label = ['2D attention windows with\nvertical levels concatenated', '3D attention windows', '2D windows  +  column attention']
        dims = [[[2, 2, 1]], [[2, 2, 2]], [[2, 2, 4], [4, 4, 2]]][j]
        doc[key] = dict(title=title[j], dims=dims, methods=[['2D\nattention'], ['3D\nattention'], ['2D\nattention', '1D\nattention']][j], end='MLP', label=label[j], notes=['Parameter count  O(Z²d²)', 'Parameter count  O(d²)', 'Parameter count  O(d²)'][j], detail='Receptive field size', range=['Z', '2', 'Z'][j])
    return doc


def volume_tiles(ax,x,y,size,dims,depth=.4,c="#eeeeee"):
    a,b,m=map(int,dims)
    if min(a,b,m)<=0:raise ValueError("视窗格数至少为 1")
    w=size/(1+depth);h=w;z=(size-w)/m;x-=size/2;y-=size/2
    for k in range(m-1,-1,-1):
        for j in range(b):
            for l in range(a):
                u=x+l*w/a+k*z;v=y+j*h/b+k*z
                sw=.91*w/a;sh=.934*h/b
                p=u+sw;q=v+sh;delta=z*.872
                plate_rect(ax,[u,v,sw,sh],fc=c,ec="#434343",lw=.776)
                shape_fill(ax,[(u,q),(u+delta,q+delta),(p+delta,q+delta),(p,q)],blend(c,PAPER,.26),"#414141",.651)
                shape_fill(ax,[(p,v),(p,q),(p+delta,q+delta),(p+delta,v+delta)],blend(c,INK,.224),"#414141",.651)


def draw_patchAttention(ax,d,i):
    w=[209,209,281][i];drawing_board(ax,w,317)
    def text(x,y,s):sheet_note(ax,x,y,s,11.869,family="DejaVu Serif")
    sheet_note(ax,w/2,304,d["title"],12.837,b=True)
    p=d["methods"]+[d["end"]]
    xs=np.linspace(48,w-48,len(p))
    wire(ax,[(7,255),(w-4,255)],INK,.661,5.973,z=1.131)
    for j,(x,t) in enumerate(zip(xs,p)):
        c=color(int(j==len(p)-1))
        plate_rect(ax,[x-26,229,52,52],t,c,blend(c,INK,.25),10.319,.755,5.83,bold=True)
        wire(ax,[(x-30,255),(x-30,214),(x+30,214),(x+30,255)],INK,.587,4.81,z=1.235)
    if i<2:volume_tiles(ax,w/2,143,75+31*i,d["dims"][0],.046 if not i else .445)
    else:
        for j,x in enumerate([71,218]):volume_tiles(ax,x,142,109,d["dims"][j],.416 if not j else .543)
        sheet_note(ax,145,145,"+",27.04,b=True)
    text(w/2,58,d["label"]);text(w/2,25,d["notes"]);text(w/2,9,d["detail"]+"   "+d["range"])
    if i!=2:wire(ax,[(w-1,.634),(w-1,298)],INK,1.132,0)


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
    'patchAttention': draw_patchAttention,
}
EXAMPLE = sample_windows3
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
