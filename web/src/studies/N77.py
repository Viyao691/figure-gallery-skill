"""N77 · 陆海对照的二维密度与边际分布
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-024-53241-1/figures/1

python N77.py --write-example demo.json
python N77.py --data demo.json --out result --format svg pdf png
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
ID = 'N77'
SEED = 77
PALETTE = ['#bd4f1e', '#d89b28', '#a2a2a2', '#397ba0', '#88b7cc', '#238d82']
SIZE = (10.12, 6.8)
PANELS = [
    ('a', 'jointDensity', (0.078, 0.344, 0.315, 0.458)),
    ('b', 'jointDensity', (0.569, 0.344, 0.315, 0.458)),
    ('c', 'coefficientPair', (0.133, 0.078, 0.339, 0.182)),
    ('d', 'coefficientPair', (0.627, 0.078, 0.339, 0.182)),
]
MARKS = [[], [], [], []]
DESIGN = {'font': 6.3}


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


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


def sample_habitats(rng):
    doc = {}
    for i in range(2):
        rows = []
        for j in range(3):
            n = [870, 1480, 2050][j]
            v = rng.normal(0, 0.43 - 0.097 * j, n)
            x = np.where(rng.uniform(size=n) < 0.53, -0.54, 0.62) + v + 0.057 * j
            y = x * (0.29 if i else -0.18) + rng.normal(0, 0.198 + 0.071 * j, n) + 0.19 * j
            rows.append(dict(name=['All', 'Protected', 'Strict'][j], x=x, y=y))
        doc['ab'[i]] = dict(series=rows, title=['Land', 'Ocean'][i], xlabel='Axis 1', ylabel='Axis 2')
        names = ['Rain', 'Temperature', 'Light', 'Food', 'Soil', 'Wind', 'Water', 'Extent', 'Season', 'Use', 'Relief', 'Zone']
        doc['cd'[i]] = dict(categories=names, values=rng.normal(0, 0.134, (2, len(names))), titles=['Axis 1', 'Axis 2'])
    return doc


def convex_loop(x,y):
    pts=sorted(set(zip(x,y)))
    def side(arr):
        out=[]
        for p in arr:
            while len(out)>1:
                a,b=out[-2:]
                if (b[0]-a[0])*(p[1]-a[1])>(b[1]-a[1])*(p[0]-a[0]):break
                out.pop()
            out.append(p)
        return out
    return np.asarray(side(pts)[:-1]+side(pts[::-1])[:-1]+pts[:1])


def draw_jointDensity(ax,d,i):
    """共享轴域的点云、凸包和边际概率密度。"""
    top=ax.inset_axes([0,1.04,1,.27])
    right=ax.inset_axes([1.032,0,.266,1])
    hues=d.get("hues",["#aaaaaa","#dca33d","#b74719"] if i==0 else ["#aaaaaa","#9ecadb","#307699"])
    rows=d["series"]
    xs=tight_limits(np.concatenate([r["x"] for r in rows]));ys=tight_limits(np.concatenate([r["y"] for r in rows]))
    handles=[]
    for j,r in enumerate(rows):
        c=hues[j%len(hues)]
        x,y=paired(r)
        ax.scatter(x,y,s=3.9,lw=0,fc=c,alpha=.58)
        if len(x)>2:
            hull=convex_loop(x,y)
            ax.plot(*hull.T,color=c,lw=.49,alpha=.64)
        xx,yy=np.linspace(*xs,166),np.linspace(*ys,166)
        dx,dy=density(x,xx),density(y,yy)
        top.fill_between(xx,dx,color=c,alpha=.35,lw=0)
        right.fill_betweenx(yy,dy,color=c,alpha=.35,lw=0)
        top.plot(xx,dx,color=c,lw=.69);right.plot(dy,yy,color=c,lw=.69)
        handles.append(patches.Patch(fc=colors.to_rgba(c,.38),ec=c,lw=.61,label=r["name"]))
    ax.set(xlim=xs,ylim=ys)
    top.set_xlim(xs);right.set_ylim(ys)
    top.set_title(d['title'],fontsize=9.7,pad=4)
    top.tick_params(labelbottom=False)
    right.tick_params(labelleft=False)
    right.xaxis.set_major_locator(MaxNLocator(3))
    top.yaxis.set_major_locator(MaxNLocator(3))
    top.set_ylabel('Density',fontsize=6.6);right.set_xlabel("Density",fontsize=6.6)
    for a in (ax,top,right):
        a.spines[:].set_visible(True)
        a.spines[:].set_color("#c6c6c6");a.spines[:].set_linewidth(.56)
        a.grid(color="#e3e3e3",ls=":",lw=.51)
        a.tick_params(labelsize=5.9,length=0)
    ax.set_xlabel(d['xlabel'],fontsize=7.8);ax.set_ylabel(d['ylabel'],fontsize=7.8)
    top.legend(handles=handles,loc="center left",bbox_to_anchor=(1.01,.5),fontsize=6.1,handlelength=1.1,handletextpad=.45,borderpad=.1)


def draw_coefficientPair(ax,d,i):
    ax.set_axis_off()
    names=d["categories"]
    vals=np.asarray(d["values"],float)
    if vals.shape!=(2,len(names)):raise ValueError("系数表需与分类行配对")
    for j,t in enumerate(d['titles']):
        a=ax.inset_axes([j*.517,0,.486,1])
        a.barh(np.arange(len(names)),vals[j],color=np.where(vals[j]>=0,'#ea7352','#299888'),height=.67)
        a.axvline(0,c="#555",ls="--",lw=.41)
        a.set_yticks(range(len(names)),names if not j else [])
        a.set_ylim(len(names)-.5,-.5)
        a.set_title(t,fontsize=6.8,pad=2)
        a.spines[:].set_visible(False)
        a.tick_params(labelsize=5.7,length=0,pad=2)
        a.xaxis.set_major_locator(MaxNLocator(4))
        a.grid(axis='x',lw=.45,color="#ddd",ls=":")
        a.set_axisbelow(True)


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


DRAW = {
    'coefficientPair': draw_coefficientPair,
    'jointDensity': draw_jointDensity,
}
EXAMPLE = sample_habitats
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
