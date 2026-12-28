"""N144 · 土壤食物网效应量的森林图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10455-1/figures/3

python N144.py --write-example demo.json
python N144.py --data demo.json --out result --format svg pdf png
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
ID = 'N144'
SEED = 144
PALETTE = ['#00ac53', '#df550b', '#eaba22', '#846ca2', '#187c77']
SIZE = (9.2, 7.35)
PANELS = [
    ('a', 'overlaid', (0.201, 0.547, 0.377, 0.315)),
    ('b', 'overlaid', (0.597, 0.547, 0.379, 0.315)),
    ('c', 'overlaid', (0.201, 0.132, 0.377, 0.344)),
    ('d', 'overlaid', (0.597, 0.132, 0.379, 0.344)),
]
MARKS = [[0.546, 0.859], [0.941, 0.859], [0.546, 0.471], [0.941, 0.471]]
DESIGN = {'font': 7.35}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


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


def sample_modelEffects(rng):
    doc = {}
    names = ['Growth', 'Foraging', 'Harvest', 'Biomass', 'Production', 'Water', 'Soil', 'Leaf', 'Carbon', 'Drainage', 'Shift', 'Total']
    for i, key in enumerate('abcd'):
        series = []
        for j, name in enumerate(['Diversity', 'Function', 'Composition', 'Region', 'Location']):
            if i == 0 and j > 0 or (i == 2 and j == 4):
                continue
            if i % 2:
                samples = [rng.beta(0.82 + j * 0.56, 3.2, 39) * 100 for _ in names]
            else:
                samples = [rng.normal(0.09 * j + 0.04 * i, 0.26, 53) for _ in names]
            samples = np.asarray(samples)
            offset = rng.uniform(-0.13, 0.14, len(names)) * (75 if i % 2 else 1)
            series.append(dict(name=name, value=samples.mean(axis=1) + offset, spread=np.std(samples, axis=1, ddof=1) / np.sqrt(samples.shape[1]) * 1.96))
        doc[key] = dict(series=series, categories=names, xlabel=['Effect estimate', 'Variance share (%)'][i % 2] if i >= 2 else '', ylabel=['Two predictors', 'Five predictors'][i // 2] if i % 2 == 0 else '', neutral=None if i % 2 else [-0.15, 0.15])
    return doc


def draw_overlaid(ax,d,i):
    names=d["categories"];n=len(names)
    if d.get("neutral"):
        ax.axvspan(*d["neutral"],fc='#e9e9e9',lw=0)
        ax.axvline(0,c="#666",lw=.58)
    for j,row in enumerate(d["series"]):
        v=vector(row["value"]);e=vector(row["spread"])
        if len(v)!=len(e) or len(v)!=n or np.min(e)<0:raise ValueError('估计值与非负误差须逐项对应')
        y=np.arange(n)+.13*(j-(len(d["series"])-1)/2)
        ax.hlines(y,v-e,v+e,color=blend(color(j),PAPER,.25),lw=.88)
        ax.scatter(v,y,s=21,ec=INK,lw=.68,c=color(j),label=row["name"],zorder=3)
    ax.set_ylim(n-.45,-.7)
    ax.set_yticks(np.arange(n),names if i%2==0 else [])
    ax.spines[:].set_visible(True)
    ax.spines[:].set_color('#969696')
    ax.grid(axis='y',ls=':',color='#ccc',lw=.59)
    for j,t in enumerate(ax.get_yticklabels()):t.set_color(["#ad2218","#05877f",INK][j%3])
    ax.tick_params(axis="y",length=0,labelsize=8.2)
    if i==1:
        ax.legend(loc="lower right",bbox_to_anchor=(1.018,1.011),fontsize=7.9,ncol=3,handletextpad=.32,columnspacing=.72)
    axis_names(ax,d,7.9)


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


DRAW = {
    'overlaid': draw_overlaid,
}
EXAMPLE = sample_modelEffects
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
