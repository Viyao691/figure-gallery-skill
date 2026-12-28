"""N329 · 热驱动制冷的机械联动
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41560-026-02122-6/figures/1

python N329.py --write-example demo.json
python N329.py --data demo.json --out result --format svg pdf png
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
ID = 'N329'
SEED = 329
PALETTE = ['#D9F3FD', '#EEA982', '#D05C1C', '#0070C0']
SIZE = (12.559, 9.703)
PANELS = [
    ('a', 'actuatorLink', (0.011, 0.648, 0.57, 0.319)),
    ('b', 'actuatorBuild', (0.011, 0.058, 0.56, 0.536)),
    ('c', 'loopStress', (0.657, 0.712, 0.31, 0.241)),
    ('d', 'actuatorStates', (0.618, 0.034, 0.372, 0.559)),
]
MARKS = [[0.008, 0.996], [0.007, 0.627], [0.612, 0.996], [0.614, 0.625]]
DESIGN = {}


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def plate_rect(ax,box,label="",fc=PAPER,ec=INK,fs=8.23,lw=.71,r=.0,tc=INK,bold=False,z=2,rotation=0,pattern="-"):
    x,y,w,h=box
    style=dict(fc=fc,ec=ec,lw=lw,zorder=z,ls=pattern)
    if r<0:a=patches.Ellipse((x+w/2,y+h/2),w,h,**style)
    elif r==0:a=patches.Rectangle((x,y),w,h,**style)
    else:a=patches.FancyBboxPatch((x,y),w,h,boxstyle=f"round,pad=0,rounding_size={r}",**style)
    ax.add_patch(a)
    if label:
        ax.text(x+.5*w,y+.5*h,label,fontsize=fs,color=tc,ha="center",va="center",rotation=rotation,
                weight="bold" if bold else "normal",zorder=z+.4,linespacing=1.16)
    return a


def wire(ax,pts,c=INK,lw=.851,head=6.53,ls="-",z=3,bend=0,alpha=1):
    v=np.asarray(pts,float)
    if len(v)>2 or not head:
        ax.plot(*(v[:-1] if head else v).T,color=c,lw=lw,ls=ls,zorder=z,alpha=alpha)
    if head:
        ax.add_patch(patches.FancyArrowPatch(v[-2],v[-1],connectionstyle=f"arc3,rad={bend}",arrowstyle="-|>",
                    mutation_scale=head,shrinkA=.0,shrinkB=.413,color=c,lw=lw,zorder=z,ls=ls,alpha=alpha))


def sheet_note(ax,x,y,s,fs=8.41,c=INK,b=False,ha="center",va="center",rot=0,ital=False,z=4,**kw):
    return ax.text(x,y,s,fontsize=fs,color=c,ha=ha,va=va,rotation=rot,style="italic" if ital else "normal",
                  weight="bold" if b else "normal",zorder=z,**kw)


def drawing_board(ax,w,h):
    """制图坐标以左下为原点。矢量图元共享等比例坐标，字号另用点指定。"""
    schematic(ax)
    ax.set(xlim=(0,w),ylim=(0,h))
    ax.set_aspect("equal",adjustable="box")


def shape_fill(ax,v,fc,ec="none",lw=.58,z=2,alpha=1,ls="-"):
    a=patches.Polygon(v,closed=True,fc=fc,ec=ec,lw=lw,zorder=z,alpha=alpha,linestyle=ls,joinstyle="round")
    ax.add_patch(a)
    return a


def slanted_slab(ax,x,y,w,h,c,b=.183,t=6,edge="none",z=2):
    v=np.array([[x,y],[x+w*.386,y-b*w*.386],[x+w,y+h],[x+w*.678,y+h+b*w*.315]])
    for j in range(2):
        q=v[j:j+2];shape_fill(ax,[*q,*(q[::-1]-[0,t])],blend(c,INK,.42-.27*j),edge,.44,z+.025)
    shape_fill(ax,v,c,edge,.576,z+.058)


def broad_tip(ax,x,y,h,c,w=6,z=3.23):
    tip=min(abs(h)*.395,w*1.87);v=y+h-np.sign(h)*tip
    shape_fill(ax,[(x,y+h),(x-w,v),(x-w*.438,v),(x-w*.438,y),(x+w*.438,y),(x+w*.438,v),(x+w,v)],c,z=z)


def sample_actuation(rng):
    t = np.linspace(0.0, 1.0, 81)
    seq = []
    for j in range(2):
        width = 0.38
        v = 1 / (1 + np.exp(-25 * (t - 0.5 - width * 0.64)))
        x = np.r_[t, t[::-1]]
        y = np.r_[v, 1 - v] + np.r_[t, t[::-1]] * 0.196
        seq.append(dict(x=x + j * 1.274, y=y + j * 0.236))
    return dict(a=dict(tags=['Thermal actuation unit', 'Cooling unit', 'Heat sink', 'Coupling', 'Heat source', 'Heating', 'Cooling'], gap=19), b=dict(tags=['Actuator film', 'Coupling', 'Refrigerant film', 'Heater', 'Cooler', 'Actuator 1', 'Actuator 2'], span=[1, 0.963]), c=dict(series=seq, titles=['Superelasticity', 'Shape memory'], xlabel='Temperature / strain', ylabel='Stress'), d=dict(shift=[0, 5, 36, 38], state=[0, 1, 2, 3]))


def cross_bar(ax,x,y,s,shift,mode,labels=None,gap=19):
    red="#cc4c18";blue="#0076b7";steel="#929292"
    def bar(a,b,w,h,c,txt=""):
        plate_rect(ax,[x+a*s,y+b*s,w*s,h*s],txt,c,"#6f6f6f",8.574,lw=.464,z=2.57)
    bar(0,0,342,7,"#777777" if mode in [0,3] else "#c32726")
    for u in [-5,339]:
        bar(u,-9,7,27,"#c5c5c5")
        for k in range(4):wire(ax,[(x+s*u,y+s*(-6+k*6)),(x+s*(u-6),y+s*(-11+k*6))],INK,.624,0)
    bar(194+shift,-10,34,26,"#b7b7b7")
    a=3 if mode==2 else gap;b=3 if mode==1 else gap;c=5 if mode==3 else gap
    bar(8,5+a,171,17,"#efaa7c" if not labels else red,labels[2] if labels else "")
    bar(253,4+b,79,15,"#f5b181" if not labels else red,labels[2] if labels else "")
    bar(253,-17-c,79,15,"#96d7fd" if not labels else blue,labels[4] if labels else "")
    for q in [250,333]:bar(q,-18-c,3,40+b+c,"#d2d2d4")
    if labels:
        for a,b,k in [(211,26,3),(88,-36,5),(289,-12,6)]:sheet_note(ax,x+a*s,y+b*s,labels[k],8.612)
    if mode:
        for u in ([267,288,310] if mode in (1,3) else [38,85,133]):
            broad_tip(ax,x+u*s,y+6*s,s*(-21 if mode==3 else 21),blue if mode==3 else "#ee4319",6.54*s)


def draw_actuatorLink(ax,d,i):
    drawing_board(ax,378,157)
    plate_rect(ax,[0,0,229,157],fc="#feeee7",ec="none",z=.06)
    plate_rect(ax,[229,0,149,157],fc="#d9f3fb",ec="none",z=.06)
    for j,x in enumerate([108,296]):
        sheet_note(ax,x,137,d["tags"][j],10.572)
        broad_tip(ax,x-77+j*35,125,25,"#da4928" if not j else "#228bb5",8)
    cross_bar(ax,18,58,1,0,0,d["tags"],d["gap"])


def draw_actuatorStates(ax,d,i):
    drawing_board(ax,344,399)
    for j,k in enumerate(d["state"]):
        cross_bar(ax,32,350-98*j,.885,d["shift"][j],k)
        sheet_note(ax,15,378-98*j,f"({j+1})",9.626)


def draw_loopStress(ax,d,i):
    for j,s in enumerate(d["series"]):
        c="#1a6eee" if not j else "#df3710"
        x,y=paired(s)
        ax.plot(x,y,c=c,lw=1.068);ax.plot(x+.052,y-.044,c=c,ls=":",lw=.987)
        ax.text(.222+j*.521,1.051,d["titles"][j],ha="center",transform=ax.transAxes,fontsize=9.191)
    ax.set_xticks([]);ax.set_yticks([]);axis_names(ax,d,9.64)


def draw_actuatorBuild(ax,d,i):
    drawing_board(ax,397,261);t=d["tags"]
    for j,(x,y,c) in enumerate([(14,98,"#d9651e"),(169,154,"#2182ca")]):
        r=184*d["span"][j]
        for u in (27,98):
            wire(ax,[(x+u-14,y+38),(x+u+47,y-55)],"#575657",18.143,0,z=1.151)
            wire(ax,[(x+u-14,y+38),(x+u+47,y-55)],"#b0b0b0",12.537,0,z=1.193)
        slanted_slab(ax,x,y,r,52,"#afb3b6",z=1.72)
        slanted_slab(ax,x+15,y+16,.727*r,46,c,z=2.038)
        sheet_note(ax,x+75,y+31,t[j+3],9.668,rot=27)
        wire(ax,[(x+65,y+27),(x+65,223)],INK,.794,0,z=3.73)
        sheet_note(ax,x+65,236,t[j*2],9.014)
        sheet_note(ax,x+128,y-72,t[j+5],9.422)
    wire(ax,[(14+184*d["span"][0]*.79,129),(190,153)],INK,4.849,0,z=2.951)
    sheet_note(ax,164,173,t[1],8.592,bbox=dict(fc=PAPER,ec="none",pad=.43))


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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


DRAW = {
    'actuatorBuild': draw_actuatorBuild,
    'actuatorLink': draw_actuatorLink,
    'actuatorStates': draw_actuatorStates,
    'loopStress': draw_loopStress,
}
EXAMPLE = sample_actuation
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
