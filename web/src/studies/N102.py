"""N102 · 能耗变化的分段贡献柱
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41560-023-01355-z/figures/5

python N102.py --write-example demo.json
python N102.py --data demo.json --out result --format svg pdf png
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
ID = 'N102'
SEED = 102
PALETTE = ['#42dfca', '#009c76', '#087380', '#084b6d', '#bf7537', '#fdbe7e', '#61c5d4']
SIZE = (11.42, 4.59)
PANELS = [
    ('a', 'deltaStack', (0.101, 0.271, 0.758, 0.516)),
]
MARKS = [[]]
DESIGN = {'font': 7.65}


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


def group_positions(sizes,gap=.7):
    return np.hstack([np.arange(n)+sum(sizes[:j])+gap*j for j,n in enumerate(sizes)])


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


def sample_options(rng):
    sizes = [3, 3, 2, 2, 2, 3, 2]
    t = np.array([-0.41, -0.52, -0.57, -0.13, -0.18, -0.24, -0.28, -0.37, -0.114, -0.141, 1.06, -0.52, 0.78, -0.66, -0.77, -0.15, 0.16])
    v = rng.dirichlet(np.ones(7), len(t)) * t[:, None]
    return dict(a=dict(values=v, sizes=sizes, groups=[f'Change\n{k + 1}' for k in range(4)] + [f'Uncertainty\n{k + 1}' for k in range(3)], labels=[f'Factor {j + 1}' for j in range(len(v))], names=[f'Series {j + 1}' for j in range(7)], ylabel='Relative change'))


def draw_deltaStack(ax,d,i):
    from matplotlib.ticker import PercentFormatter
    x=group_positions(d["sizes"],.911)
    p,n=stack_matrix(ax,x,d["values"],d["names"],PALETTE,.933,lw=.17)
    ax.set_xticks([])
    lim=max(np.max(p),-np.min(n),.01)
    for k,(b,t) in enumerate(zip(x,d["labels"])):
        ax.text(b,p[k]+.081*lim,t,rotation=90,va="bottom",ha="center",fontsize=7.42)
    ax.set_ylim(-lim,lim*1.141)
    ax.yaxis.set_major_formatter(PercentFormatter(1,0))
    ax.legend(loc="center left",bbox_to_anchor=(1.097,.496),fontsize=7.81,handlelength=1.32)
    group_braces(ax,x,d["sizes"],d["groups"],level=-.195,band=True,fs=8.33)
    ax.margins(x=.004);axis_names(ax,d,9.12)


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
    'deltaStack': draw_deltaStack,
}
EXAMPLE = sample_options
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
