"""N64 · 排放与电价的多年度策略散点
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-023-40337-3/figures/2

python N64.py --write-example demo.json
python N64.py --data demo.json --out result --format svg pdf png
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
ID = 'N64'
SEED = 64
PALETTE = ['#9527a7', '#e79700', '#168c31', '#253cdc', '#252525', '#ec161b']
SIZE = (4.29, 4.55)
PANELS = [
    ('a', 'yearPolicy', (0.16, 0.152, 0.801, 0.825)),
]
MARKS = [[]]
DESIGN = {'font': 10.2}


def color(i):
    return PALETTE[i % len(PALETTE)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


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


def sample_frontier(rng):
    n = 6
    x = np.array([1.0, 0.6, 0.46, 0.19, 0.055, 0.022])
    y = np.array([1.0, 0.985, 0.973, 0.876, 0.84, 0.762])
    labels = [str(t) for t in range(2025, 2051, 5)]
    groups = ['Grid', 'Supply', 'Demand']
    xlabel, ylabel = ('Emissions / reference', 'Cost / reference')
    xx = x[:, None] + rng.uniform(-0.018, 0.022, (n, 3))
    yy = y[:, None] + rng.uniform(-0.011, 0.011, (n, 3))
    yy[2:, 2] = [0.997, 0.933, 0.94, 0.891]
    return dict(a=dict(year=labels, policy=groups, emission=xx, cost=yy, xlabel=xlabel, ylabel=ylabel, baseline=[1.0, 1.0], offsets=[[3, -15], [-7, -15], [-8, -14], [-9, 11], [6, -13], [9, 1]]))


def draw_yearPolicy(ax,d,i):
    x,y=np.asarray(d["emission"],float),np.asarray(d["cost"],float)
    if x.shape!=y.shape or x.shape!=(len(d["year"]),len(d["policy"])):
        raise ValueError("每一行对应一个年份，每一列对应一种方案")
    ax.spines[:].set_visible(True)
    ax.tick_params(labelsize=10)
    if "baseline" in d:
        ax.axvline(d["baseline"][0],lw=.67,ls=":",color="#555",zorder=0)
        ax.axhline(d["baseline"][1],lw=.67,ls=":",color="#555",zorder=0)
    markers=d.get("markers",["^","d","o","s","P","v"])
    if len(markers)<x.shape[1]:raise ValueError("点形少于方案数量")
    items=[]
    for j,year in enumerate(d["year"]):
        c=color(j)
        for k,(a,b) in enumerate(zip(x[j],y[j])):
            ax.scatter(a,b,marker=markers[k],s=94,fc=colors.to_rgba(c,.53),ec=c,lw=1.)
        dx,dy=d.get("offsets",[(0,-13)]*len(x))[j]
        items.append((year,x[j,0],y[j,0],c,(dx,dy)))
    ax.margins(x=.061,y=.083)
    handles=[Line2D([],[],mfc="white",mec="black",marker=markers[k],ms=8,lw=0) for k in range(x.shape[1])]
    ax.legend(handles,d["policy"],fontsize=9.6,loc=d.get("legend","lower right"),handletextpad=.37)
    from matplotlib.ticker import FormatStrFormatter
    for a in (ax.xaxis,ax.yaxis):a.set_major_formatter(FormatStrFormatter("%.2f"))
    axis_names(ax,d,10.5)
    point_names(ax,np.column_stack([x.ravel(),y.ravel()]),items,block=6.2,fs=9.6)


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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


def point_names(ax,xy,items,block=6,fs=8.8):
    """按排版点距试排，优先避开所有点、相邻标签和边框。"""
    from matplotlib.textpath import TextPath
    ax.get_xlim();ax.get_ylim()  # 在计算字距前刷新惰性缩放。
    scatter=np.array(ax.transData.transform(np.asarray(xy,float)))*72/ax.figure.dpi
    frame=np.array(ax.bbox.extents)*72/ax.figure.dpi
    reserved=[(x-block,y-block,x+block,y+block) for x,y in scatter]
    for name,a,b,c,prefer in items:
        x,y=ax.transData.transform((a,b))*72/ax.figure.dpi
        bounds=TextPath((0,0),str(name),size=fs).get_extents()
        w,h=max(fs*.27,bounds.width*.5)+1.7,fs*.56+1
        def cost(delta):
            u,v=x+delta[0],y+delta[1]
            box=(u-w,v-h,u+w,v+h)
            edge=sum(max(0,z) for z in (frame[0]+2-box[0],frame[1]+2-box[1],box[2]-frame[2]+2,box[3]-frame[3]+2))
            overlap=sum(max(0,min(box[2],t)-max(box[0],s))*max(0,min(box[3],q)-max(box[1],r)) for s,r,t,q in reserved)
            return 50*edge+overlap,box
        options=[prefer]
        for off in (0,5,11,17,25):
            dx,dy=w+block+off,h+block+off
            options+=[(dx,0),(-dx,0),(0,-dy),(0,dy),(dx,-dy),(-dx,dy),(dx,dy),(-dx,-dy)]
        chosen=min(options,key=lambda p:cost(p)[0])
        reserved.append(cost(chosen)[1])
        ax.annotate(str(name),(a,b),xytext=chosen,textcoords="offset points",ha="center",va="center",color=c,fontsize=fs)


DRAW = {
    'yearPolicy': draw_yearPolicy,
}
EXAMPLE = sample_frontier
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
