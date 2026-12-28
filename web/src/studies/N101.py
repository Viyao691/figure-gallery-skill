"""N101 · 工序变化与能耗矩阵的连线对照
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41560-023-01355-z/figures/2

python N101.py --write-example demo.json
python N101.py --data demo.json --out result --format svg pdf png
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
ID = 'N101'
SEED = 101
PALETTE = ['#F9B379', '#F58220', '#FDE9D8', '#199A7C']
SIZE = (10.83, 8.24)
PANELS = [
    ('a', 'transferTable', (0.017, 0.039, 0.965, 0.949)),
]
MARKS = [[]]
DESIGN = {'font': 7.26}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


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


def sample_transferTable(rng):
    tags = ['Mixing', 'Coating', 'Drying', 'Shaping', 'Rolling', 'Cutting', 'Stacking', 'Finishing', 'Packing', 'Inspection']
    n = 22
    route = [f'{tags[i % 10]}   {i // 10 + 1}' for i in range(n)]
    order = np.array([j for j in range(n) if j % 5 != 4])
    rng.shuffle(order)
    order = order[np.argsort(order // 6, kind='stable')]
    ref = rng.uniform(3, 12, n)
    ratio = rng.choice([0.5, 0.75, 0.9, 1.0, 1.25, 1.5], size=(len(order), 5))
    return dict(a=dict(labels=route, order=order, reference=ref, comparison=ref[order, None] * ratio, confidence=rng.integers(0, 3, len(order)), groups=['Hopper', 'Mixer', 'Grid', 'Heater', 'Cooler'], scenarios=['A', 'B', 'C', 'D', 'E'], left='Reference process', right='Resource demand relative to reference', unit='kWh'))


def rect_text(ax,x,y,w,h,tone,text,fs=6.46,c=INK,left=False,bold=False):
    ax.add_patch(patches.Rectangle((x,y),w,h,fc=tone,ec=PAPER,lw=.453))
    ax.text(x+(.007 if left else w*.5),y+.492*h,text,ha="left" if left else "center",va="center",
            color=c,fontsize=fs,weight="bold" if bold else "normal")


def draw_transferTable(ax,d,i):
    schematic(ax);m=len(d["labels"]);n=len(d["order"]);modes=d["scenarios"];w=.397/len(modes)
    ref=vector(d["reference"]);v=np.asarray(d["comparison"])
    if len(ref)!=m or min(ref)<=0 or v.shape!=(n,len(modes)) or n!=len(d["confidence"]):
        raise ValueError("基准必须为正，并给每条映射提供替代值和置信级别")
    for j in range(90):
        ax.add_patch(patches.Rectangle((.174+.292*j/90,.848),.292/90+.0005,.149,fc=blend("#159e86","#a4460a",j/90),lw=0))
    ax.text(.317,.95,d["left"],color=PAPER,ha="center",fontsize=9.08,weight="bold")
    ax.text(.317,.884,"Baseline",color=PAPER,ha="center",fontsize=8.35)
    rect_text(ax,.568,.946,.397,.047,color(1),d["right"],8.41,PAPER,bold=True)
    for j,txt in enumerate(modes):rect_text(ax,.568+w*j,.851,w,.084,blend(color(1),PAPER,.16+.706*j/len(modes)),txt,8.5)
    for x,w0,name in [(0,.153,"Process"),(.17,.164,"Equipment"),(.334,.069,"Value"),(.403,.063,"Unit")]:
        rect_text(ax,x,.797,w0,.041,"#b6b6b6",name,7.34)
    h=.755/m
    for j,label in enumerate(d["labels"]):
        y=.78-(j+1)*h
        for x,w0,name in [(0,.153,label),(.17,.164,d["groups"][j%len(d["groups"])]),(.334,.069,f"{ref[j]:.2f}"),(.403,.063,d["unit"])]:
            rect_text(ax,x,y,w0,.944*h,"#d6d6d6" if j%4!=3 else "#ececec",name,6.55,left=x<.2)
    key=["#169c84","#fdb625","#d73822"]
    for k,j in enumerate(d["order"]):
        if not 0<=j<m:raise ValueError("步骤索引越界")
        y=.807-(k+1)*.571/n-.016*(k//6);h1=.534/n;x=.484+.066*((k*3)%n)/n
        y0=.78-(j+.5)*h
        ax.plot([.466,x,x,.566],[y0,y0,y+.5*h1,y+.5*h1],lw=.533,c="#a4a4a4")
        for t,u in enumerate(v[k]/ref[j]):
            tone="#dbdcdb" if np.isclose(u,1) else blend(color(1),PAPER,np.clip(.81-abs(1-u),.08,.92))
            rect_text(ax,.568+w*t,y,w,h1,tone,f"{100*u:.0f}%",6.21)
        rect_text(ax,.977,y,.014,h1,key[d["confidence"][k]],"")
    for j,(tone,t) in enumerate(zip(["#dbdcdb",color(0),*key],["Unchanged","Changed","High confidence","Medium confidence","Low confidence"])):
        rect_text(ax,.565,.144-j*.028,.073,.025,tone,"")
        ax.text(.648,.146-j*.028,t,fontsize=6.71)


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


def vector(values,label='数据',minimum=1):
    arr=np.asarray(values,float)
    if arr.ndim!=1 or len(arr)<minimum or not np.isfinite(arr).all():
        raise ValueError(label+" 应是一维有限数值，长度至少为 "+str(minimum))
    return arr


DRAW = {
    'transferTable': draw_transferTable,
}
EXAMPLE = sample_transferTable
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
