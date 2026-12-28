"""N65 · 供需两类地区的正负能量平衡柱
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-023-40337-3/figures/4

python N65.py --write-example demo.json
python N65.py --data demo.json --out result --format svg pdf png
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
ID = 'N65'
SEED = 65
PALETTE = ['#828282', '#6495ED', '#ffc125', '#bdfcc9', '#ff7f50', '#b29bf1', '#742dbc']
SIZE = (10.34, 5.68)
PANELS = [
    ('a', 'exchange', (0.088, 0.174, 0.302, 0.518)),
    ('b', 'exchange', (0.495, 0.174, 0.301, 0.518)),
]
MARKS = [[], []]
DESIGN = {'font': 9.03}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def sample_electricity(rng):
    doc = {}
    if ID == 'N51':
        for j, key in enumerate('ab'):
            v = np.array([915, 85, 96, 156, 261, 113, 19] if not j else [4850, 200, 800, 1280, 211, 468, 62])
            steps = np.array([[1 - 0.016 * i, 1, 1 + 0.2 * i, 1 + 0.36 * i, 1 + i * i * 1.98, 1 + i * 1.53, 1 + i * i * 5] for i in range(3)])
            vals = np.repeat(steps, 3, axis=0) * v * rng.uniform(0.78, 1.22, (9, 7))
            if j:
                vals[-3:, -1] *= -0.46
            doc[key] = dict(values=vals, groups=['2020', '2025', '2030'], labels=['R', 'Base', '−20%'] * 3, names=['Coal', 'Gas', 'Nuclear', 'Hydro', 'Solar', 'Wind', 'Storage'], ylabel=['Installed capacity (GW)', 'Power generation (TWh)'][j])
        return doc
    for j, key in enumerate('ab'):
        v = np.array([[53, 29, 0, 12, 129, 9, 0], [32, 29, 0, 11, 154, 26, -23], [25, 29, 0, 11, 164, 35, -30]] if not j else [[873, 0, 1226, 897, -2438, 234, 0], [945, 0, 1499, 1026, -3185, 188, -72], [1048, 0, 1567, 1498, -4177, 226, -86]], float)
        doc[key] = dict(values=v, labels=['Regional\nconnection', 'Grid\nconnection', 'Demand\nside'], title=['Receiving area', 'Export area'][j], demand=[225, 5047][j], ylabel='Dispatched electricity (TWh)', names=['Coal', 'Hydro', 'Solar', 'Wind', 'Transfer', 'Charge', 'Discharge'])
    return doc


def draw_exchange(ax,d,i):
    x=np.arange(len(d["labels"]))
    v=np.array(d["values"])
    p,n=stack_matrix(ax,x,v[:,:5],d["names"][:5],PALETTE[:5],width=.97,labels=8.31,cut=.021)
    ax.axhline(d["demand"],lw=1.22,c="#686868",label="Demand")
    ceiling=max(max(p),d["demand"]);step=max(ceiling-min(n),1)*.14
    maxval=np.maximum(np.abs(v[:,5:]).max(),1)
    top=ax.inset_axes([0,1.064,1,.312])
    for j in [5,6]:
        top.bar(x,v[:,j],fc=color(j),width=.94,label=d["names"][j])
        for k,value in enumerate(v[:,j]):
            if value:
                top.text(k,value+(1 if value>0 else -1)*maxval*.06,f"{value:.0f}",fontsize=7.98,ha="center",
                         va="bottom" if value>0 else "top",color=INK)
    top.set_ylim(-maxval*1.48,maxval*1.48);top.set_xticks([])
    top.axhline(0,lw=.51,c=INK);top.set_yticks([-maxval,0,maxval],[f"{-maxval:.0f}","0",f"{maxval:.0f}"])
    top.tick_params(labelsize=6.98,pad=1.27,length=1.9)
    top.set_xlim(*ax.get_xlim())
    ax.set_xticks(x,d['labels'],fontsize=8.14)
    ax.set_ylim(min(n)-step*.036,ceiling+step*.94)
    ax.set_ylabel(d["ylabel"],fontsize=9.5)
    ax.spines[:].set_visible(True)
    for k,t in enumerate(p+n):
        ax.text(k,min(ceiling+step*.375,p[k]+.38*step),f"Σ {t:.0f}",ha="center",va="bottom",fontsize=7.95)
    top.set_title(d["title"],fontsize=10.81,pad=5)
    if i:
        h,nm=ax.get_legend_handles_labels();hh,nn=top.get_legend_handles_labels()
        ax.legend(hh+h,nn+nm,loc="center left",bbox_to_anchor=(1.04,.71),fontsize=8.93,markerfirst=True)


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
    'exchange': draw_exchange,
}
EXAMPLE = sample_electricity
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
