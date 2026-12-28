"""S57 · 信息暴露与意见分布对读
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC12175900/figure/F5/

python S57.py --write-example demo.json
python S57.py --data demo.json --out result --format svg pdf png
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
ID = 'S57'
SEED = 1057
PALETTE = ['#75d6ed', '#ffcd42', '#fd55aa', '#418985']
SIZE = (12.87, 5.15)
PANELS = [
    ('a', 'strategyLegend', (0.081, 0.183, 0.276, 0.661)),
    ('b', 'policyExposure', (0.414, 0.174, 0.119, 0.642)),
    ('c', 'policyExposure', (0.563, 0.174, 0.119, 0.642)),
    ('d', 'policyExposure', (0.713, 0.174, 0.119, 0.642)),
    ('e', 'policyExposure', (0.858, 0.174, 0.119, 0.642)),
]
MARKS = [[0.011, 0.991], [0.371, 0.951], [0.526, 0.951], [0.675, 0.951], [0.821, 0.951]]
DESIGN = {'letter': 14.51, 'font': 9.12}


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


def paired(s):
    x=vector(s['x'],'横坐标')
    y=vector(s['y'],'纵坐标')
    if len(x)!=len(y):
        raise ValueError('横坐标和纵坐标长度不同')
    return x,y


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


def sample_exposure(rng):
    sides = ['Left', 'Right']
    doc = dict(a=dict(left=[[0.214, 0.918], [0.048, 0.946], [0.303, 0.806], [0.247, 0.552]], right=[[0.943, 0.941], [0.933, 0.083], [0.507, 0.113], [0.126, 0.112]], names=sides, xlabel='Opinion (x)', ylabel='Credibility (c)'))
    for j, k in enumerate('bcde'):
        n = 6530
        side = rng.choice([-1, 1], n, p=[0.56, 0.44])
        x = np.clip(side * rng.beta(0.974, 0.668, n) + rng.normal(0, 0.032, n), -1.04, 1.04)
        x = x * (0.92 - 0.027 * j) + [0, 0, -0.141, 0.077][j]
        mu = np.where(x < 0, 0.87 - 0.351 * (x + 0.63) ** 2, [0.112, 0.717, 1.166, 1.416][j])
        mu = mu + np.where(x < 0, -0.21 * (x + 0.639), 0.03) if j else 0.34 - 0.468 * x + 0.139 * x * x
        if j == 1:
            mu = 0.379 + 0.867 * x * x
        if j >= 2:
            mu = 0.805 + 0.139 * j * x + 0.034 * j * np.cos(x * 3.45) + 0.235 * (j - 2)
        y = mu + rng.normal(0, 0.079 + 0.191 * (1 - abs(x)), n)
        y = np.clip(y, 0.013, 1.61)
        doc[k] = dict(x=x, y=y, head=[sides[1] + ' · ' + ['Factual', 'Equilibrium', 'Mixed', 'Alternative'][j], sides[0] + ' · Baseline'], xlabel='x', ylabel='Exposure')
    return doc


def draw_strategyLegend(ax,d,i):
    ax.spines[:].set_visible(True)
    ax.set(xlim=(-1.134,1.134),ylim=(-.145,1.153),xticks=[-1,0,1],yticks=[0,1])
    for j in [-.55,0,.55]:ax.axvline(j,c="#c6c6c6",ls=(0,(6,3)),lw=.991)
    for j in [.19,.531,.835]:ax.axhline(j,c="#c6c6c6",ls=(0,(6,3)),lw=.991)
    for k,name in enumerate(d["names"]):
        c=["#1110ef","#ef0e13"][k]
        ax.annotate("",(.503*k,1.036),xytext=(.5+.5*k,1.036),xycoords="axes fraction",arrowprops=dict(arrowstyle="<->",lw=1.97,color=c))
        ax.text(.242+.51*k,1.076,name,transform=ax.transAxes,color=c,ha="center",fontsize=10.53)
        for j,row in enumerate(d["right" if k else "left"]):ax.plot([.1,.973] if k else [-.974,-.108],row,c=color(j),lw=5.273,alpha=.986)
    axis_names(ax,d,10.49)


def draw_policyExposure(ax,d,i):
    schematic(ax)
    from matplotlib import colormaps
    x,y=paired(d)
    q=subpanel(ax,[0,.023,1,.52],8.55,True)
    top=subpanel(ax,[0,.601,1,.378],8.46)
    bins=np.linspace(-1.18,1.18,39)
    n,edges=np.histogram(x,bins)
    top.stairs(n,edges,baseline=0,fill=True,fc=blend(color(i-1),PAPER,.51),ec=color(i-1),lw=.815)
    top.set(yticks=[],xticks=[],xlim=[bins[0],bins[-1]])
    top.spines["left"].set_visible(False)
    for k,tag in enumerate(d["head"]):
        ax.text(.5,1.102-.072*k,tag,ha="center",color=["#ef211a","#1d1be7"][k],fontsize=8.95)
    q.scatter(x,y,c=x,cmap="seismic",vmin=-1,vmax=1,s=2,lw=0,alpha=.174)
    for j,mask in enumerate([x<0,x>=0]):
        if mask.any():q.scatter(x[mask].mean(),y[mask].mean(),s=56,marker="*",c=["#3bdce2","#8d0b09"][j],lw=.36,ec=INK)
    q.set(ylim=(0,1.659),xlim=[bins[0],bins[-1]],xticks=[-1,0,1],yticks=[0,.5,1,1.5])
    if i!=1:q.set_yticklabels([])
    if i==4:
        q.yaxis.set_label_position("right");q.set_ylabel(d["ylabel"],fontsize=9.42,labelpad=8.1)
    q.set_xlabel(d["xlabel"],labelpad=1.32)


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'policyExposure': draw_policyExposure,
    'strategyLegend': draw_strategyLegend,
}
EXAMPLE = sample_exposure
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
