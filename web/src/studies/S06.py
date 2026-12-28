"""S06 · 多气象变量的误差技巧对照
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13101865/figure/F2/

python S06.py --write-example demo.json
python S06.py --data demo.json --out result --format svg pdf png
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
ID = 'S06'
SEED = 1006
PALETTE = ['#eb1515', '#e2ac09', '#f27c14', '#699dec', '#4bae3f', '#111111']
SIZE = (10.84, 4.15)
PANELS = [
    ('a', 'leadtest', (0.069, 0.137, 0.915, 0.791)),
]
MARKS = [[]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def sample_leadtest(rng):
    head = ID == 'S07'
    cells = []
    titles = (['RMSE', 'CRPS', 'R5', 'Brier', 'Spread'] if head else []) + ['Z500', 'T850', 'Q700', 'U850', 'V850', 'T2m', 'SP', 'U10m', 'V10m']
    for j, title in enumerate(titles):
        x = np.arange(1, 11)
        s = []
        for k in range(5 if head else 8):
            t = x / 10
            if head:
                y = (10 + 2 * k - 3 * j / 7) * t * np.exp(-2.6 * t) * 6 + (0.6 * k - 1.0) * t - 0.3 * k
                if j % 4 != 0:
                    y -= 6 * np.exp(-t * 14) * k
                if k == 3:
                    y = 0.18 * y - 1.04 + np.sin(t * 6.28 + j)
                if j > 9:
                    y = 16 * np.exp(-3 * t) * (1 - k * 0.15) + rng.normal(0, 0.2, len(t))
            else:
                y = 4 + k + 6 * np.log(t * 9 + 1) if k < 3 else 13 * np.exp(-3 * t) + 0.6 * k if k < 6 else -1 + 1.7 * k * t
                y = y - 9.25 * np.exp(-t * 6) + 2 * np.sin(j + t * 6.58 - k * 0.52)
                if j == 6:
                    y = y - 12 * np.exp(-((t - 0.38) * 4) ** 2)
            y = y + rng.normal(0, 0.114, len(t))
            s.append(y)
        cells.append(dict(title=title, x=x, y=s))
    return dict(a=dict(cells=cells, methods=[f'Model {k + 1}' for k in range(len(s))], xlabel='Lead time (days)', ylabel='Relative error (%)'), **{})


def draw_leadtest(ax,d,i):
    schematic(ax)
    wide=ID=="S06"
    for j,c in enumerate(d['cells']):
        r,k=divmod(j,5)
        y=[.604,.035][r] if wide else [.747,.36,.015][r]
        h=.377 if wide else .219
        q=ax.inset_axes([k*.206,y,.164,h])
        for v,(seq,title) in enumerate(zip(c["y"],d['methods'],strict=True)):
            shade=color([0,1,2,0,1,3,4,5][v]) if wide else color(v)
            q.plot(c['x'],seq,c=shade,lw=1.15,ls='--' if wide and v in [3,4,5,7] else '-',label=title)
        q.margins(x=.039)
        if q.get_ylim()[0]<0<q.get_ylim()[1]:q.axhline(0,lw=.83,c=INK,ls="--" if wide else "-")
        q.grid(lw=.44,c="#d0d0d0")
        q.set_title(c['title'],fontsize=7.89,pad=3.23)
        q.tick_params(labelsize=7.12,pad=1.21,length=1.67)
        q.yaxis.set_major_locator(MaxNLocator(5))
        q.set_xticks([1,3,5,7,c["x"][-1]])
        if not k:q.set_ylabel(d["ylabel"],fontsize=7.62,labelpad=2.72)
        if k==2 and (r==1 if wide else r!=1):q.set_xlabel(d['xlabel'],fontsize=7.59,labelpad=1.08)
        if j==len(d["cells"])-1:
            q.legend(loc='center left',bbox_to_anchor=(1.174,.5),fontsize=7.66,frameon=wide,handlelength=2.33,labelspacing=.345)
        if not wide and j==2:
            q.legend(loc="upper center",bbox_to_anchor=(.5,-.28),fontsize=7.3,handlelength=2.07,ncols=3,labelspacing=.275)
    if not wide:
        for y,t in [(.991,"A"),(.61,"B")]:ax.text(-.046,y,t,weight="bold",fontsize=10.3)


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
    'leadtest': draw_leadtest,
}
EXAMPLE = sample_leadtest
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
