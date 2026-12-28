"""N328 · 光伏组件的昼夜散热
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-023-38081-9/figures/1

python N328.py --write-example demo.json
python N328.py --data demo.json --out result --format svg pdf png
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
ID = 'N328'
SEED = 328
PALETTE = ['#FF0000', '#6CBAB5', '#447975', '#C58B64']
SIZE = (12.35, 7.856)
PANELS = [
    ('a', 'layerExplode', (0.018, 0.516, 0.522, 0.452)),
    ('b', 'plateProfile', (0.61, 0.585, 0.363, 0.323)),
    ('c', 'heatFlux', (0.015, 0.049, 0.537, 0.411)),
    ('d', 'heatFlux', (0.597, 0.049, 0.392, 0.411)),
]
MARKS = [[0.008, 0.994], [0.565, 0.994], [0.008, 0.493], [0.566, 0.493]]
DESIGN = {'letter': 12.344}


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


def light_orb(ax,x,y,r,c,ry=None,edge=None,z=3,steps=5):
    if ry is None:ry=r
    for j in range(steps):
        q=j/steps
        ax.add_patch(patches.Ellipse((x-.229*r*q,y+.314*ry*q),2*r*(1-.813*q),2*ry*(1-.813*q),
                    ec=(edge if edge is not None else blend(c,INK,.31)) if j==0 else "none",lw=.354,fc=blend(c,PAPER,.835*q**1.74),
                    zorder=z+.012*j))


def slanted_slab(ax,x,y,w,h,c,b=.183,t=6,edge="none",z=2):
    v=np.array([[x,y],[x+w*.386,y-b*w*.386],[x+w,y+h],[x+w*.678,y+h+b*w*.315]])
    for j in range(2):
        q=v[j:j+2];shape_fill(ax,[*q,*(q[::-1]-[0,t])],blend(c,INK,.42-.27*j),edge,.44,z+.025)
    shape_fill(ax,v,c,edge,.576,z+.058)


def broad_tip(ax,x,y,h,c,w=6,z=3.23):
    tip=min(abs(h)*.395,w*1.87);v=y+h-np.sign(h)*tip
    shape_fill(ax,[(x,y+h),(x-w,v),(x-w*.438,v),(x-w*.438,y),(x+w*.438,y),(x+w*.438,v),(x+w,v)],c,z=z)


def sample_coolingPanel(rng):
    t = np.linspace(0, 1, 81)
    y = 0.471 * (1 - np.exp(-24 * t)) + 0.413 / (1 + np.exp(-49 * (t - 0.486)))
    y *= np.minimum(1, np.maximum(0, 1 - t) * 7.531)
    doc = dict(a=dict(names=['PV cell', 'Zeolite layer', 'Water layer', 'Salt', 'Cooling unit', 'Day', 'Night', 'Cyclic cooling'], layers=['#504d4e', '#c3875a', '#d4d4df', '#98edee'], spacing=19.3), b=dict(x=t, power=y, spans=[[0.163, 0.377], [0.551, 0.79]], labels=['Latent cooling', 'Reaction cooling'], xlabel='Time', ylabel='Cooling power'))
    for j in range(2):
        doc['cd'[j]] = dict(inward=j == 0, n=5, molecules=8, labels=['Heat input', 'Heat release', 'Internal heat flux', 'Water desorption', 'Water adsorption', 'Top layer', 'Porous layer', 'Solution'])
    return doc


def draw_layerExplode(ax,d,i):
    drawing_board(ax,342,193);t=d["names"]
    for j,c in reversed(list(enumerate(d["layers"]))):
        h=43+(3-j)*min(27,d["spacing"])
        slanted_slab(ax,9,h,172,43,c,z=2.74-.174*j)
        if j:
            wire(ax,[(175,h+45),(220,188-19*j),(238,188-19*j)],"#a0a0a0",.635,0,z=1.633)
            sheet_note(ax,245,188-19*j,t[j],9.871,ha="left")
    sheet_note(ax,41,176,t[0],11.107)
    wire(ax,[(65,176),(96,176),(112,116)],INK,.657,0)
    plate_rect(ax,[235,118,97,65],fc="none",ec="#898989")
    broad_tip(ax,266,118,-17,"#071cdb",5.3)
    sheet_note(ax,260,94,t[4],10.552,"#1833c0")
    plate_rect(ax,[183,8,153,77],fc="none",ec="#314cb5")
    for k in (0,1):
        x=192+71*k
        sheet_note(ax,x+13,76,t[k+5],8.75)
        for j,c in enumerate(d["layers"]):plate_rect(ax,[x,58-j*6,66,6],fc=c,ec="none")
        broad_tip(ax,x+37,28,46,"#1f71e9")
        broad_tip(ax,x+54,69,-40,"#ea3e3b")
    sheet_note(ax,260,17,t[7],9.768)


def draw_plateProfile(ax,d,i):
    a=vector(d["x"]);v=vector(d["power"])
    if len(a)!=len(v) or not np.all(np.diff(a)>0):raise ValueError("时间递增，功率与时间对应")
    ax.plot(a,v,c=INK,lw=1.448)
    ax.set_xticks([]);ax.set_yticks([]);ax.margins(x=0,y=.223)
    ax.plot(1,0,">",c=INK,transform=ax.transAxes,clip_on=False)
    ax.plot(0,1,"^",c=INK,transform=ax.transAxes,clip_on=False)
    axis_names(ax,d,11.781)
    for j,(x0,x1) in enumerate(d["spans"]):
        c=["#ee1320","#182bce"][j];y=np.interp([x0,x1],a,v);offset=(2*j-1)*np.ptp(v)*.131
        h=y.mean()+offset
        ax.vlines([x0,x1],y,h+offset*.411,colors=c,lw=1.096)
        wire(ax,[(x0,h),(x1,h)],c,1.072,8.565)
        wire(ax,[(x1,h),(x0,h)],c,1.072,8.565)
        ax.text((x0+x1)/2,h+offset*.96,d["labels"][j],color=c,ha="center",va="center",fontsize=10.446)


def water_token(ax,x,y,r=5):
    light_orb(ax,x,y,r,"#cb0305",z=4.632)
    for j in (-1,1):light_orb(ax,x+j*.701*r,y-.55*r,.642*r,"#eeeeee",z=4.99)


def draw_heatFlux(ax,d,i):
    drawing_board(ax,336 if i==2 else 254,181)
    t=d["labels"];s=d["inward"];c="#ee090f";g="#b79001"
    plate_rect(ax,[3,128,244,9],fc="#5b575a",ec="none")
    sheet_note(ax,125,171,t[0 if s else 1],12.671,c)
    for x in np.linspace(41,210,int(d["n"])):
        broad_tip(ax,x,162 if s else 139,-23 if s else 23,c,7)
        broad_tip(ax,x,125 if s else 102,-23 if s else 23,g,7)
    sheet_note(ax,125,88,t[2],11.546,"#85730c",True)
    plate_rect(ax,[3,6,244,59],fc=PAPER,ec=INK)
    plate_rect(ax,[3,57,244,8],fc="#e89464",ec="none")
    plate_rect(ax,[3,6,244,16],fc="#71b3ae",ec="none")
    for k,x in enumerate(np.linspace(15,234,int(d["molecules"]))):
        t1=np.linspace(0,1,27);y=54-27*t1 if s else 22+27*t1
        wire(ax,np.c_[x+2*np.sin(17*t1+k),y],INK,.872,6.987)
        water_token(ax,x,y[-1],5.752)
    sheet_note(ax,126,41 if s else 30,t[3 if s else 4],10.981,b=True,z=5.318,bbox=dict(fc="#ffffffda",ec="none",pad=.99))
    if i==2:
        for j,h in enumerate([133,61,14]):
            wire(ax,[(229,h),(246,h+12),(265,h+12)],INK,.768,0)
            sheet_note(ax,268,h+12,t[5+j],8.362,ha="left")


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
    'heatFlux': draw_heatFlux,
    'layerExplode': draw_layerExplode,
    'plateProfile': draw_plateProfile,
}
EXAMPLE = sample_coolingPanel
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
