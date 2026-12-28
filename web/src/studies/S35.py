"""S35 · 保护措施与受影响物种
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13274597/figure/F3/

python S35.py --write-example demo.json
python S35.py --data demo.json --out result --format svg pdf png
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
ID = 'S35'
SEED = 1035
PALETTE = ['#B39A64', '#EEB6B5', '#CB4441', '#5C6376']
SIZE = (7.36, 9.52)
PANELS = [
    ('a', 'species', (0.09, 0.089, 0.881, 0.853)),
]
MARKS = [[]]
DESIGN = {'font': 7.37}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def scale(diverging=False, dark=False):
    stops = [INK, color(1), color(0), "#ffd677", PAPER] if dark else (
        [color(0), "#f6f7f6", color(1)] if diverging else ["#f6f8f9", blend(color(0)), color(0), blend(color(0), INK, .65)])
    return colors.LinearSegmentedColormap.from_list("local", stops)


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


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


def sample_species(rng):
    data = []
    for j, n in enumerate([3, 2, 4]):
        data.append(dict(counts=rng.integers(10, 150, (n, 2)), labels=[f'Class {v + 1}' for v in range(n)], name=['Harvest', 'Access', 'Habitat'][j]))
    dist = []
    for k in range(4):
        size = [18, 43, 25, 17][k]
        dist.append(dict(count=1 + rng.lognormal(3.4 - k * 0.35, 0.58, size), severity=rng.uniform(0, 3, size), name=f'Area {k + 1}'))
    totals = [269, 117, 51, 40, 19, 13, 9]
    return dict(a=dict(categories=data, samples=dist, components=[rng.multinomial(n, [0.21, 0.435, 0.355]) for n in totals], names=['Corals', 'Birds', 'Fish', 'Mammals', 'Plants', 'Turtles', 'Other'], levels=['High', 'Medium', 'Low'], legend='Score', wildlife=True))


def species_mark(ax,centre,k,c):
    import matplotlib.markers as marks
    if k==0:icon=marks.MarkerStyle((7,1,9))
    elif k==1:icon=Shape(np.asarray([[-1,.65],[-.53,.22],[-.04,-.12],[.42,.22],[1,.83],[.58,0],[0,-.47],[-.56,.01],[-1,.65]]))
    elif k in (2,3):
        icon=Shape(np.asarray([[-1,.58],[-.47,.188],[.18,.43],[.74,.3],[1,.05],[.59,-.32],[.02,-.41],[-.49,-.17],[-1,-.53],[-.84,0],[-1,.58]]))
    else:icon=marks.MarkerStyle((k+1,1,24))
    ax.scatter(*centre,marker=icon,fc=c,s=117,ec=c,lw=.67,zorder=6)


def draw_species(ax,d,i):
    from matplotlib.cm import ScalarMappable
    schematic(ax)
    for k,(s,left,w,c) in enumerate(zip(d["categories"],[.028,.345,.589],[.254,.174,.396],['#626574','#767676','#b59c66'])):
        a=ax.inset_axes([left,.641,w,.336]);v=np.asarray(s["counts"])
        if np.any(v<0) or np.any(v.sum(1)<=0):raise ValueError("占比需要非负计数且组内有样本")
        a.bar(range(len(v)),np.ones(len(v)),fc=blend(c,PAPER,.75))
        a.bar(range(len(v)),v[:,0]/v.sum(1),fc=c)
        a.set_xticks(range(len(v)),s["labels"],fontsize=6.34)
        a.set_yticks([0,.5,1] if not k else []);a.tick_params(length=0,pad=2.14)
        a.set_xlabel(s['name'],fontsize=8.01,labelpad=4.1)
        if k==0:a.set_ylabel("Fraction",fontsize=8.1)
        if d["wildlife"]:
            for j in range(len(v)):species_mark(a,(j,.095),k+j,PAPER)
        a.spines[["top","right"]].set_visible(False)
        ax.text(left,.99,chr(65+k),fontsize=9.63,weight="bold")
    b=ax.inset_axes([.029,.033,.56,.447]);c=ax.inset_axes([.703,.033,.286,.447])
    x=np.arange(len(d['names']))
    p,n=stack_matrix(b,x,d["components"],d["levels"],["#f1b7b5","#df7c74","#c84c44"],.876,lw=.24)
    if d["wildlife"]:
        for k,t in enumerate(p):species_mark(b,(k,t+np.max(p)*.065),k,INK)
    b.set_ylim(0,max(np.max(p)*1.24,1.));b.set_xticks(x,d["names"],rotation=41,ha="right")
    b.legend(loc="upper right",fontsize=6.42,handlelength=1.39)
    scale=ScalarMappable(colors.Normalize(0,3),"OrRd")
    for k,r in enumerate(d["samples"]):
        vals=vector(r['count'])
        if min(vals)<=0:raise ValueError("对数轴须使用正数")
        off=.121*np.cos(2.39996*np.arange(len(vals)))
        c.scatter(k+off,vals,s=22,c=r["severity"],cmap=scale.cmap,norm=scale.norm,ec=PAPER,lw=.31)
        c.boxplot(vals,positions=[k],widths=.352,manage_ticks=False,showfliers=False,medianprops=dict(color=INK,lw=.88))
    c.set_yscale('log')
    c.set_xticks(np.arange(len(d["samples"])),[r["name"] for r in d['samples']],rotation=34,ha="right")
    cb=inset_bar(c,scale,[.46,.925,.451,.029],5.44)
    cb.ax.text(-.07,.436,d["legend"],transform=cb.ax.transAxes,ha="right",fontsize=6)
    for k,q in enumerate([b,c]):
        q.set_ylabel('Count',fontsize=8.35)
        q.tick_params(labelsize=6.6,length=1.92,pad=1.13)
        q.text(.032,.947,"DE"[k],transform=q.transAxes,weight="bold",fontsize=9.1)


DRAW = {
    'species': draw_species,
}
EXAMPLE = sample_species
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
