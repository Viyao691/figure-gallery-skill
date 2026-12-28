"""N25 · 分段峰值扫描与相关矩阵
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10992-9/figures/1

python N25.py --write-example demo.json
python N25.py --data demo.json --out result --format svg pdf png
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
ID = 'N25'
SEED = 25
PALETTE = ['#c91c38', '#ee9140', '#88bc79', '#1461a0', '#7452e0']
SIZE = (10.45, 9.18)
PANELS = [
    ('a', 'peakBands', (0.063, 0.728, 0.402, 0.221)),
    ('b', 'peakBands', (0.566, 0.728, 0.408, 0.221)),
    ('c', 'peakBands', (0.063, 0.407, 0.402, 0.221)),
    ('d', 'peakBands', (0.566, 0.407, 0.408, 0.221)),
    ('e', 'peakBands', (0.063, 0.083, 0.402, 0.221)),
    ('f', 'coefficientGrid', (0.609, 0.078, 0.309, 0.222)),
]
MARKS = [[0.005, 0.992], [0.504, 0.992], [0.005, 0.673], [0.504, 0.673], [0.005, 0.351], [0.556, 0.351]]
DESIGN = {'font': 7.45, 'letter': 11.25}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def sample_groupPeaks(rng):
    doc = {}
    for i, key in enumerate('abcde'):
        size = 23
        v = []
        notes = []
        peaks = rng.choice(np.arange(1, size - 1, 3), 4, replace=False)
        for j in range(size):
            n = rng.integers(137, 300)
            x = np.arange(n)
            y = rng.gamma(1.8, 0.99, n)
            if j in peaks:
                a = rng.integers(n // 6, 5 * n // 6)
                y += rng.uniform(6.5, 15) * np.exp(-abs(x - a) / rng.uniform(5, 32))
                notes.append(dict(group=j, index=int(np.argmax(y)), label=f'P{j + 1}'))
            v.append(y)
        doc[key] = dict(groups=list(map(str, range(1, size + 1))), values=v, threshold=7.48, title='Trait ' + key.upper() + f'   (n = {sum(map(len, v)):,})', xlabel='Group', ylabel='$-\\log_{10}(p)$', marks=notes)
    doc['f'] = dict(labels=list('ABCDE'), peaks_from=list('abcde'), caption='Group maximum correlations', annotation='Pairwise r')
    return doc


def draw_peakBands(ax,d,i):
    v=d["values"]
    if len(v)!=len(d["groups"]):raise ValueError("每一段需要一个组名")
    cuts=np.r_[0,np.cumsum(list(map(len,v)))]
    for j,y in enumerate(v):
        c=color(i) if not j%2 else blend(color(i),INK,.437)
        x=cuts[j]+np.arange(len(y))+.5
        ax.vlines(x,0,y,colors=c,lw=.487)
        ax.scatter(x,y,s=1.43,lw=0,c=[c])
    ax.axhline(d["threshold"],color="#c74c44",lw=.76,ls="--")
    limit=max(max(a) for a in v)
    for k,n in enumerate(d.get("marks",[])):
        j,t=n["group"],n["index"]
        y=v[j][t];x=cuts[j]+t+.5
        left=x<=cuts[-1]*.81
        ax.annotate(n["label"],(x,y),xytext=(9 if left else -9,(5.83 if y>limit*.827 else 10.78)+4.53*(k%2)),
          textcoords="offset points",ha="left" if left else "right",fontsize=6.36,style="italic",
          arrowprops=dict(arrowstyle="-",lw=.61,color=INK))
    ax.set_xlim(0,cuts[-1]);ax.set_ylim(0,1.24*max(limit,d["threshold"]))
    ax.set_xticks((cuts[1:]+cuts[:-1])*.5,d["groups"],fontsize=5.98)
    axis_names(ax,d,7.96)


def draw_coefficientGrid(ax,d,i):
    z=np.asarray(d["values"]);n=len(d["labels"])
    if z.shape!=(n,n) or not np.allclose(z,z.T) or np.max(np.abs(z))>1.00001:raise ValueError("请给出对称相关矩阵")
    ax.pcolormesh(np.ma.array(z,mask=np.eye(n,dtype=bool)),cmap="RdBu",vmin=-1,vmax=1,edgecolors=PAPER,lw=.91)
    for (r,c),v in np.ndenumerate(z):
        if r==c:continue
        value=f"{v:.2f}"
        if "extra" in d:value+="\n("+str(d['extra'][r][c])+")"
        ax.text(c+.5,r+.5,value,ha="center",va="center",fontsize=7.87,weight="bold",color=PAPER if abs(v)>.64 else INK)
    ax.set_xticks(np.arange(n)+.5,d['labels']);ax.set_yticks(np.arange(n)+.5,d["labels"])
    ax.tick_params(top=False,labeltop=True,bottom=False,labelbottom=False,length=0)
    ax.spines[:].set_visible(False);ax.set_aspect("equal");ax.invert_yaxis()
    ax.set_xlabel(d["caption"],fontsize=7.55)
    ax.set_ylabel(d["annotation"],fontsize=7.55)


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
    if sources:=d.get("peaks_from"):
        if any(spec[s]["groups"]!=spec[sources[0]]["groups"] for s in sources):
            raise ValueError("关联面板先统一组名和顺序")
        d["values"]=np.corrcoef([[max(v) for v in spec[s]["values"]] for s in sources])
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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


DRAW = {
    'coefficientGrid': draw_coefficientGrid,
    'peakBands': draw_peakBands,
}
EXAMPLE = sample_groupPeaks
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
