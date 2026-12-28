"""N270 · 导体排布与响应曲面
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-71221-5/figures/3

python N270.py --write-example demo.json
python N270.py --data demo.json --out result --format svg pdf png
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
ID = 'N270'
SEED = 270
PALETTE = ['#07026f', '#8ad6ea', '#dc103b', '#1338ff', '#087856']
SIZE = (11.8, 9.41)
PANELS = [
    ('a', 'twinStacks', (0.078, 0.815, 0.357, 0.144)),
    ('b', 'twinStacks', (0.581, 0.815, 0.353, 0.144)),
    ('c', 'twinStacks', (0.078, 0.594, 0.357, 0.144)),
    ('d', 'twinStacks', (0.581, 0.594, 0.353, 0.144)),
    ('e', 'stepCurtains', (0.019, 0.064, 0.459, 0.409)),
    ('f', 'capBars', (0.525, 0.067, 0.429, 0.397)),
]
MARKS = [[0.009, 0.989], [], [], [], [0.01, 0.457, 'b'], [0.527, 0.466, 'c']]
DESIGN = {'proj': {'stepCurtains': '3d', 'capBars': '3d'}, 'font': 8.6}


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


def sample_powerSweep(rng):
    doc = {}
    headings = ['Round stacked', 'Square stacked', 'Round wall-mounted', 'Square wall-mounted']
    for j, name in enumerate(headings):
        n = [11, 12, 8, 9][j]
        x = np.arange(n)
        per = [222, 108 if j < 2 else 11, 99 if j != 1 else 71]
        mat = per / (1 + 0.0022 * x[:, None])
        t = (85 if j >= 2 else 133) - [3, 3, 21, 33][j] * (1 - np.exp(-x / (1.51 + j * 0.12)))
        doc['abcd'[j]] = dict(bars=mat, positions=np.round((x + 1) * 10 if j == 2 else 0.4 + x * (0.1 if j != 3 else 0.2), 3), temp=[t, t * 0.431], labels=['AC core', 'AC shield', 'DC loss', 'AC temp.', 'DC temp.'], title=name, xlabel='Angle (°)' if j == 2 else 'Spacing (m)', ylabel='Loss (W/m)', second='Temperature (°C)')
    pos = np.arange(12) / 11
    v = np.array([1280, 1385, 1498, 1794, 2493, 2568, 2612, 2696])[:, None] * (1 - (0.146 * np.arange(8)[::-1, None] / 7 + 0.031) * pos)
    doc['e'] = dict(position=pos, capacity=v, labels=names(len(v), 'Case '), axes=['Plan', 'Position (m)', 'Capacity (A)'])
    x = np.arange(4.5, 6.4, 0.5)
    y = np.arange(1.0, 1.66, 0.2)
    u, w = np.meshgrid(x, y)
    height = 4359 + 49 * (u - 4.5) - 107 * (w - 1.33) + 25 * np.cos(4 * w + u)
    doc['f'] = dict(x=x, y=y, top=height, bottom=np.stack([923 + 39 * np.cos(w * u), 344 + 23 * np.sin(w + u)]), names=['Core loss', 'Shield loss'], unit='W/m', axes=['Length (m)', 'Height (m)', 'Capacity (A)'])
    return doc


def draw_twinStacks(ax,d,i):
    mat=np.asarray(d["bars"],float);pos=vector(d["positions"]);x=np.arange(len(pos))
    if mat.shape!=(len(x),3):raise ValueError("每个参数位置填写两组共三项柱高")
    h=d["labels"]
    stack_matrix(ax,x-.206,mat[:,:2],h[:2],PALETTE[:2],.387,edge=PAPER,lw=.11)
    ax.bar(x+.211,mat[:,2],width=.367,color=color(2),label=h[2])
    ax.grid(which="both",color="#b8b8b8",lw=.453,alpha=.69);ax.set_axisbelow(False)
    ax.set_xticks(x[::2],[f"{v:g}" for v in pos[::2]])
    ax.spines[:].set_visible(True)
    a=ax.twinx();a.spines[:].set_visible(False)
    for j,series in enumerate(d["temp"]):
        a.plot(x,series,c=color(3+j),lw=1.15,marker="os"[j],ms=2.49,ls="-" if not j else "--",label=h[3+j])
    a.set_ylim(*tight_limits(d["temp"],.092))
    a.tick_params(labelsize=8.46,pad=1.6);a.yaxis.set_major_locator(MaxNLocator(4));a.set_ylabel(d["second"],fontsize=9.13,labelpad=2)
    axis_names(ax,dict(d,pad=2.51),9.33)
    if i==2:
        pairs=[q.get_legend_handles_labels() for q in (ax,a)]
        ax.legend(pairs[0][0]+pairs[1][0],pairs[0][1]+pairs[1][1],loc="upper center",ncols=5,
                  fontsize=8.64,bbox_to_anchor=(.697,-.351),columnspacing=1.26,handletextpad=.43)


def grid3(ax,labels,angle,ratio,zoom=1.07,fs=7.43,pad=1.24):
    ax.view_init(elev=angle[0],azim=angle[1])
    ax.set_box_aspect(ratio,zoom=zoom)
    for j,(t,name) in enumerate(zip((ax.xaxis,ax.yaxis,ax.zaxis),labels)):
        t.set_major_locator(MaxNLocator(4 if j<2 else 3));t.set_label_text(name,fontsize=fs+.61);t.labelpad=pad
        t.set_tick_params(labelsize=fs,pad=-1.63,length=2.1)
        t.pane.set_facecolor("#f6f6f6")
        t._axinfo["grid"].update(color="#c6c6c6",linewidth=.51)


def draw_stepCurtains(ax,d,i):
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    from matplotlib import colormaps
    pos=vector(d["position"]);a=np.asarray(d["capacity"],float)
    if a.shape!=(len(d["labels"]),len(pos)):raise ValueError("阶梯图行是情景，列是测点")
    grid3(ax,d["axes"],(26,-103),(1.89,1.023,.945),1.23,8.16,1.09)
    floor=min(0,a.min());ax.set_zlim(floor,a.max()*1.052)
    for j,series in enumerate(a):
        c=colormaps["turbo"](.02+.824*j/(len(a)-1 or 1))
        y=np.repeat(pos,2)[1:];z=np.repeat(series,2)[:-1];x=np.repeat(j,len(y))
        ax.plot(x,y,z,color=c,lw=1.46);ax.scatter(np.repeat(j,len(pos)),pos,series,c=[c],s=6.06,lw=0)
        vertices=[(j,y[0],floor)]+list(zip(x,y,z))+[(j,y[-1],floor)]
        ax.add_collection3d(Poly3DCollection([vertices],facecolors=[c],edgecolors="none",alpha=.163))
        for k in (0,-1):ax.text(j,pos[k],series[k]+.045*a.max(),"%.0f"%series[k],color=c,fontsize=7.11,ha="center")
    ax.set_xticks(range(len(a)),d["labels"],rotation=-63,ha="left",fontsize=7.39)
    ax.set_xlim(-.49,len(a)-.52);ax.set_xlabel("")


def draw_capBars(ax,d,i):
    x=vector(d["x"]);y=vector(d["y"]);top=np.asarray(d["top"]);base=np.asarray(d["bottom"])
    u,v=np.meshgrid(x,y)
    if u.shape!=top.shape or base.shape[1:]!=u.shape:raise ValueError("曲面网格与柱阵行列不匹配")
    grid3(ax,d["axes"],(19,-48),(1.26,1,.82),1.21,8.06,1)
    dx=min(np.diff(x))*.446;dy=min(np.diff(y))*.43
    ax.computed_zorder=False
    if (base<0).any():raise ValueError("分项损耗应非负")
    scale=max(1,base.sum(axis=0).max())
    low,high=tight_limits(top,.077)
    plane=.69+.246*(top-low)/(high-low)
    floor=np.zeros_like(top)
    for j,source in enumerate(base):
        row=.381*source/scale
        c=["#4544c7","#32c8c8"][j]
        ax.bar3d((u-dx/2).ravel(),(v-dy/2).ravel(),floor.ravel(),dx,dy,row.ravel(),color=c,
                 edgecolor="#172666",linewidth=.214,alpha=.93,zorder=j+2,shade=True)
        floor=floor+row
    ax.plot_surface(u,v,plane,cmap="viridis",edgecolor=INK,lw=.446,alpha=.955,shade=False,zorder=7)
    ax.contour(u,v,plane,levels=7,colors=INK,linewidths=.51,zorder=8)
    for j in [0,-1]:
        for k in [0,-1]:ax.text(u[j,k],v[j,k],plane[j,k]+.03,"%.0f"%top[j,k],fontsize=7.28,ha="center",weight="bold",zorder=9)
    ax.set_zlim(0,1.02);ax.set_zlabel("")
    ax.set_zticks([0,.1905,.381,.69,.936],["0","%.0f"%(scale*.5),"%.0f"%scale,"%.0f"%low,"%.0f"%high])
    ax.text2D(.5,1.066,d["axes"][-1]+"    /    Bars ("+d["unit"]+")",ha="center",fontsize=8.26,transform=ax.transAxes)
    ax.text2D(1.205,.697,"Top",fontsize=7.33,transform=ax.transAxes,rotation=90)
    ax.text2D(1.205,.377,"Bars",fontsize=7.33,transform=ax.transAxes,rotation=90)
    for j,t in enumerate(d["names"]):
        ax.text2D(.184+.509*j,.989,"■   "+t,transform=ax.transAxes,fontsize=7.74,color=["#4544c7","#128989"][j])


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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


DRAW = {
    'capBars': draw_capBars,
    'stepCurtains': draw_stepCurtains,
    'twinStacks': draw_twinStacks,
}
EXAMPLE = sample_powerSweep
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
