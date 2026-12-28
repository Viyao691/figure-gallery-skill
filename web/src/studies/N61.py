"""N61 · 带边际箱线图的分组散点
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-018-07992-3/figures/1

python N61.py --write-example demo.json
python N61.py --data demo.json --out result --format svg pdf png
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
ID = 'N61'
SEED = 61
PALETTE = ['#009E73', '#56B4E9', '#E69F00', '#735000']
SIZE = (7.45, 3.65)
PANELS = [
    ('a', 'topBox', (0.113, 0.191, 0.335, 0.573)),
    ('b', 'topBox', (0.561, 0.191, 0.334, 0.573)),
]
MARKS = [[0.003, 0.995], [0.456, 0.995]]
DESIGN = {'font': 8.6, 'letter': 12.4}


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


def sample_margins(rng):
    a, b = ([], [])
    for j, name in enumerate(['US', 'Europe', 'China']):
        n = [121, 83, 36][j]
        x = np.clip(rng.normal([-0.6, -0.94, -1][j], [2.1, 1.65, 0.81][j], n), -4, 3)
        y = rng.normal([3.61, 3.49, 3.75][j], [0.17, 0.32, 0.161][j], n)
        a.append(dict(name=name, x=x, y=y))
        keep = rng.uniform(size=n) < [0.38, 0.56, 0.9][j]
        second = np.maximum(-1.25, (y[keep] - 3.45) * 2 + rng.normal([-0.74, 0.17, 0.25][j], [0.87, 0.36, 0.41][j], keep.sum()))
        b.append(dict(name=name, x=second, y=y[keep]))
    x1, x2, ytitle = ('Predictor 1 (log10)', 'Predictor 2 (log10)', 'Response (log10)')
    lim = tight_limits(np.concatenate([s['y'] for s in a]), 0.08)
    doc = dict(a=dict(series=a, xlabel=x1, ylabel=ytitle, ylim=lim), b=dict(series=b, xlabel=x2, ylim=lim, margin_source='a', side=True))
    return doc


def draw_topBox(ax,d,i):
    """主轴与边际同域。margin_y 可传另一份完整样本，按组名和顺序对齐。"""
    rows=d['series']
    n=len(rows)
    if n<1 or len({r['name'] for r in rows})!=n:
        raise ValueError('分组名应当唯一且非空')
    top=ax.inset_axes([0,1.012,1,.371])
    side=ax.inset_axes([1.024,0,.27,1]) if d.get('side') else None
    ax.spines[:].set_visible(True)
    ax.tick_params(labelsize=d.get('font',8.6),length=3.4)
    ax.xaxis.set_major_locator(MaxNLocator(7))
    ax.yaxis.set_major_locator(MaxNLocator(5))
    for j,r in enumerate(rows):
        x,y=paired(r)
        c=r.get("color",color(j))
        ax.scatter(x,y,s=d.get("area",47),fc=c,ec=INK,lw=.54)
        other=(d["margin_y"][j] if "margin_y" in d else y)
        for a,v,o in [(top,x,"horizontal"),(side,other,"vertical")]:
            if a is None:continue
            a.boxplot(vector(v),positions=[n-j],orientation=o,manage_ticks=False,widths=.74,patch_artist=True,
                      boxprops=dict(facecolor=c,lw=.91),medianprops=dict(color='black',lw=1.33),
                      whiskerprops=dict(ls='--',lw=.7),capprops=dict(lw=.9),
                      flierprops=dict(ms=3.1,markeredgewidth=.67))
    axis_names(ax,d,8.9)
    top.set_yticks(range(n,0,-1),[r['name'] for r in rows])
    top.set(xlim=ax.get_xlim(),ylim=(.5,n+.5))
    top.tick_params(axis='x',bottom=False,labelbottom=False)
    top.tick_params(axis='y',labelsize=8.3,pad=2,length=3.2)
    top.spines[:].set_visible(False)
    if side is not None:
        side.set_xticks(range(n,0,-1),[r['name'] for r in rows],rotation=90)
        side.set(xlim=(.5,n+.5),ylim=ax.get_ylim())
        side.tick_params(axis='y',left=False,labelleft=False)
        side.tick_params(axis='x',labelsize=7.8,pad=1.5,length=2.4)
        side.spines[:].set_visible(False)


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
    if source:=d.get("margin_source"):
        if source not in spec or "series" not in spec[source]:
            raise ValueError("分组边际来源不存在")
        base=spec[source]["series"]
        if [s["name"] for s in base]!=[s["name"] for s in d["series"]]:
            raise ValueError("共享边际的分组名称或顺序不一致")
        d["margin_y"]=[s["y"] for s in base]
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


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


DRAW = {
    'topBox': draw_topBox,
}
EXAMPLE = sample_margins
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
