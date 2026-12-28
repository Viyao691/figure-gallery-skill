"""N60 · 网格粒度检验与主客场一致性
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41598-020-76835-3/figures/3

python N60.py --write-example demo.json
python N60.py --data demo.json --out result --format svg pdf png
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
ID = 'N60'
SEED = 60
PALETTE = ['#7ED0FF', '#0072BD', '#CCE3F3', '#4598CF']
SIZE = (10.79, 6.64)
PANELS = [
    ('a', 'pairRank', (0.063, 0.076, 0.901, 0.893)),
]
MARKS = [[]]
DESIGN = {'font': 8.03}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


def point_names(ax,xy,items,block=6,fs=8.8):
    """按排版点距试排，优先避开所有点、相邻标签和边框。"""
    from matplotlib.textpath import TextPath
    ax.get_xlim();ax.get_ylim()  # 在计算字距前刷新惰性缩放。
    scatter=np.array(ax.transData.transform(np.asarray(xy,float)))*72/ax.figure.dpi
    frame=np.array(ax.bbox.extents)*72/ax.figure.dpi
    reserved=[(x-block,y-block,x+block,y+block) for x,y in scatter]
    for name,a,b,c,prefer in items:
        x,y=ax.transData.transform((a,b))*72/ax.figure.dpi
        bounds=TextPath((0,0),str(name),size=fs).get_extents()
        w,h=max(fs*.27,bounds.width*.5)+1.7,fs*.56+1
        def cost(delta):
            u,v=x+delta[0],y+delta[1]
            box=(u-w,v-h,u+w,v+h)
            edge=sum(max(0,z) for z in (frame[0]+2-box[0],frame[1]+2-box[1],box[2]-frame[2]+2,box[3]-frame[3]+2))
            overlap=sum(max(0,min(box[2],t)-max(box[0],s))*max(0,min(box[3],q)-max(box[1],r)) for s,r,t,q in reserved)
            return 50*edge+overlap,box
        options=[prefer]
        for off in (0,5,11,17,25):
            dx,dy=w+block+off,h+block+off
            options+=[(dx,0),(-dx,0),(0,-dy),(0,dy),(dx,-dy),(-dx,dy),(dx,dy),(-dx,-dy)]
        chosen=min(options,key=lambda p:cost(p)[0])
        reserved.append(cost(chosen)[1])
        ax.annotate(str(name),(a,b),xytext=chosen,textcoords="offset points",ha="center",va="center",color=c,fontsize=fs)


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


def sample_homeAway(rng):
    n = 20
    m = np.geomspace(1, 400, 137)
    teams = names(n, 'Club ')
    level = np.r_[np.full(n // 2, 0.289), np.full(n // 3, 0.341), np.full(n - n // 2 - n // 3, 0.397)]
    home = level + rng.normal(0, 0.0117, n)
    away = level + 0.74 * (home - level) + rng.normal(-0.007, 0.0093, n)
    c = np.exp(-m / 78)
    rows = c[None, :] * (1 + rng.normal(0, 0.045, (n, len(m))) + np.linspace(-0.15, 0.15, n)[:, None])
    return dict(a=dict(x=m, first=rows, second=rows - 0.64 * np.exp(-m / 111) * (1 - np.exp(-m / 24)) * (0.91 + 1.53 * (home[:, None] - 0.29)), home=home, away=away, labels=teams, group=np.where(level > 0.36, 2, np.where(level > 0.315, 1, 0)), classifier=['Home', 'Away']))


def draw_pairRank(ax,d,i):
    schematic(ax)
    a=np.asarray(d["first"]);b=np.asarray(d["second"]);nameset=d["labels"]
    x=vector(d["home"]);y=vector(d["away"])
    if a.shape!=b.shape or a.shape[0]!=len(nameset) or len(x)!=len(y) or len(x)!=len(nameset):raise ValueError("主客场、尺度样本与标签须一一对应")
    for k,lines in enumerate([a,b,a-b]):
        q=subpanel(ax,[[.0,.322,.697][k],.609,.301,.384],7.58,True)
        for v in lines:q.plot(d["x"],v,".",ms=1.54,c=color(1),alpha=.76)
        q.set_xlabel("Nodes (m)",fontsize=8.26,labelpad=1.42)
        q.set_xlim(0,max(d["x"]))
        q.set_ylabel(["First","Second","Difference"][k] if k!=1 else "",fontsize=8.35,labelpad=1.92)
        q.tick_params(labelleft=k!=1)
        q.text(.921,.879,chr(65+k),transform=q.transAxes,fontsize=12.86,weight="bold")
    n=(len(x)+1)//2
    for j,name in enumerate(nameset):
        u=.008+(j//n)*.254;v=.481-(j%n)*.456/n
        ax.plot([u,u+.211],[v-.011]*2,c=INK,lw=.652)
        ax.text(u+.006,v,str(j+1),fontsize=8.31)
        ax.text(u+.106,v,name,fontsize=8.83,ha="center")
    q=subpanel(ax,[.573,.037,.414,.464],7.5,True)
    margin=tight_limits(np.r_[x,y],.162)
    q.set_xlim(*margin);q.set_ylim(*margin)
    q.plot(margin,margin,lw=.61,c="#ff6f54",ls="--")
    q.text(.101,.882,"D",transform=q.transAxes,weight="bold",fontsize=12.91)
    q.set_xlabel(d["classifier"][0],fontsize=8.68,labelpad=1.44)
    q.set_ylabel(d["classifier"][1],fontsize=8.68,labelpad=1.56)
    group=np.asarray(d["group"])
    for k in np.unique(group):
        ix=group==k;xy=np.c_[x[ix],y[ix]]
        if len(xy)>1:
            ls,vec=np.linalg.eigh(np.cov(xy.T))
            angle=np.rad2deg(np.arctan2(*vec[:,1][::-1]))
            w,h=4*np.sqrt(np.maximum(0,ls[::-1]))
            q.add_patch(patches.Ellipse(xy.mean(0),w,h,angle=angle,ec=INK,fc=color(0),alpha=.786,lw=.78,ls=":"))
    q.scatter(x,y,s=21,fc=color(1),ec=PAPER,lw=.481,zorder=5)
    point_names(q,np.c_[x,y],[(str(j+1),a,b,INK,(6,4)) for j,(a,b) in enumerate(zip(x,y))],3.4,6.36)


DRAW = {
    'pairRank': draw_pairRank,
}
EXAMPLE = sample_homeAway
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
