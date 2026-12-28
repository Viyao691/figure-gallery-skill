"""N357 · 云端控制与混合车队
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-62597-x/figures/2

python N357.py --write-example demo.json
python N357.py --data demo.json --out result --format svg pdf png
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
ID = 'N357'
SEED = 357
PALETTE = ['#E2F0D9', '#C00000', '#D14444', '#843C0C']
SIZE = (12.527, 7.422)
PANELS = [
    ('a', 'cloudCars', (0.007, 0.041, 0.986, 0.951)),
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


def ruffle_disc(ax,x,y,r,c,n=9,amp=.113,ratio=1,ec=None,z=1.2):
    t=np.linspace(0,2*np.pi,141)
    f=r*(1+amp*(np.cos(n*t+.7)+.61*np.cos(5*t)))
    v=np.c_[f*np.cos(t),ratio*f*np.sin(t)]
    for j in range(6):
        q=j*.14
        shape_fill(ax,v*(1-q)+[x,y],blend(c,PAPER,.874*q),ec if ec is not None and not j else "none",.48,z+.036*j)


def system_glyph(ax,x,y,r,c,mode,z=3):
    """用局部单位绘制文档、终端、工具及流程符号。"""
    def xy(dx,dy):return (x+r*dx,y+r*dy)
    def seg(*v,width=.85,tone=c):wire(ax,[xy(*p) for p in v],tone,width,0,z=z+.525)
    def box(dx,dy,w,h,fc=PAPER,ec=c,curve=.0,level=z,lw=.873):
        plate_rect(ax,[*xy(dx,dy),r*w,r*h],fc=fc,ec=ec,r=curve*r,z=level,lw=lw)
    if mode in ("doc","multi","code","stats"):
        for j in range(2 if mode=="multi" else 0,-1,-1):
            box(-.71-.18*j,-.983-.18*j,1.411,1.89,level=z-.124*j)
        for k in range(6):
            if mode=="stats":box(-.51+k*.163,-.798,.106,[.46,1.08,.82,.34,.68,1.358][k],c,"none",level=z+.631)
            else:
                u=-.502+.14*(mode=="code" and k%3!=0);v=.573-k*.224
                seg((u,v),(.51-.15*(k%3),v),tone=["#e12480","#0da6b4","#4c6a97"][k%3] if mode=="code" else c)
    elif mode=="robot":
        box(-.68,-.517,1.36,1.048,PAPER,c,.118)
        for dx in (-.373,.373):
            box(dx-.145,-.093,.272,.291,c,c,-1,z+.16)
            seg((dx,-.56),(dx-.17*np.sign(dx),-.887))
            seg((2*dx,.147),(2.342*dx,.512))
        seg((0,.551),(0,.819))
        box(-.101,.802,.202,.204,c,c,-1)
        seg((-.19,-.28),(.19,-.28))
    elif mode=="circle":
        box(-.52,.115,1.04,1.05,c,c,-1)
        box(-.46,.418,.908,.346,PAPER,"none",.06,z+.184)
        box(-1,-.706,2,.704,c,c,.244)
        for s in (-1,1):seg((s*.553,-.09),(s*.27,-.651),tone=PAPER)
    elif mode=="db":
        for j in range(3):
            box(-.841,-.787+j*.531,1.688,.586,c,PAPER)
            box(-.841,-.426+j*.531,1.688,.47,c,PAPER,-1,z+.282+j*.041)
    elif mode=="gear":
        for j,t in enumerate([.0,.46,1.044]):
            p=np.array(xy([-.417,.551,.312][j],[-.485,-.211,.649][j]))
            q=np.linspace(.0,2*np.pi,48,endpoint=False)
            v=p+r*np.c_[np.cos(q),np.sin(q)]*(.453+.067*np.sign(np.sin(q*10+t)))[:,None]
            shape_fill(ax,v,PAPER,c,.649,z+.235)
            plate_rect(ax,[*(p-.224*r),.448*r,.448*r],fc=PAPER,ec=c,z=z+.36,r=-1)
    elif mode=="arm":
        for a,b in [((-.68,-.53),(-.157,.33)),((-.157,.33),(.526,.564)),((.526,.564),(.781,-.283))]:
            seg(a,b,width=2.92)
            box(a[0]-.196,a[1]-.195,.382,.382,PAPER,c,-1,z+.671)
        box(-1,-.81,.982,.33,c,c)
    else:
        box(-1,-.623,2,1.416,PAPER,c,.115)
        seg((0,-.613),(0,-.932));seg((-.618,-.931),(.631,-.931))
        for j in (-1,1):seg((.32*j,-.257),(.691*j,.075),(.32*j,.426))
        seg((-.153,-.262),(.122,.455))


def sample_cloudCars(rng):
    return dict(a=dict(title='Cloud control computing platform', models=['M1', 'M2', '…', 'M5'], active=0, labels=['Model set', 'Model switching', 'Data-driven', 'Stability and safety', 'Passenger comfort', 'Previous control input', 'Update trajectory', 'Historical data', 'Real-time data', 'Wave speed', 'Jam density', 'Knowledge-guided', 'Predicted movement', 'Delayed signal', 'Data', 'Actuator', 'Execute', 'Roadside\nunit', 'V2X', 'Travel'], cars=[[138, 24, 'CV i', 1], [253, 24, 'HV i − 1', 0], [379, 24, 'HV 1', 0], [468, 24, 'CV 0', 1], [251, 80, '', 0]], station=452, relay=[0, 3], start=4, target=2))


def draw_cloudCars(ax,d,i):
    drawing_board(ax,690,394);s=d["labels"];g="#8cb23d";blue="#96c5e6";amber="#ffc198";red="#903611";orange="#c0960d"
    plate_rect(ax,[24,202,662,187],fc=PAPER,ec="#d40000",lw=1.317,r=31,pattern="--",z=.284)
    sheet_note(ax,402,373,d["title"],13.135,"#c00000",True,family="DejaVu Serif")
    for x,y,w,h,c in [(37,207,156,169,"#e3f0d9"),(233,245,119,91,"#f2f2f3"),(385,211,100,103,"#f4f4f4"),(507,212,164,164,"#dbeaf9")]:
        plate_rect(ax,[x,y,w,h],fc=c,ec="none",r=22,z=.483)
    plate_rect(ax,[43,294,143,80],fc="none",ec=INK,r=12,lw=.936,pattern="--")
    n=len(d["models"]);dx=133/n
    for j,value in enumerate(d["models"]):
        x=49+dx*(j+.5)
        plate_rect(ax,[x-.45*dx,318,.9*dx,47],value,"#e1dfdb","#f5ce68",10.434)
        wire(ax,[(x,317),(x,289)],INK,.844,0)
        plate_rect(ax,[x-4,281,8,9],r=-1,fc=PAPER)
        if j==d["active"]:wire(ax,[(112,243),(112,260),(x,281)],INK,1.363,6.942)
    sheet_note(ax,116,307,s[0],9.864,INK,True,bbox=dict(fc="#e3f0d9",ec="none",pad=1.0))
    sheet_note(ax,116,222,s[1],10.831,INK,True)
    wire(ax,[(58,291),(58,242),(176,242),(176,291)],INK,1.143,0)
    sheet_note(ax,292,323,s[2],10.436,b=True)
    for j in range(2):plate_rect(ax,[236,286-j*31,113,19],s[3+j],"#fff7ee","#ffdfa8",9.751,r=3.217,bold=True)
    sheet_note(ax,292,222,s[5],9.753,b=True)
    wire(ax,[(292,230),(292,245)],"#b4b4b4",1.196,7.21)
    sheet_note(ax,432,335,s[6],9.751,b=True)
    for j in range(4):sheet_note(ax,435,302-25*j,s[7+j],9.974,b=True)
    for a,b in [(493,354),(226,201)]:wire(ax,[(a,321),(b,321)],amber,1.236,8.771)
    for y,h in [(328,31),(218,94)]:plate_rect(ax,[516,y,147,h],fc="#fff9ed",ec="#f6d880",r=10.184,lw=.671,z=1.42)
    sheet_note(ax,590,344,s[11],11.318,b=True)
    sheet_note(ax,590,292,s[12],10.602,b=True)
    for j,x in enumerate([550,629]):
        car_profile(ax,x,243,31,blue)
        sheet_note(ax,x,230,d["cars"][j+1][2],9.638)
    ruffle_disc(ax,232,367,29,"#cff0ff",ratio=.721)
    system_glyph(ax,232,366,12.326,"#bc925d","db")
    for x,direction in [(140,-1),(514,1)]:
        broad_tip(ax,x,185-direction*11,direction*23,"#78a551",10.441)
    sheet_note(ax,67,182,s[13],10.371)
    sheet_note(ax,538,181,s[14],9.662,ha="left")
    shape_fill(ax,[(95,20),(501,20),(553,112),(148,112)],"#d4dfe8",z=1.419)
    wire(ax,[(130,66),(521,66)],PAPER,1.641,0,"--")
    plate_rect(ax,[66,3,127,163],fc="none",ec=INK,lw=1.176,pattern="--")
    plate_rect(ax,[101,116,80,23],s[15],"#fffbef","#eedfaf",10.109,r=5.741)
    broad_tip(ax,139,116,-23,orange,7.81)
    sheet_note(ax,99,80,s[16],9.873)
    x0=d["station"]
    for a,b in [(-15,16),(15,-16)]:
        wire(ax,[(x0+a,124),(x0,159),(x0+b,124),(x0+a*.61,143),(x0+b*.61,143),(x0+a,124)],g,1.448,0)
    for r in [6,11,16]:
        for k in (0,180):ax.add_patch(patches.Arc((x0,166),2*r,2*r,theta1=k-44,theta2=k+44,lw=.794,ec=g,zorder=2.183))
    sheet_note(ax,x0+44,146,s[17],9.243)
    for j,(x,y,title,connected) in enumerate(d["cars"]):
        car_profile(ax,x,y,31,amber if connected else blue)
        if title:sheet_note(ax,x,y-14,title,9.363,b=True)
    cars=d["cars"]
    for j,k in enumerate(d["relay"]):
        x,y=cars[k][:2]
        if not j:p=[x+16,y+77];q=[x0-22,174]
        else:p=[x0,120];q=[x+4,y+26]
        wire(ax,[p,q],red,1.948,10.849,"--",bend=-.171)
    p=np.asarray(cars[d["start"]][:2]);q=np.asarray(cars[d["target"]][:2])
    wire(ax,[p+[39,10],q+[-17,29]],"#143c7b",1.364,7.131,bend=-.186)
    wire(ax,[(511,41),(547,41)],"#143c7b",1.185,7.723)
    plate_rect(ax,[577,111,104,60],fc="#edf2de",ec="#6a7925",r=3.384)
    for j,y in enumerate([154,127]):
        wire(ax,[(585,y),(626,y)],red if not j else "#143c7b",1.411,7.831,ls="--" if not j else "-")
        sheet_note(ax,651,y,s[18+j],9.362)


def broad_tip(ax,x,y,h,c,w=6,z=3.23):
    tip=min(abs(h)*.395,w*1.87);v=y+h-np.sign(h)*tip
    shape_fill(ax,[(x,y+h),(x-w,v),(x-w*.438,v),(x-w*.438,y),(x+w*.438,y),(x+w*.438,v),(x+w,v)],c,z=z)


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


DRAW = {
    'cloudCars': draw_cloudCars,
}
EXAMPLE = sample_cloudCars
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
