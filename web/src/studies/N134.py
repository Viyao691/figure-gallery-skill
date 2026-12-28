"""N134 · 共识预报的改进幅度
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10953-2/figures/5

python N134.py --write-example demo.json
python N134.py --data demo.json --out result --format svg pdf png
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
ID = 'N134'
SEED = 134
PALETTE = ['#0072B2', '#FF7977', '#FF1F1C', '#FFD9D9']
SIZE = (9.62, 6.04)
PANELS = [
    ('a', 'ensembleDiff', (0.088, 0.175, 0.882, 0.79)),
]
MARKS = [[]]
DESIGN = {'font': 7.6}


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


def sample_ensembleDiff(rng):
    doc = []
    for i in range(2):
        x = np.arange(21) / 4
        curve = 0.49 + 0.5 * np.exp(-3.14 * x) + 0.22 * i
        mat = np.array([curve + 0.087 * np.sin(x + 0.34 * j) + rng.normal(0, 0.026, len(x)) for j in range(14)])
        focused = np.array([curve * (1 if not k else 1 - 0.065 * k - (0.263 if not i else 0.151) * np.sin(0.61 * x + 0.23 * k) + (0.147 * np.cos(1.71 * x + 0.82 * k) if i else 0) + 0.012 * rng.normal(size=len(x))) for k in range(3)])
        doc.append(dict(x=x, members=mat, y=focused, labels=['Base', 'Model A', 'Model B'], ylabel=['Position error', 'Speed error'][i]))
    return dict(a=dict(items=doc, xlabel='Lead time (days)'), **{})


def draw_ensembleDiff(ax,d,i):
    schematic(ax)
    for j,r in enumerate(d["items"]):
        y=.602-.582*j
        a=ax.inset_axes([.019,y,.425,.35]);b=ax.inset_axes([.591,y,.4,.35])
        for m in r["members"]:a.plot(r['x'],m,c='#ff8687',lw=.71,alpha=.78)
        base=vector(r["y"][0])
        if np.any(base==0):raise ValueError("相对差值不允许零分母")
        for k,(line,n) in enumerate(zip(r["y"],r["labels"],strict=True)):
            tone=['#e42625','#0589d1','#00bd8f'][k]
            a.plot(r["x"],line,lw=1.31,c=tone,label=n)
            b.plot(r["x"],(vector(line)/base-1)*100,c=tone,lw=.96 if not k else 1.3)
        for h,t in [(a,chr(97+j)),(b,chr(99+j))]:
            h.spines[["top","right"]].set_visible(False);h.tick_params(labelsize=7.28,length=2.7,pad=1.74)
            h.xaxis.set_major_locator(MaxNLocator(6));h.yaxis.set_major_locator(MaxNLocator(5))
            h.set_xlabel(d["xlabel"],fontsize=7.88,labelpad=2.37)
            h.text(-.18,1.014,t,transform=h.transAxes,fontsize=9.7,weight="bold")
        b.tick_params(axis="x",rotation=34)
        a.set_ylabel(r["ylabel"],fontsize=8.03)
        b.set_ylabel("Relative change (%)",fontsize=8.03)
        if not j and r['labels']==d["items"][1]["labels"]:
            a.legend(loc="upper center",bbox_to_anchor=(1.13,-2.045),ncols=3,fontsize=8.1)
        elif r['labels']!=d["items"][1-j]["labels"]:
            a.legend(ncols=3,fontsize=6.63,loc='upper center',bbox_to_anchor=(.5,1.195))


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


DRAW = {
    'ensembleDiff': draw_ensembleDiff,
}
EXAMPLE = sample_ensembleDiff
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
