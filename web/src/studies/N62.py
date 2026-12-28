"""N62 · 分组拟合线与点形双编码
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-018-07992-3/figures/2

python N62.py --write-example demo.json
python N62.py --data demo.json --out result --format svg pdf png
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
ID = 'N62'
SEED = 62
PALETTE = ['#e69f00', '#56b4e9', '#009e73', '#efd936', '#0072b2', '#d55e00']
SIZE = (7.4, 5.03)
PANELS = [
    ('a', 'logFit', (0.127, 0.136, 0.607, 0.82)),
]
MARKS = [[]]
DESIGN = {'font': 9}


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


def sample_logGroups(rng):
    groups = []
    for j, label in enumerate(['Site A', 'Site B', 'Site C', 'Site D', 'Site E', 'Site F']):
        l, h = [(-4.45, -0.7), (-4.0, -3.05), (-2.3, 0.95), (-2.5, -1.1), (-2.35, 0.99), (-3.36, 0.23)][j]
        x = rng.uniform(l, h, 10 if j != 2 else 14)
        y = [0.62, -0.76, 0.93, 0.77, 0.56, 0.34][j] * x + [3.52, 1.66, 3.13, 2.42, 3.83, 2.21][j] + rng.normal(0, [0.2, 0.11, 0.56, 0.18, 0.23, 0.23][j], len(x))
        groups.append(dict(name=label, x=10 ** x, y=10 ** y, flag=(x < (-3.25 if j in (0, 1) else -3.4)).tolist()))
    xlab, ylab = ('Predictor (normalized)', 'Response (normalized)')
    return dict(a=dict(series=groups, xlabel=xlab, ylabel=ylab, status=['Measured', 'Flagged'], key_title='Observation', group_title='Group', critical=1.96))


def mean_fit(x,y,critical,degree=1):
    """多项式最小二乘，返回同方差假设下拟合均值的标准误差带。临界值由调用方给出。"""
    if len(x)<degree+2 or np.unique(x).size<=degree or not np.isfinite(critical) or critical<0:
        raise ValueError('数据不足以拟合或区间临界值无效')
    t=np.linspace(x.min(),x.max(),140)
    X=np.vander(x,degree+1)
    Y=np.vander(t,degree+1)
    coef,_,rank,_=np.linalg.lstsq(X,y,rcond=None)
    if rank<degree+1:raise ValueError('拟合自变量秩不足')
    pred=Y@coef
    sigma=np.linalg.norm(y-X@coef)/np.sqrt(len(y)-degree-1)
    length=critical*sigma*np.linalg.norm(Y @ np.linalg.pinv(X),axis=1)
    return t,pred,length


def draw_logFit(ax,d,i):
    """在对数坐标上拟合，带宽取输入临界值乘拟合均值标准误。"""
    marks=("o","^")
    handles=[]
    for j,row in enumerate(d["series"]):
        x,y=paired(row)
        if np.any(x<=0) or np.any(y<=0):raise ValueError("对数轴只接受正值")
        c=row.get("color",color(j))
        flags=np.asarray(row["flag"])
        if flags.shape!=x.shape or not np.isin(flags,[0,1]).all():raise ValueError("每个点需要一个二元标记")
        t,fit,delta=mean_fit(np.log10(x),np.log10(y),d["critical"])
        ax.fill_between(10**t,10**(fit-delta),10**(fit+delta),color="#969696",alpha=.29,lw=0,zorder=1)
        ax.plot(10**t,10**fit,lw=1.35,color=c,zorder=3)
        for k,m in enumerate(marks):
            use=flags==k
            ax.scatter(x[use],y[use],marker=m,s=49 if k==0 else 65,fc=c,lw=.37,ec="white",zorder=4)
        handles.append(Line2D([],[],color=c,marker="o",ms=6.8,lw=1.2,label=row["name"]))
    ax.set(xscale="log",yscale="log")
    ax.minorticks_off()
    from matplotlib.ticker import LogLocator,LogFormatterSciNotation
    for a in [ax.xaxis,ax.yaxis]:
        a.set_major_locator(LogLocator(numticks=5))
        a.set_major_formatter(LogFormatterSciNotation())
    ax.margins(.05,.09)
    a=ax.legend([Line2D([],[],marker=m,ms=7,lw=0,color=INK) for m in marks],d["status"],title=d["key_title"],
                loc="lower left",bbox_to_anchor=(1.005,.586),fontsize=8.7,title_fontsize=9.1,alignment="left",
                handlelength=.86,handletextpad=.45)
    ax.add_artist(a)
    ax.legend(handles=handles,title=d["group_title"],loc="upper left",bbox_to_anchor=(1.005,.60),
              fontsize=8.7,title_fontsize=9.1,alignment="left",handlelength=1.06,labelspacing=.32,handletextpad=.4)
    axis_names(ax,d,10.2)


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


DRAW = {
    'logFit': draw_logFit,
}
EXAMPLE = sample_logGroups
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
