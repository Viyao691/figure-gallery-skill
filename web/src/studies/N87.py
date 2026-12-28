"""N87 · 三角矩阵与网络子结构验证
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-021-04086-x/figures/5

python N87.py --write-example demo.json
python N87.py --data demo.json --out result --format svg pdf png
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
ID = 'N87'
SEED = 87
PALETTE = ['#1755b8', '#abaeaf', '#fa1638', '#538654']
SIZE = (10.91, 8.41)
PANELS = [
    ('a', 'lowerHalf', (0.079, 0.53, 0.327, 0.411)),
    ('b', 'edgeErrors', (0.574, 0.53, 0.403, 0.411)),
    ('c', 'booleanLattice', (0.039, 0.035, 0.943, 0.385)),
]
MARKS = [[0.018, 0.99], [0.493, 0.99], [0.018, 0.433]]
DESIGN = {'letter': 16, 'font': 11.18}


def color(i):
    return PALETTE[i % len(PALETTE)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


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


def sample_latticeStudy(rng):
    m = 6
    n = 9
    values = np.fromfunction(lambda j, k: 6 * (j - k) - 13, (n, n)) + rng.normal(0, 5, (n, n))
    means = np.array([[28, 32, 40], [25, 36, 39]])
    a = rng.poisson(10 * means, size=(34, *means.shape))
    a = a / a.sum(2)[:, :, None] * 100
    return dict(a=dict(matrix=values, xlabel='Second reflection index', ylabel='First reflection index'), b=dict(samples=a, keys=['Trained', 'Baseline'], types=['Extremal', 'Simple', 'Other'], ylabel='Percentage observed', xlabel='Edge type'), c=dict(bits=m, bit=1, labels=['All subsets', 'Edges near the origin', 'Two induced subgraphs'], legend=['Active', 'Complement']))


def draw_lowerHalf(ax,d,i):
    data=np.asarray(d["matrix"],float)
    n=len(data)
    if data.shape!=(n,n):raise ValueError("需方形矩阵")
    visible=data[np.tril_indices(n,-1)]
    norm=colors.TwoSlopeNorm(0,min(-1,visible.min()),max(1,visible.max()))
    cmap=colors.LinearSegmentedColormap.from_list("diverging",["#fe819f","#fffafd","#599bf9","#002a85"])
    field=ax.pcolormesh(np.ma.masked_where(np.triu(np.ones_like(data))>0,data),cmap=cmap,norm=norm)
    inset_bar(ax,field,[1.064,0,.061,1],10.13,"vertical")
    ax.invert_yaxis()
    ax.set(xticks=np.arange(n)+.5,yticks=np.arange(n)+.5,xticklabels=range(n),yticklabels=range(n))
    ax.tick_params(length=0)
    axis_names(ax,d,11.33)


def draw_edgeErrors(ax,d,i):
    a=np.asarray(d['samples'],float)
    means=a.mean(axis=0);se=a.std(axis=0,ddof=1)/np.sqrt(len(a))
    x=np.arange(len(d["types"]))
    if len(a)<2 or a.shape[1:]!=(2,len(x)):raise ValueError("每轮输入两组各类的观测值")
    lo=np.min(means-se);hi=np.max(means+se);gap=max(hi-lo,1)
    for j,item in enumerate(d["keys"]):
        ax.bar(x+(j-.5)*.398,means[j],color=color(j),width=.398,yerr=se[j],capsize=4.41,label=item)
    for k in x:
        z=np.max(means[:,k]+se[:,k])+.09*gap
        ax.plot(k+np.array([-.2,-.2,.2,.2]),z+np.array([0,.07,.07,0])*gap,lw=1,c=INK)
        ax.text(k,z+.103*gap,"Δ %+.1f"%(means[0,k]-means[1,k]),ha="center",fontsize=9.17)
    ax.set_xticks(x,d["types"]);ax.set_ylim(max(0,lo-.231*gap),hi+(.537 if means[:,0].max()>=hi-.19*gap else .337)*gap)
    ax.legend(loc="upper left",borderaxespad=.12,fontsize=9.64,handlelength=.97,labelspacing=.23,handletextpad=.41)
    axis_names(ax,d,11.31)


def draw_booleanLattice(ax,d,i):
    from matplotlib.collections import LineCollection
    schematic(ax)
    n=int(d["bits"]);bit=int(d["bit"])
    if not 2<=n<=8 or not 0<=bit<n:raise ValueError("请选择 2 到 8 位和有效的层分组位")
    rank=np.array([j.bit_count() for j in range(2**n)])
    p=np.zeros((len(rank),2))
    edges=[]
    for r in range(n+1):
        ids=np.where(rank==r)[0]
        width=.473*(1-.61*(abs(2*r/n-1)**2))
        p[ids,0]=.5 if len(ids)==1 else np.linspace(.5-width,.5+width,len(ids))
        p[ids,1]=.097+.863*r/n
        for j in ids:
            for k in range(n):
                if not j&(1<<k):edges.append([j,j+(1<<k)])
    e=np.array(edges,dtype=int)
    for col in range(3):
        q=ax.inset_axes([.336*col,.163,.32,.746]);schematic(q)
        base=["#b6cff3","#c8cac8","#c8cac8"][col]
        q.add_collection(LineCollection(p[e],colors=base,lw=.56,alpha=.45))
        q.scatter(*p.T,c=base,s=17,ec=PAPER,lw=.41,alpha=.83)
        for mask,tone in ([(rank<=2,color(2))] if col==1 else [((np.arange(len(p))>>bit)&1==k,c) for k,c in enumerate([color(0),color(3)])] if col==2 else []):
            active=mask[e].all(axis=1)
            q.add_collection(LineCollection(p[e[active]],colors=tone,lw=.796,alpha=.79))
            q.scatter(*p[mask].T,s=20,c=tone,lw=.52,ec=PAPER,zorder=4)
        ax.text(.159+.336*col,.081,d["labels"][col],va="center",ha="center",fontsize=10.54)
        if col<2:arrow(ax,(.275+.336*col,.082),(.375+.336*col,.082),lw=1.217)
    for j,word in enumerate(d["legend"]):
        y=.965-.077*j
        ax.plot([.887,.909],[y,y],c=color(3*j),lw=2.18)
        ax.text(.919,y,word,fontsize=8.51,va="center")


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


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


DRAW = {
    'booleanLattice': draw_booleanLattice,
    'edgeErrors': draw_edgeErrors,
    'lowerHalf': draw_lowerHalf,
}
EXAMPLE = sample_latticeStudy
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
