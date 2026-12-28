"""N273 · 区域能源变化的正负堆叠
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-73522-1/figures/3

python N273.py --write-example demo.json
python N273.py --data demo.json --out result --format svg pdf png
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
ID = 'N273'
SEED = 273
PALETTE = ['#83d0c7', '#69a4e1', '#fea951', '#fc7b72', '#a8d65d', '#e173c4', '#9a50a3']
SIZE = (11.51, 4.47)
PANELS = [
    ('a', 'sectorPrice', (0.053, 0.228, 0.925, 0.619)),
]
MARKS = [[]]
DESIGN = {}


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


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


def sample_sectorPrice(rng):
    cells = []
    for j in range(22):
        left = j < 8
        values = rng.gamma(1.47, 0.68, 7) if left else rng.normal(0, 0.61, (3, 8))
        if left and j >= 4:
            values = values - 0.83
        if not left:
            values *= rng.uniform(size=values.shape) > 0.48
        cells.append(dict(values=values))
    return dict(a=dict(cells=cells, regions=[f'R{k + 1}' for k in range(7)], categories=[f'Tech {k + 1}' for k in range(8)], scenarios=['I', 'II', 'III', 'IV'], years=[2030, 2050], hatch=3))


def draw_sectorPrice(ax,d,i):
    schematic(ax)
    for k,s in enumerate(d["cells"]):
        left=k<8
        r,c=divmod(k,4) if left else divmod(k-8,7)
        x=.007+c*.097 if left else .474+c*.075
        q=ax.inset_axes([x,.509-r*.493,.09 if left else .071,.456])
        v=np.asarray(s['values'])
        if left:
            if len(d["regions"])!=len(v):raise ValueError('每项需要标明地区')
            q.bar(np.arange(len(v)),v,color=PALETTE,width=.92,ec=INK,lw=.45)
        else:
            tones=["#76d9d7","#f34c82","#080808","#fb9c6c","#f7fa40","#dd6ad4","#84bb33","#849bee"]
            stack_matrix(q,np.arange(len(v)),v,d['categories'],tones,width=.89,lw=.12)
            for p in q.containers[d['hatch']].patches:
                p.set_hatch("////")
                p.set_edgecolor(PAPER)
        q.yaxis.set_major_locator(MaxNLocator(4))
        q.axhline(0,lw=.69,c=INK)
        q.set_xticks([]);q.tick_params(length=.94,pad=1.08,labelsize=5.86)
        q.grid(axis='y',ls=':',lw=.48,c="#777777")
        q.set_axisbelow(True)
        if c:q.tick_params(labelleft=False)
        else:q.set_ylabel(str(d["years"][r]),fontsize=7.7,labelpad=.92)
        if not r:
            q.text(.5,1.086,d["scenarios"][c] if left else d["regions"][c],fontsize=7.16,
                   transform=q.transAxes,ha="center",va="center",bbox=dict(fc='#e7e7e7',ec='none',pad=1.75))
        if k==21:q.legend(loc="upper center",bbox_to_anchor=(-2.677,-.13),ncols=4,fontsize=6.76,columnspacing=1.62,handlelength=1.25)
    for x,n in [(0,"a"),(.465,"b")]:ax.text(x,1.163,n,weight="bold",fontsize=10.33)
    for row in [ax.child_axes[:4],ax.child_axes[4:8],ax.child_axes[8:15],ax.child_axes[15:]]:
        bounds=np.array([a.get_ylim() for a in row])
        for a in row:a.set_ylim(bounds.min(),bounds.max())
    ax.legend(handles=[patches.Patch(fc=c,label=n,ec=INK,lw=.35) for n,c in zip(d['regions'],PALETTE)],
              loc="upper center",bbox_to_anchor=(.19,-.061),ncols=4,fontsize=7.14,columnspacing=1.01,handlelength=1.23)


def stack_matrix(ax,x,values,names,tones,width=.83,edge=PAPER,lw=.36,labels=0,cut=.06,percent=False):
    """负贡献累计在零轴下。返回每个项目的正负端点。"""
    v=np.asarray(values,float);x=vector(x)
    if v.shape!=(len(x),len(names)) or len(tones)!=len(names) or not np.isfinite(v).all():
        raise ValueError("检查柱高矩阵和分项名称、颜色")
    p=np.zeros(len(x));n=p.copy()
    lim=np.abs(v).sum(1).max()
    for j,(z,t,c) in enumerate(zip(v.T,names,tones)):
        bottom=np.where(z>=0,p,n)
        ax.bar(x,z,bottom=bottom,label=t,fc=c,ec=edge,lw=lw,width=width)
        if labels:
            for a,y,b in zip(x,z,bottom):
                if abs(y)>cut*lim:
                    value=f"{y:.0%}" if percent else f"{y:.0f}"
                    contrast=np.dot(colors.to_rgb(c),[.299,.587,.114])
                    ax.text(a,b+y*.5,value,ha="center",va="center",fontsize=labels,color="white" if contrast<.46 else INK)
        p+=np.maximum(z,0);n+=np.minimum(z,0)
    ax.axhline(0,lw=.65,c=INK)
    return p,n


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
    'sectorPrice': draw_sectorPrice,
}
EXAMPLE = sample_sectorPrice
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
