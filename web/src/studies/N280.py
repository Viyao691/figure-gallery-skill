"""N280 · 预测时效的分组技能评分
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-11126-x/figures/3

python N280.py --write-example demo.json
python N280.py --data demo.json --out result --format svg pdf png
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
ID = 'N280'
SEED = 280
PALETTE = ['#FDA601', '#87A96C', '#80DEEA', '#DDA0DC']
SIZE = (9.28, 6.98)
PANELS = [
    ('a', 'weekBars', (0.088, 0.616, 0.883, 0.321)),
    ('b', 'weekBars', (0.088, 0.134, 0.883, 0.346)),
]
MARKS = [[0.013, 0.96], [0.013, 0.52]]
DESIGN = {'font': 8.38}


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


def sample_weeks(rng):
    doc = {}
    for j, key in enumerate('ab'):
        values = np.array([[0.035, 0.067], [0.014, 0.047], [0.014, 0.049], [0, 0.043], [0.092, 0.108], [0.03, 0.074]]) if not j else np.array([[-0.075, 0.157, 0.15, 0.186], [-0.11, 0.148, 0.15, 0.161], [0.036, 0.018, 0.046, 0.061], [0.012, 0.008, 0.023, 0.026], [-0.083, 0.095, 0.114, 0.132], [-0.114, 0.076, 0.085, 0.108]])
        doc[key] = dict(values=values, groups=['Temperature', 'Precipitation', 'Pressure'], labels=['Week 3', 'Week 4'] * 3, names=['System A', 'System B'] if not j else ['Raw', 'Corrected', 'Control', 'Coupled'], colors=['#86a86a', '#ffa302'] if not j else ['#860884', '#e397d4', '#88e2ed', '#0a8388'], ylabel='RPSS')
    return doc


def draw_weekBars(ax,d,i):
    x=np.arange(len(d["labels"]))
    v=np.array(d["values"])
    if v.shape!=(len(x),len(d["names"])):raise ValueError("每周需有各组的值")
    h=.641/len(d["names"])
    for j,(name,c) in enumerate(zip(d["names"],d["colors"],strict=True)):
        ax.bar(x+(j-(len(d["names"])-1)*.5)*h,v[:,j],width=h,label=name,fc=c,ec=INK,lw=.18,hatch="xxx" if j==v.shape[1]-1 else None)
    ax.axhline(0,c=INK,lw=.48,ls='--')
    ax.set_xticks(x,d["labels"])
    group_braces(ax,x,[2]*len(d["groups"]),d["groups"],-.127,fs=8.47)
    ax.set_ylabel(d["ylabel"],fontsize=9.76)
    ax.legend(ncols=len(d["names"]),loc="lower center",bbox_to_anchor=(.5,1),fontsize=8.78,borderpad=.19,handlelength=1.95)
    ax.margins(x=.029)


def group_braces(ax,x,sizes,titles,level=-.136,band=False,fs=7.4):
    if sum(sizes)!=len(x) or len(sizes)!=len(titles):raise ValueError("组标签与方案总数不同")
    for j,(n,title) in enumerate(zip(sizes,titles)):
        start=sum(sizes[:j]);l=x[start]-.489;r=x[start+n-1]+.489
        tr=ax.get_xaxis_transform()
        if band:
            ax.add_patch(patches.Rectangle((l,level-.106),r-l,.181,fc="#acb5b3",ec="white",lw=.68,transform=tr,clip_on=False))
        else:
            ax.plot([l,l,r,r],[level+.026,level,level,level+.026],c=INK,lw=.58,transform=tr,clip_on=False)
        ax.text(.5*(l+r),level-.013,title,transform=tr,fontsize=fs,ha="center",va="center" if band else "top",color=PAPER if band else INK)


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
    'weekBars': draw_weekBars,
}
EXAMPLE = sample_weeks
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
