"""N302 · 人驾与自动驾驶的混合车队
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-62597-x/figures/1

python N302.py --write-example demo.json
python N302.py --data demo.json --out result --format svg pdf png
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
ID = 'N302'
SEED = 302
PALETTE = ['#DAE8CD', '#6E8918', '#92D050', '#7030A0']
SIZE = (12.58, 7.175)
PANELS = [
    ('a', 'platoonMap', (0.01, 0.04, 0.98, 0.949)),
]
MARKS = [[]]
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


def light_orb(ax,x,y,r,c,ry=None,edge=None,z=3,steps=5):
    if ry is None:ry=r
    for j in range(steps):
        q=j/steps
        ax.add_patch(patches.Ellipse((x-.229*r*q,y+.314*ry*q),2*r*(1-.813*q),2*ry*(1-.813*q),
                    ec=(edge if edge is not None else blend(c,INK,.31)) if j==0 else "none",lw=.354,fc=blend(c,PAPER,.835*q**1.74),
                    zorder=z+.012*j))


def sample_platoonMap(rng):
    t = np.linspace(0, 50, 154)
    trace = 7 + 5.716 * np.exp(-((t - 4) / 6) ** 2) - 6.803 * np.exp(-((t - 17) / 4) ** 2) + 0.966 * np.sin(t * 0.31)
    return dict(a=dict(fleet=[True, False, True, False, False, True], interval=[2, 6], sensor=[False, False, False], time=t, velocity=[trace + rng.normal(0, 0.693, len(t)) for _ in range(6)], names=['Human driven', 'Connected'], inputs=['Controller\nand sensors', 'Control by\nhuman drivers', 'Follow\ncontrol law', 'Variable\nresponse', 'Communication lag', 'No sensor lag'], findings=['Direction', 'Braking and\nacceleration', 'Traffic\noscillation', 'Speed (m/s) vs time (s)', 'Selected sub-platoon']))


def car_profile(ax,x,y,r,tone,signal=False):
    def line(v,c=INK,w=.603,z=3.251):wire(ax,np.array(v)*r+[x,y],c,w,0,z=z)
    def poly(v,c,z=3):shape_fill(ax,np.array(v)*r+[x,y],c,blend(c,INK,.34),.43,z)
    plate_rect(ax,[x-r,y-.085*r,2.05*r,.154*r],fc="#a0a0aa",ec="none",r=-1,z=2.693)
    poly([[-1,.19],[-.907,.438],[-.739,.512],[-.503,.655],[.173,.65],[.551,.464],[.888,.409],
          [1,.206],[.953,.125],[-.916,.114]],tone)
    poly([[-.72,.467],[-.456,.609],[.142,.606],[.444,.449]],"#354756",3.11)
    line([[-.16,.642],[-.115,.454]],tone,1.49)
    line([[-.936,.349],[.873,.292]],PAPER,.814)
    line([[-.22,.448],[-.213,.166],[.397,.166],[.391,.429]],blend(tone,INK,.233),.527)
    for u in (-.621,.623):
        light_orb(ax,x+u*r,y+.128*r,.18*r,"#17222c",z=3.32,steps=3)
        light_orb(ax,x+u*r,y+.128*r,.113*r,"#8b99a4",z=3.47,steps=3)
    if signal:
        line([[-.238,.652],[-.238,.852]],INK,.853)
        for s in (.143,.273):
            for k in (0,180):
                ax.add_patch(patches.Arc((x-.238*r,y+.852*r),s*r,s*r,theta1=k-43,theta2=k+43,lw=.61,zorder=4))


def draw_platoonMap(ax,d,i):
    drawing_board(ax,705,394)
    tags=d["findings"];green="#a3c861";purple="#753298"
    for j,(x,y,w,h,c) in enumerate([(1,207,358,186,PAPER),(364,207,340,186,"#edf5fa"),(1,1,703,201,"#e0f3ff")]):
        plate_rect(ax,[x,y,w,h],fc=c,ec="#bcbbce" if j<2 else "none",r=7)
        sheet_note(ax,x+13,y+h-11,"abc"[j],12.56,b=True)
    for j,x in enumerate([124,230]):
        a=d["inputs"];sgn=2*j-1
        plate_rect(ax,[x-50,334,100,48],a[j],"#e4e6fa","none",9.381,r=9,bold=True)
        plate_rect(ax,[x-42,267,84,52],d["names"][1-j],"#fff0c5","#c2c2c2",9.016,r=-1,bold=True)
        plate_rect(ax,[x+sgn*85-36,271,72,43],a[2+j],"#efdfdc","none",9.057,r=7,bold=True)
        plate_rect(ax,[x-50,216,100,30],a[4+j],"#dbdcdf","none",8.54,bold=True)
        for p,q in [((x,331),(x,319)),((x,248),(x,266)),((x+sgn*42,292),(x+sgn*49,292))]:wire(ax,[p,q],"#c72326",1.31,7.45)
    t=["#a6d4f5","#ffbc94"]
    for box in [[387,340,253,50],[381,211,189,115],[146,14,348,86],[524,11,174,88]]:
        plate_rect(ax,box,fc="#fff9e3" if box[1] in (14,211) else "#f2f8e9",ec=green,lw=1.112,r=3,pattern="--")
    for j,k in enumerate(d["sensor"]):
        car_profile(ax,427+j*83,354,31,t[k],k)
    wire(ax,[(640,364),(661,364)],INK,.933,7.51)
    sheet_note(ax,670,347,tags[0],8.717)
    a=subpanel(ax,[413/705,241/394,126/705,76/394],6.33,True,4)
    for j,y in enumerate(d["velocity"]):a.plot(d["time"],y,color=["#356acc","#ffbe00","#cd2426","#854cca"][j%4],lw=.395)
    sheet_note(ax,475,218,tags[3],9.92,b=True)
    for j in range(2):
        plate_rect(ax,[592,274-58*j,88,47],tags[j+1],"#d5e1e5","#518295",9.249,r=4,bold=True)
        car_profile(ax,556,70-j*42,26,t[j],bool(j))
        sheet_note(ax,641,80-j*42,d["names"][j],8.79,b=True)
    for p,q in [((488,339),(488,328)),((572,294),(590,294)),((636,272),(636,266))]:wire(ax,[p,q],"#cf1323",1.297,7.432)
    start,end=d["interval"];fleet=d["fleet"]
    if not 0<=start<end<=len(fleet):raise ValueError("子队列索引按左闭右开填写")
    for j,row in enumerate([fleet,fleet[start:end]]):
        x=77 if not j else 157;w=485 if not j else 329;y=129 if not j else 44;pitch=w/len(row)
        plate_rect(ax,[x,y-2,w,6],fc="#b7bdc5",ec="none")
        for k,key in enumerate(row):car_profile(ax,x+pitch*(k+.5),y+5,min(30,pitch*.411),t[int(key)],key)
        sheet_note(ax,x-28,y+14,["(I)","(II)"][j],12.755,b=True)
        if not j:
            for a,b,c in [(0,len(row),"#bdbec9"),(start,end,purple)]:
                plate_rect(ax,[x+a*pitch,y-8,(b-a)*pitch,58],fc="none",ec=c,lw=1.369,pattern="-.")
            for a,b in [(x+pitch*(start+.5),213),(x+pitch*(end-.5),457)]:
                wire(ax,[(a,119),(b,101)],"#608719",2.266,9.635)
    wire(ax,[(579,147),(620,147)],"#66932b",2.12,11.35)
    sheet_note(ax,598,130,tags[0],8.0)
    sheet_note(ax,318,25,tags[4],10.024,b=True)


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


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'platoonMap': draw_platoonMap,
}
EXAMPLE = sample_platoonMap
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
