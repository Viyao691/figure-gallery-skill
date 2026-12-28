"""N243 · 研究覆盖与基准线对照
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s44284-025-00260-8/figures/5

python N243.py --write-example demo.json
python N243.py --data demo.json --out result --format svg pdf png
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
ID = 'N243'
SEED = 243
PALETTE = ['#880000', '#000091', '#2c7000', '#9d9000']
SIZE = (8.24, 9.69)
PANELS = [
    ('a', 'coverage', (0.103, 0.08, 0.861, 0.899)),
]
MARKS = [[]]
DESIGN = {}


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


def mean_fit(x,y,critical,degree=1):
    """多项式最小二乘，返回同方差假设下拟合均值的标准误差带。临界值由调用方给出。"""
    if len(x)<degree+2 or np.unique(x).size<=degree or not np.isfinite(critical) or critical<0:
        raise ValueError('数据不足以拟合或区间临界值无效')
    t=np.linspace(x.min(),x.max(),140)
    X=np.vander(x,degree+1)
    Y=np.vander(t,degree+1)
    coef,_,rank,_=np.linalg.lstsq(X,y,rcond=None)
    if rank<degree+1:raise ValueError('拟合自变量秩不足')
    pred=Y@coef
    sigma=np.linalg.norm(y-X@coef)/np.sqrt(len(y)-degree-1)
    length=critical*sigma*np.linalg.norm(Y @ np.linalg.pinv(X),axis=1)
    return t,pred,length


def sample_coverage(rng):
    n = 22
    names1 = ['Energy', 'Nature', 'Health', 'Water', 'Policy', 'Jobs', 'Air', 'Mobility', 'Sea', 'Industry', 'Power', 'Buildings', 'Economy', 'Food', 'Waste', 'Rural', 'Supply', 'Irrigation', 'Coast', 'Transport', 'Land', 'Farming']
    centre = rng.normal(1, 0.212, n)
    y = 1.0 + rng.normal(0, 0.103, n)
    y[[2, 12]] = [1.725, 1.356]
    z = 1.0 + 1.57 * (y - 1) + rng.normal(0, 0.311, n)
    return dict(a=dict(names=names1, group=np.arange(n) % 4, coverage=[centre, y, z], counts=rng.multinomial(1700, [0.26, 0.18, 0.44, 0.12], 3), categories=['Impacts', 'Adaptation', 'Mitigation', 'Cross-cutting'], sources=['Cases', 'Review', 'Panel'], cut=1.0, critical=1.96))


def draw_coverage(ax,d,i):
    from matplotlib.ticker import PercentFormatter
    schematic(ax)
    v=np.asarray(d["coverage"]);g=d["group"]
    if v.shape!=(3,len(g)) or len(g)!=len(d["names"]):raise ValueError("三个来源要按同一项目顺序提供覆盖率")
    for j in range(2):
        q=subpanel(ax,[.013,.723 if not j else .039,.751,.273 if not j else .589],7.43,True)
        x,y=v[j:j+2];t,mu,delta=mean_fit(x,y,d["critical"])
        q.fill_between(t,mu-delta,mu+delta,lw=0,fc="#eaeaea")
        q.axhline(d["cut"],ls="--",color="#999999",lw=.68)
        q.axvline(d["cut"],ls="--",color="#999999",lw=.68)
        q.plot(t,mu,lw=.943,c=INK)
        labels=[]
        for k,(u,z) in enumerate(zip(x,y)):
            q.scatter(u,z,c=color(g[k]),s=24.15,ec=PAPER,lw=.47,zorder=4)
            labels.append((d["names"][k],u,z,INK,(-22 if k%2 else 22,0)))
        q.set_xlim(*tight_limits(x,.183));q.set_ylim(*tight_limits(np.r_[y,mu+delta,mu-delta],.132))
        point_names(q,np.c_[x,y],labels,3.37,6.56)
        q.set_xlabel(d["sources"][j]+" coverage",fontsize=8.36,labelpad=1.39)
        q.set_ylabel(d["sources"][j+1]+" coverage",fontsize=8.32)
        q.text(.041,.941,f"r = {np.corrcoef(x,y)[0,1]:.2f}",fontsize=7.45,va="top",transform=q.transAxes)
        if j:ax.legend(handles=[Line2D([],[],lw=0,marker="o",ms=5.29,c=color(m),label=t) for m,t in enumerate(d["categories"])],
                      loc="center",bbox_to_anchor=(.391,.651),fontsize=7.23,handletextpad=.14,ncols=4)
    h=np.array(d["counts"])
    if h.shape!=(3,4) or np.min(h)<0 or min(h.sum(1))<=0:raise ValueError("三套来源都需给出四项非负数量")
    values=h/h.sum(1)[:,None]
    for j,t in enumerate(d["categories"]):
        q=subpanel(ax,[.853,.812-j*.257,.164,.177],6.62,True,3)
        q.bar(range(3),values[:,j],ec=INK,lw=.41,width=.461,color=color(j))
        q.axhline(values[0,j],c=INK,lw=.766,ls="--")
        q.set_ylim(0,values.max()*1.17);q.set_xlim(-.539,2.535)
        q.set_xticks(range(3),d["sources"],rotation=18,ha="right",fontsize=6.11)
        q.set_title(t,fontsize=7.577,pad=2.17)
        q.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
        for k in [1,2]:
            q.text(k,values[k,j]+.014,f"{100*(values[k,j]-values[0,j]):+.0f} pp",fontsize=6.36,ha="center")
    for t,l,b in zip("abc",[-.083,-.083,.8],[1.011,.641,1.011]):ax.text(l,b,t,fontsize=11.35,weight="bold")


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


DRAW = {
    'coverage': draw_coverage,
}
EXAMPLE = sample_coverage
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
