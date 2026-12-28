"""N43 · 风电与气旋的并列预测检验
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-024-08252-9/figures/4

python N43.py --write-example demo.json
python N43.py --data demo.json --out result --format svg pdf png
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
ID = 'N43'
SEED = 43
PALETTE = ['#161616', '#1115ff']
SIZE = (11.38, 3.15)
PANELS = [
    ('a', 'poolComparison', (0.064, 0.262, 0.247, 0.652)),
    ('b', 'errorSteps', (0.386, 0.262, 0.22, 0.652)),
    ('c', 'riskCurves', (0.695, 0.262, 0.244, 0.652)),
]
MARKS = [[0.006, 0.99], [0.326, 0.99], [0.632, 0.99]]
DESIGN = {'font': 8.73}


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


def draw_series(ax,d,i):
    for k,s in enumerate(d["series"]):
        x=vector(s.get("x",d.get("x")))
        y=vector(s["y"])
        tone=s.get('color',color(s.get('key',k)))
        if len(x)!=len(y):raise ValueError("横纵坐标数量不同")
        if 'low' in s:
            lo=vector(s["low"]);hi=vector(s["high"])
            if not len(lo)==len(x)==len(hi) or np.any(lo>hi):raise ValueError('区间端点与横坐标不一致')
            ax.fill_between(x,lo,hi,color=tone,alpha=s.get("fill",.214),lw=0,zorder=s.get("z",2)-.5)
        ax.plot(x,y,c=tone,label=s.get('name'),lw=s.get('width',1.16),ls=s.get('ls','-'),marker=s.get('marker'),
                ms=s.get("ms",3.1),mec=s.get('mec',tone),mfc=s.get('mfc',tone),mew=s.get('mew',.48),
                alpha=s.get("alpha",1),zorder=s.get("z",2),drawstyle=s.get("draw","default"))
    ax.margins(x=d.get("padx",.022))
    axis_names(ax,d,d.get("size",8.39))
    if "legend" in d:ax.legend(**d["legend"])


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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


def sample_leadOptions(rng):
    a = dict(x=np.arange(0, 15, 0.5), series=[], xlabel='Lead time (days)', ylabel='Relative error', styles=['120 km', '240 km', '480 km'], title='Pool size')
    b = dict(x=np.linspace(0, 5, 31), series=[], xlabel=a['xlabel'], ylabel='Position error (km)', key=['ENS', 'Model'])
    c = dict(x=np.geomspace(0.001, 0.99, 120), series=[], xlabel='Cost / loss ratio', ylabel='Value', styles=['1 day', '3 days', '5 days'], title='Lead time')
    x = a['x']
    for k in range(3):
        a['series'].append(dict(y=-0.055 - 0.215 * np.exp(-x / 3.5) + 0.102 * np.exp(-x * 5) + 0.007 * np.cos(x * 0.58 + k) + rng.normal(0, 0.002, len(x)), key=1, ls=['-', '--', ':'][k]))
    for j in range(2):
        x = b['x']
        b['series'].append(dict(y=52 * x - 7 * j * x + 5 * np.sin(x * 1.69) + rng.normal(0, 1, len(x)), key=j, name=b['key'][j]))
        for k in range(3):
            x = c['x']
            c['series'].append(dict(y=np.clip(1 - x ** 0.28 * 1.226 - 0.219 * k - 0.064 * (1 - j), 0, 1), key=j, ls=['-', '--', ':'][k]))
    return dict(a=a, b=b, c=c, **{})


def comparison_note(ax,d):
    ax.legend([Line2D([],[],c=INK,lw=.94,ls=s) for s in ("-","--",":")],d["styles"],loc="lower right" if "Pool" in d["title"] else "upper left" if d.get("ylabel")=="Loss per month" else "upper right",
              title=d["title"],title_fontsize=7.48,fontsize=7.12,labelspacing=.38,handlelength=2.29)


def draw_poolComparison(ax,d,i):
    draw_series(ax,{**d,"title":""},i);ax.axhline(0,lw=.753,c=INK,ls="--")
    comparison_note(ax,d)


def draw_errorSteps(ax,d,i):
    draw_series(ax,d,i)
    ax.legend(loc="upper center",bbox_to_anchor=(.53,-.211),fontsize=8.69,ncols=2)


def draw_riskCurves(ax,d,i):
    ax.set_xscale("log");draw_series(ax,{**d,"title":""},i)
    if not d.get("plain"):comparison_note(ax,d)


DRAW = {
    'errorSteps': draw_errorSteps,
    'poolComparison': draw_poolComparison,
    'riskCurves': draw_riskCurves,
}
EXAMPLE = sample_leadOptions
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
