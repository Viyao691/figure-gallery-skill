"""N129 · 干预时机与预测性能的三角矩阵
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://doi.org/10.1371/journal.pone.0246077.g005

python N129.py --write-example demo.json
python N129.py --data demo.json --out result --format svg pdf png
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
ID = 'N129'
SEED = 129
PALETTE = ['#001fff', '#fd2307']
SIZE = (12.28, 5.77)
PANELS = [
    ('a', 'leadTime', (0.063, 0.144, 0.901, 0.773)),
]
MARKS = [[]]
DESIGN = {'font': 7.23}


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


def sample_triangularTime(rng):
    x = np.linspace(6, 25.45, 88)
    u, v = np.meshgrid(x, x)
    t = (x - 6) / 19.45
    far = 2.78 + 1.49 * np.sin(11.98 * t) ** 3 + rng.normal(0, 0.18, len(x))
    near = 0.85 + 0.84 * np.cos(2.13 + 6.67 * t) + 0.293 * np.sin(24 * t)
    upper = 0.384 + np.exp(-((v - u) / (4 + far[:, None])) ** 2) * 0.581 + rng.normal(0, 0.021, u.shape)
    lower = 0.27 + 0.724 * np.exp(-((u - v) / (1.71 + near[:, None])) ** 2) + rng.normal(0, 0.021, u.shape)
    sets = []
    for j in range(4):
        h = rng.uniform(0, 1, 630)
        xx = rng.beta(0.91, 1.114, len(h))
        yy = 1.0 - (1 - xx) ** (1.16 + j * 0.35) * (0.381 if j < 2 else 0.099) * ((1 - h) ** 1.62 + rng.uniform(0, 0.46, len(h)))
        sets.append(dict(x=xx, y=yy, lead=h))
    return dict(a=dict(hours=x, upper=upper, lower=lower, threshold=0.88, groups=sets, keys=['High', 'Low', 'Flat', 'Mixed'], xlabel='Model performance', ylabel='Schedule stability', key1='Response (min)', key2='Horizon (min)'))


def draw_leadTime(ax,d,i):
    schematic(ax)
    x=vector(d["hours"]);u,v=np.meshgrid(x,x)
    q=subpanel(ax,[.002,.031,.381,.954],7.91,True)
    m=subpanel(ax,[.45,.031,.14,.954],7.35,True)
    s=m.twiny();s.tick_params(labelsize=7.03,pad=1,length=1.7)
    q.set_axisbelow(False)
    for j,values in enumerate([d["upper"],d["lower"]]):
        z=np.asarray(values)
        if z.shape!=u.shape:raise ValueError("三角区需要方阵，横轴与纵轴使用同一列时刻")
        h=np.ma.masked_where(v<u if j==0 else v>u,z)
        art=q.contourf(x,x,h,np.linspace(.36,1,16),cmap="Blues" if j==0 else "Reds",extend="both")
        q.contour(x,x,h,[d["threshold"]],colors=[color(j)],linewidths=1.07)
        inset_bar(q,art,[.745+.115*j,.055,.028,.248],5.81,"vertical",[.4,.7,1])
        a=[s,m][j]
        horizon=np.abs(v-u)
        side=[v>=u,v<=u][j]
        for k,offset in enumerate([-.053,0,.053]):
            times=np.where(side&(z>=d["threshold"]+offset),horizon*60,0).max(1)
            a.plot(times,x,color=color(j),lw=1.22 if k==1 else .63,alpha=.61 if k!=1 else 1)
        a.tick_params(axis="x",colors=color(j));a.set_xlabel(d[["key1","key2"][j]],fontsize=7.99,color=color(j),labelpad=2.65)
        a.set_xlim(max(a.get_xlim()[1],1.),0)
    for a in [q,m]:
        a.set_ylim(min(x),max(x));a.set_yticks([6,12,18,24],[f"{h}:00" for h in [6,12,18,24]])
        for k in x[::4]:a.axhline(k,lw=.32,c="#787878",alpha=.58)
    q.set_xlim(min(x),max(x));q.plot(x,x,lw=.99,c=INK)
    q.set_xticks([6,12,18,24],[f"{h}:00" for h in [6,12,18,24]])
    q.tick_params(top=True,labeltop=True)
    for k in x[::4]:q.axvline(k,lw=.321,c="#777777",alpha=.58)
    q.set_xlabel("Time",fontsize=8.93);q.set_ylabel("Time",fontsize=8.71)
    for a,b,tag,p in [(.265,.739,d["key1"],(.395,.513)),(.48,.108,d["key2"],(.63,.59))]:
        q.annotate(tag,p,xycoords="axes fraction",xytext=(a,b),textcoords="axes fraction",ha="center",va="center",
                   bbox=dict(ec=INK,fc=PAPER,pad=4.51,lw=1.03),arrowprops=dict(arrowstyle="->",lw=.889),fontsize=7.53)
    for j,group in enumerate(d["groups"]):
        p=subpanel(ax,[.654+.187*(j%2),.518-.486*(j//2),.179,.468],7.06,True,3)
        a,b=paired(group)
        p.scatter(a,b,c=group["lead"],s=2.35,cmap="bwr",lw=0,alpha=.6)
        xlim=np.linspace(0,1,8);u=[];v=[]
        for l,r in zip(xlim,xlim[1:]):
            keep=(a>=l)&(a<(r if r<1 else 1.001))
            if keep.any():u.append(a[keep].mean());v.append(b[keep].mean())
        p.plot(u,v,"-o",mfc=PAPER,mec=INK,ms=7.71,c=INK,lw=.958)
        for k,(xx,yy) in enumerate(zip(u,v)):p.text(xx,yy,str(k+1),fontsize=4.42,ha="center",va="center")
        p.set_ylim(.515,1.046 if max(b)<1.016 else max(b)+.05);p.set_xlim(0,1)
        p.tick_params(labelbottom=j>=2,labelleft=j%2==0)
        p.text(.918,.418,d["keys"][j],ha="right",fontsize=7.43,transform=p.transAxes)
        for poz in [.43,.785]:
            p.axvline(poz,color=INK,lw=.623)
            closest=np.argmin(np.abs(a-poz))
            p.text(poz,.563,f"y={b[closest]:.2f}",ha="center",fontsize=5.55,bbox=dict(fc=PAPER,ec="#b13929",lw=.76,pad=1.45))
    ax.text(.818,-.082,d["xlabel"],fontsize=8.74,ha="center");ax.text(.611,.5,d["ylabel"],fontsize=8.43,rotation=90,va="center")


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


def paired(s):
    x=vector(s['x'],'横坐标')
    y=vector(s['y'],'纵坐标')
    if len(x)!=len(y):
        raise ValueError('横坐标和纵坐标长度不同')
    return x,y


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'leadTime': draw_leadTime,
}
EXAMPLE = sample_triangularTime
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
