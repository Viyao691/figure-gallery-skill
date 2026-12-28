"""N67 · 动物剪影中的类别占比矩阵
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-024-07498-7/figures/4

python N67.py --write-example demo.json
python N67.py --data demo.json --out result --format svg pdf png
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
ID = 'N67'
SEED = 67
PALETTE = ['#E61A1C', '#377FB7', '#C8D6ED', '#EEAEAE']
SIZE = (8.65, 6.41)
PANELS = [
    ('a', 'cutoutTable', (0.043, 0.05, 0.927, 0.925)),
]
MARKS = [[]]
DESIGN = {'font': 8.4}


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


def sample_cutouts(rng):
    n = 6
    total = rng.integers(39, 480, (5, n))
    counts = rng.binomial(total, rng.beta(1, 11, (5, n)))
    counts[0, 4] = int(0.812 * total[0, 4])
    counts[2, 4] = int(0.423 * total[2, 4])
    total[3, [0, 4, 5]] = 0
    counts[3, [0, 4, 5]] = 0
    total[0, 3] = 0
    counts[0, 3] = 0
    return dict(a=dict(counts=counts, total=total, taxa=['Amphibians', 'Birds', 'Mammals', 'Flowers', 'Conifers'], categories=['Habitat loss', 'Trade', 'Climate'][:n // 2], groups=['With action', 'No action'], legend=['At risk', 'Other']))


def icon_paths():
    return [
      [[0,1],[.14,.37],[.78,.04],[1.8,0],[1.25,.26],[1.93,.37],[1.72,.66],[2,.76],[2.25,.42],[2.06,.11],[2.62,.18],[2.45,.46],[2.01,.94],[2.59,1.19],[3.03,1.29],[2.92,1.71],[2.49,1.87],[2.32,2.14],[2.03,2.17],[1.79,1.97],[1.53,1.95],[.79,1.72],[.33,1.45]],
      [[0,0],[1.04,1.22],[1.46,1.6],[1.94,1.76],[2.07,2.02],[2.31,2.15],[2.56,2.06],[2.65,1.9],[3.03,1.81],[2.64,1.7],[2.6,1.34],[2.3,1.02],[1.87,.79],[2.06,.31],[2.33,.273],[2.03,.18],[1.87,.23],[1.78,.73],[1.58,.73],[1.65,.22],[1.9,.14],[1.57,.086],[1.45,.65],[1.1,.65],[.42,0],[.42,.16]],
      [[0,.73],[.28,1.13],[1.26,1.19],[1.75,1.31],[2.13,1.8],[2.35,2.04],[2.34,2.36],[2.52,2.13],[2.72,2.38],[2.71,2.07],[3.09,1.81],[2.92,1.59],[2.64,1.59],[2.47,1.14],[2.19,.88],[2.14,0],[1.95,.01],[1.92,.69],[1.76,.72],[1.62,.13],[1.42,.12],[1.53,.77],[.72,.85],[.68,.01],[.49,.01],[.42,.62],[.26,.4],[.25,.03],[.07,.03],[.14,.69],[-.16,.47],[-.56,.15],[-.44,.53]],
      [[0,1.1],[.53,.91],[1.19,.32],[.59,1.22],[.52,1.86],[1,1.67],[1.54,.48],[1.35,1.69],[1.68,2.18],[1.98,1.74],[1.79,.44],[2.4,1.5],[2.87,1.85],[2.85,1.25],[2.12,.34],[2.98,.91],[3.48,1.13],[3.11,.5],[2.38,.13],[1.69,0],[.83,.09],[.31,.43]],
      [[0,.46],[.72,1.33],[.22,1.13],[.87,1.96],[.46,1.86],[1.09,2.86],[1.8,1.84],[1.31,1.99],[2.02,1.11],[1.58,1.37],[2.34,.46],[1.29,.71],[1.3,0],[1.05,0],[1.05,.7]]]


def filled_outline(ax,vertices,fraction,x,y,w,h,first,second):
    """面积切分。将轮廓与半平面相交后用鞋带公式求面积，二分寻找所需切线。"""
    if not 0<=fraction<=1:raise ValueError("比率越界")
    a=np.asarray(vertices,float)
    a=(a-a.min(0))/np.ptp(a,axis=0)
    def area(v):
        if len(v)<3:return 0
        p,q=np.asarray(v).T
        return abs(p @ np.roll(q,1)-q @ np.roll(p,1))/2
    target=area(a)*fraction
    def under(t):
        points=[]
        for u,v in zip(np.roll(a,1,axis=0),a):
            if (u[1]<=t)!=(v[1]<=t):points.append(u+(v-u)*(t-u[1])/(v[1]-u[1]))
            if v[1]<=t:points.append(v)
        return area(points)
    lo,hi=0.,1.
    for j in range(20):
        mid=(lo+hi)*.5
        if under(mid)<target:lo=mid
        else:hi=mid
    p=a*[w,h]+[x-w/2,y]
    shape=patches.Polygon(p,fc=second,ec="none");ax.add_patch(shape)
    s=patches.Rectangle((x-w/2,y),w,h*hi,fc=first,ec="none")
    ax.add_patch(s);s.set_clip_path(shape)
    ax.add_patch(patches.Polygon(p,fc="none",ec="#222224",lw=.503,zorder=4))


def draw_cutoutTable(ax,d,i):
    schematic(ax)
    counts=np.asarray(d["counts"]);totals=np.asarray(d["total"])
    m,n=counts.shape
    if counts.shape!=totals.shape or (counts<0).any() or (counts>totals).any() or m!=len(d["taxa"]) or n!=2*len(d["categories"]):
        raise ValueError("计数不能超过总数。每一组应有两列并与名称数对应")
    w=.952/n;h=.823/m
    paths=d.get('outlines',icon_paths())
    for j,name in enumerate(d['categories']):
        left=.043+2*j*w
        ax.text(left,.977,chr(97+j),weight="bold",fontsize=11.56)
        ax.text(left+w,.991,name,ha="center",weight="bold",fontsize=9.87)
        for c in (0,1):
            ax.text(left+(c+.5)*w,.938,d["groups"][c],ha="center",fontsize=8.51)
            ax.plot([left+.015+w*c,left-.015+w*(c+1)],[.924]*2,c=blend(color(1-c),PAPER,.51),lw=2.21)
    for r,name in enumerate(d["taxa"]):
        y=.915-h*(r+1)
        ax.text(.013,y+h/2,name,rotation=90,fontsize=8.1,ha="center",va="center")
        for c in range(n):
            if totals[r,c]==0:continue
            f=counts[r,c]/totals[r,c];x=.043+w*(c+.5)
            filled_outline(ax,paths[r],f,x,y+.282*h,min(w*.64,[.078,.089,.095,.098,.067][r]),h*(.69 if r==4 else .526),color(1),color(0))
            ax.text(x,y+.081*h,f"{counts[r,c]:.0f}/{totals[r,c]:.0f}  ({100*f:.0f}%)",ha="center",fontsize=7.31)
    for j,text in enumerate(d["legend"]):
        x=.351+.193*j
        ax.add_patch(patches.Rectangle((x,.012),.017,.021,fc=color(1-j)))
        ax.text(x+.025,.011,text,fontsize=8.52)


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
    'cutoutTable': draw_cutoutTable,
}
EXAMPLE = sample_cutouts
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
