"""N206 · 主要作物的经济影响与响应曲线
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09085-w/figures/3

python N206.py --write-example demo.json
python N206.py --data demo.json --out result --format svg pdf png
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
ID = 'N206'
SEED = 206
PALETTE = ['#214989', '#DD2D1A', '#F98A64', '#A65BB7']
SIZE = (12.01, 5.57)
PANELS = [
    ('a', 'cropEffects', (0.047, 0.123, 0.934, 0.797)),
]
MARKS = [[]]
DESIGN = {'font': 7.64}


def color(i):
    return PALETTE[i % len(PALETTE)]


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def density(values, xs):
    y = np.asarray(values, float)
    spread = np.std(y)
    h = max(spread * len(y) ** (-.2), np.ptp(xs) / 100, 1e-9)
    counts, edges = np.histogram(y, bins=min(len(y), 250), density=False)
    centres = (edges[:-1] + edges[1:]) / 2
    return np.exp(-.5 * ((xs[:, None] - centres) / h) ** 2) @ counts / (len(y) * h * np.sqrt(2*np.pi))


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


def sample_effectsCombo(rng):
    times = np.arange(2010, 2101, 2)
    x = np.linspace(0, 1, len(times))
    g = []
    for j in range(6):
        g.append(-x ** 1.49 * (0.05 + j * 0.126) + rng.normal(0, 0.011, len(x)))
    n = 6617
    ids = rng.choice(7, n, p=[0.206, 0.17, 0.13, 0.15, 0.15, 0.11, 0.084])
    u = rng.normal(np.array([0.209, 1.11, 2.11, 2.8, 3.42, 4.6, 6.3])[ids], 0.194 + 0.249 * (ids > 3))
    h = rng.integers(0, 2, len(u))
    y = -2.97 * u + (h - 0.5) * 4 + rng.normal(0, 6 + 1.24 * u, n)
    return dict(a=dict(time=times, groups=g, labels=['Maize', 'Rice', 'Soy', 'Wheat', 'Sorghum', 'Rye'], distributions=[rng.normal(np.array(g)[:, -1], 0.177, (63, 6)) for j in range(2)], boxes=[rng.normal(np.linspace(-0.261, 0.22, 8) ** 2, 0.034, (55, 8)), rng.normal(np.cos(np.linspace(-2.1, 1.42, 8)), 0.211, (67, 8))], x=u, y=y, kind=h, groupnames=['Group I', 'Group II'], xunit='Temperature change (°C)'))


def draw_cropEffects(ax,d,i):
    schematic(ax)
    a=subpanel(ax,[0,.179,.146,.797],6.62)
    for k,g in enumerate(d["groups"]):a.plot(d["time"],g,lw=.87,c=color(k),label=d["labels"][k])
    a.set_ylabel("Change",fontsize=7.71);a.legend(loc="lower left",fontsize=6.18,handlelength=1.38)
    b=subpanel(ax,[.161,.179,.156,.797],6.46);b.set_ylim(*tight_limits(np.vstack(d["distributions"]),.087))
    for j,v in enumerate(d["distributions"]):
        arrays=np.array(v)
        for k,p in enumerate(arrays.T):
            lo,mid,hi=np.quantile(p,[.1,.5,.9]);x=j+(k-2.5)*.071
            b.plot([x,x],[lo,hi],lw=1.51,c=color(k))
            b.scatter(x,mid,s=8.4,c=INK,lw=0)
    b.set_xticks([0,1],d["groupnames"]);b.yaxis.tick_right();b.spines['left'].set_visible(False)
    b.set_xlabel("End period",fontsize=7.21)
    for k,z in enumerate(d["boxes"]):
        q=subpanel(ax,[.391,.661-.456*k,.166,.316],6.73)
        q.boxplot(np.asarray(z),widths=.719,patch_artist=True,showfliers=False,boxprops=dict(fc=color(0),lw=.65),medianprops=dict(color="#fdfdfd",lw=.71))
        q.set_xlabel(["Temperature","Income"][k],fontsize=7.17,labelpad=1.46)
    q=subpanel(ax,[.631,.21,.252,.759],6.54);x,y=paired(d)
    q.patch.set_facecolor("#fcfcfc")
    a=subpanel(ax,[.631,.031,.252,.159],6.44)
    b=subpanel(ax,[.919,.21,.066,.759],6.17)
    u=np.linspace(*tight_limits(x),181);v=np.linspace(*tight_limits(y),162)
    for k,c in enumerate(["#146291","#fa5436"]):
        idx=np.asarray(d["kind"])==k
        q.scatter(x[idx],y[idx],s=3.4,color=c,alpha=.27,lw=0)
        a.plot(u,density(x[idx],u),lw=.914,c=c)
        b.plot(density(y[idx],v),v,lw=.918,c=c)
    t,p,e=mean_fit(x,y,1.96);q.plot(t,p,c=INK,lw=.878)
    q.set_xticks([]);q.set_xlim(u.min(),u.max());q.set_ylim(v.min(),v.max())
    a.set_xlim(q.get_xlim());a.set_yticks([]);b.set_ylim(q.get_ylim());b.set_xticks([]);b.set_yticks([])
    a.set_xlabel(d["xunit"],fontsize=7.41)
    for p0 in np.quantile(y,[.05,.25,.75,.95]):
        q.axhline(p0,c="#777777",ls="--",lw=.45)
    for u,v,s in [(0,1.026,"a"),(.366,1.026,"b"),(.366,.511,"c"),(.606,1.026,"d")]:ax.text(u,v,s,fontsize=9.36,weight="bold")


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


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'cropEffects': draw_cropEffects,
}
EXAMPLE = sample_effectsCombo
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
