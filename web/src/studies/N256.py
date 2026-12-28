"""N256 · 碳中和路径与系统成本
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-023-06180-8/figures/3

python N256.py --write-example demo.json
python N256.py --data demo.json --out result --format svg pdf png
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
ID = 'N256'
SEED = 256
PALETTE = ['#39ddfb', '#a9ffff', '#ecedea', '#f8c495', '#edaf09', '#d6cbff', '#ffff70', '#f29b67', '#bfbfbf']
SIZE = (12.58, 4.23)
PANELS = [
    ('a', 'powerPairs', (0.063, 0.254, 0.265, 0.677)),
    ('b', 'rolloutCost', (0.402, 0.254, 0.243, 0.677)),
    ('c', 'rolloutCost', (0.737, 0.254, 0.244, 0.677)),
]
MARKS = [[0.009, 0.98], [0.344, 0.98], [0.682, 0.98]]
DESIGN = {'font': 7.74}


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


def sample_transportCosts(rng):
    amounts = np.arange(1, 5) * 5 + 5
    heights = rng.dirichlet([1, 1, 5, 1, 1, 2, 1, 1, 1], 4) * amounts[:, None]
    a = np.repeat(heights, 2, axis=0)
    a[1::2] = a[1::2][:, [1, 0, 2, 3, 4, 5, 6, 7, 8]]
    tags = ['Offshore', 'Onshore', 'PV', 'Bioenergy', 'Nuclear', 'Hydro', 'Gas', 'Oil', 'Coal']
    doc = dict(a=dict(keys=tags, values=a, policies=['Optimal', 'Base'], years=[2030, 2040, 2050, 2060], ylabel='Total generation (PWh/year)'))
    for j in range(2):
        x = np.linspace(0, 23 if j == 0 else 377, 130)
        f = x / max(x)
        v = 2780 - 1620 * f ** 0.565
        if j:
            v = 2310 - 629 * f + 476 * f ** 2
        doc['bc'[j]] = dict(x=x, cost=v, lower=0.32 * v.min() * (1 - np.exp(-5 * f)), other=1826 * f ** 1.27 + 90, comparison=v - 1222 * f ** 1.416, dates=np.unique(np.r_[rng.choice(np.arange(3, 46), 12, replace=False), 54, 60, 77, 96, 119]), weights=np.geomspace(0.022, 1, 17), xlabel='Transmission cost' if not j else 'Plant cost', ylabel='Annual cost (billion)', key='Design')
    return doc


def draw_powerPairs(ax,d,i):
    x=group_positions([2]*len(d["years"]),.419)
    stack_matrix(ax,x,d["values"],d["keys"],PALETTE,.879,INK,.33)
    ax.set_xticks(x,d["policies"]*len(d["years"]),rotation=46,ha="right",fontsize=6.64)
    group_braces(ax,x,[2]*len(d["years"]),list(map(str,d["years"])),-.212,False,7.36)
    ax.set_ylim(top=np.max(np.sum(d["values"],axis=1))*1.276)
    ax.legend(loc="upper left",fontsize=6.42,ncols=2,handlelength=1.11,columnspacing=1.,handletextpad=.463,labelspacing=.389)
    axis_names(ax,d,8.37)


def draw_rolloutCost(ax,d,i):
    x=vector(d["x"]);y=vector(d["cost"]);lo=vector(d["lower"])
    ax.fill_between(x,0,lo,fc="#cdcefb",lw=0);ax.fill_between(x,lo,y,fc="#e2e2e3",lw=0)
    ax.plot(x,y,color="blue",lw=1.34,label=d["key"])
    ax.plot(x,lo,color="red",lw=1.19)
    if i==2:
        ax.plot(x,d["comparison"],c="blue",lw=.947,ls="--",label="Alternative")
        ax.plot(x,np.array(d["other"])*.33,c="red",lw=.88,ls="--")
    k=np.asarray(d["dates"]);w=vector(d["weights"])
    m=ax.scatter(x[k],y[k],s=17+48*w,c=w,cmap="winter_r",ec=PAPER,lw=.33,zorder=4)
    inset_bar(ax,m,[.763,.767,.019,.184] if i==1 else [.176,.162,.017,.271],6.06,"vertical")
    ax.set_ylim(0,max(y)*1.261);ax.set_xlim(x[0],x[-1])
    ax.text(.502,.379,"Capture costs",transform=ax.transAxes,fontsize=7.68,ha="center")
    ax.text(.963,.044,"Generation",transform=ax.transAxes,fontsize=7.59,ha="right")
    for xx,yy,hx,hy,t in [(x[k[1]],y[k[1]],.195,.826,"Start"),(x[k[-1]],y[k[-1]],.819,.523 if i==1 else .764,"End")]:
        ax.annotate(t,(xx,yy),xytext=(hx,hy),textcoords="axes fraction",fontsize=7.74,ha="center",
                  arrowprops=dict(arrowstyle="->",color=INK,lw=.739),bbox=dict(fc=PAPER,lw=0,alpha=.76,pad=1.28))
    ax.legend(loc="upper left" if i==1 else "upper right",fontsize=7.26)
    axis_names(ax,d,8.32)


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


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


DRAW = {
    'powerPairs': draw_powerPairs,
    'rolloutCost': draw_rolloutCost,
}
EXAMPLE = sample_transportCosts
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
