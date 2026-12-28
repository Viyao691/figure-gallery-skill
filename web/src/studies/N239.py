"""N239 · 城市研究数据库的规模与结构
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s44284-025-00260-8/figures/1

python N239.py --write-example demo.json
python N239.py --data demo.json --out result --format svg pdf png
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
ID = 'N239'
SEED = 239
PALETTE = ['#178c8c', '#252599']
SIZE = (8.78, 7.54)
PANELS = [
    ('a', 'articleTotals', (0.104, 0.105, 0.847, 0.859)),
]
MARKS = [[]]
DESIGN = {'font': 7.87}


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


def sample_articleTotals(rng):
    x = np.arange(1990, 2024)
    t = (x - x[0]) / np.ptp(x)
    n = rng.poisson(14 + 7900 * t ** 4)
    a = rng.binomial(n, 0.38)
    return dict(a=dict(year=x, counts=[a, n - a], key=['Case studies', 'General'], categories=['Impact', 'Adaptation', 'Mitigation', 'Other'], topics=[rng.multinomial(s, [0.25, 0.11, 0.52, 0.12]) for s in [sum(a), sum(n - a)]], groups=names(8, 'Region '), population=rng.uniform(1.91, 6.45, 8), by_area=[rng.multinomial(s, [0.23, 0.09, 0.08, 0.175, 0.106, 0.017, 0.047, 0.255]) for s in [sum(a), sum(n - a)]], milestones=list(x[[1, 6, 10, -9, -3]]), unit='Papers'))


def count_layers(ax,x,table,keys,w,show=False):
    h=np.asarray(table)
    if h.shape!=(2,len(x)) or h.min()<0:raise ValueError("堆叠图按列给出两行非负数量")
    for j,v in enumerate(h):
        ax.bar(x,v,bottom=np.sum(h[:j],0),width=w,fc=color(j),hatch="..." if j==0 else "xxx",ec="#070742",lw=.537,label=keys[j])
    if show:
        for x0,(a,b) in zip(x,h.T):
            if a+b>0:
                for y,z in [(a/2,a),(a+b/2,b)]:
                    ax.text(x0+w*.73,y,f"{z/(a+b):.0%}",fontsize=7.28,va="center")


def draw_articleTotals(ax,d,i):
    schematic(ax)
    x=vector(d["year"]);s=np.asarray(d["counts"]);tot=s.sum(0)
    a=subpanel(ax,[0,.563,.43,.431],7.21,True)
    count_layers(a,x,s,d["key"],.837)
    a.set_ylabel(d["unit"],fontsize=8.35);a.legend(loc="upper left",fontsize=7.37)
    a.set_xlim(min(x)-1,max(x)+1)
    a.set_ylim(0,max(tot)*1.29)
    prev=x.min()-1
    for j,year in enumerate(d["milestones"]):
        sel=(x>prev)&(x<=year)
        if not sel.any():continue
        y=max(tot[sel])*1.029+max(tot)*.076
        u=x[sel].mean()
        a.plot([x[sel][0],x[sel][-1]],[y,y],lw=.77,c=INK)
        a.text(u,y+.02*max(tot),f"T{j+1}\n{tot[sel].sum():,.0f}",fontsize=6.66,ha="center")
        prev=year
    b=subpanel(ax,[.586,.563,.412,.431],7.51,True)
    for j,v in enumerate([s[0],s[1],tot]):
        b.plot(x,np.cumsum(v),c=[color(0),color(1),INK][j],ls=["--",":","-"][j],lw=1.21,label=(d["key"]+["All"])[j])
    b.set_ylabel("Cumulative "+d["unit"].lower(),fontsize=8.26)
    b.legend(loc="upper left",fontsize=7.19)
    for axx in [a,b]:
        axx.set_xlabel("Year",fontsize=7.81,labelpad=1.45);axx.xaxis.set_major_locator(MaxNLocator(5,integer=True))
    q=subpanel(ax,[0,.012,.43,.403],7.49,True)
    count_layers(q,np.arange(len(d["categories"])),d["topics"],d["key"],.465,True)
    q.set_xticks(np.arange(len(d["categories"])),d["categories"],rotation=27,ha="right")
    q.set_xlim(-.49,len(d["categories"])-.315)
    q.set_ylabel(d["unit"],fontsize=8.24)
    c=subpanel(ax,[.586,.012,.412,.403],7.39,True)
    h=np.asarray(d["by_area"])
    pos=h.sum(0)/vector(d["population"])
    z=h[0]
    c.set_xlim(0,max(pos)*1.18);c.set_ylim(0,max(z)*1.17)
    c.set_xlabel(d["unit"]+" per million",fontsize=8.16)
    c.set_ylabel(d["key"][0],fontsize=8.23)
    labels=[]
    for j,(u,v) in enumerate(zip(pos,z)):
        if not h[:,j].sum():continue
        frac=v/h[:,j].sum()
        for lo,hi,t in [(0,frac,color(0)),(frac,1.,color(1))]:
            theta=np.linspace(lo*2*np.pi,hi*2*np.pi,33)
            c.scatter(u,v,marker=np.vstack([[0,0],np.c_[np.cos(theta),np.sin(theta)],[0,0]]),s=119,fc=t,ec=INK,lw=.45,zorder=4)
        labels.append((d["groups"][j],u,v,INK,(0,11)))
    point_names(c,np.c_[pos,z],labels,6.91,6.91)
    for key,l,y in zip("abcd",[-.091,.487,-.091,.487],[1.,1.,.436,.436]):ax.text(l,y,key,weight="bold",fontsize=10.63)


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


DRAW = {
    'articleTotals': draw_articleTotals,
}
EXAMPLE = sample_articleTotals
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
