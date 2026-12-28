"""N293 · 三角洲应对洪水的六种方案
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-69517-7/figures/1

python N293.py --write-example demo.json
python N293.py --data demo.json --out result --format svg pdf png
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
ID = 'N293'
SEED = 293
PALETTE = ['#88C356', '#56B3D5', '#8F4717', '#3F8B63']
SIZE = (13.19, 6.916)
PANELS = [
    ('a', 'estuary', (0.01, 0.532, 0.314, 0.452)),
    ('b', 'estuary', (0.344, 0.532, 0.314, 0.452)),
    ('c', 'estuary', (0.676, 0.532, 0.314, 0.452)),
    ('d', 'estuary', (0.01, 0.045, 0.314, 0.452)),
    ('e', 'estuary', (0.344, 0.045, 0.314, 0.452)),
    ('f', 'estuary', (0.676, 0.045, 0.314, 0.452)),
]
MARKS = [[], [], [], [], [], []]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def scale(diverging=False, dark=False):
    stops = [INK, color(1), color(0), "#ffd677", PAPER] if dark else (
        [color(0), "#f6f7f6", color(1)] if diverging else ["#f6f8f9", blend(color(0)), color(0), blend(color(0), INK, .65)])
    return colors.LinearSegmentedColormap.from_list("local", stops)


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


def mini_asset(ax,x,y,r,kind,tone="#286aa4",z=2):
    """位置为底边中点，r 表示可用宽度的一半。"""
    def poly(p,c,a=0,ec="none"):
        shape_fill(ax,np.array(p)*r+[x,y],c,ec,.36,z+a*.04)
    def rect(x0,y0,w,h,c,a=0):
        poly([[x0,y0],[x0+w,y0],[x0+w,y0+h],[x0,y0+h]],c,a)
    def line(p,c,lw=1,a=3):
        wire(ax,np.array(p)*r+[x,y],c,lw,0,z=z+a*.04)
    def disc(a,b,size,c,h=1,j=3):
        plate_rect(ax,[x+(a-size)*r,y+(b-h*size)*r,2*size*r,2*size*r*h],fc=c,ec="none",r=-1,z=z+j*.04)
    dark=blend(tone,INK,.479);light=blend(tone,PAPER,.54);stone="#817d75";glass="#c9eff9";rust="#d26831"
    if kind in ("plant","tower","mill","block","works"):
        if kind in ("plant","mill"):
            for a in [-.71,.22,.56]:
                poly([(a-.11,.23),(a+.13,.23),(a+.07,1.27),(a-.056,1.27)],stone)
                for u in [.94,1.1,1.23]:rect(a-.08,u,.16,.066,rust,1)
                if kind=="plant":
                    for k in range(5):disc(a+.054*k,1.37+k*.067,.098+.014*k,blend("#92b1c5",PAPER,.12*k),.85)
        for j in range(3):
            u=-.967+j*.574;h=([1.01,1.541,1.974] if kind in ("tower","block") else [.46,.621,.85])[j]
            if kind=="works":h=.55-j*.062
            rect(u,0,.587,h,blend(tone,PAPER,.25*(2-j)),2)
            poly([(u+.56,0),(u+.78,.111),(u+.78,h+.101),(u+.56,h)],dark,3)
            poly([(u,h),(u+.56,h),(u+.78,h+.101),(u+.2,h+.101)],light,3)
            for v in np.arange(.13,h-.09,.196):
                for k in range(3):rect(u+.056+.171*k,v,.115,.112,glass,4)
    elif kind in ("van","truck","auto"):
        h=.46 if kind=="auto" else .627
        rect(-.98,.177,1.906,.332,dark)
        if kind=="auto":
            poly([(-.96,.212),(-.96,.534),(-.5,.622),(-.216,.911),(.366,.911),(.606,.611),(.95,.427),(.95,.212)],tone,1)
            poly([(-.428,.617),(-.195,.839),(.299,.839),(.496,.617)],glass,2)
            line([(.054,.859),(.054,.57)],dark,.788)
        else:
            rect(-1,.339,1.294,h,"#f4ad27" if kind=="truck" else light)
            for j in range(11):line([(-.939+j*.112,.377),(-.939+j*.112,.921)],"#fae0a4",.423)
            poly([(.333,.233),(.333,.796),(.718,.796),(.906,.536),(.906,.233)],tone,2)
            poly([(.405,.569),(.405,.742),(.706,.742),(.819,.569)],glass,3)
        rect(.833,.278,.121,.128,"#fffaa0",4)
        for u in ([-.701,-.368,.65] if kind=="truck" else [-.614,.641]):
            disc(u,.184,.176,INK,j=5);disc(u,.184,.083,"#c1c6d2",j=6)
    elif kind in ("shed","hangar","home"):
        rect(-.886,0,1.646,.906,light,0)
        poly([(.76,0),(.963,.184),(.963,1.039),(.76,.886)],dark)
        if kind=="hangar":
            disc(-.036,.633,.89,"#91d8ec",.667)
            for u in np.linspace(-.66,.65,6):line([(u,0),(u,1.12-.53*u*u)],PAPER,.75,4)
        else:
            poly([(-.989,.903),(-.087,1.46),(.841,.903)],tone,2)
            poly([(-.087,1.46),(.254,1.46),(1.007,1.018),(.841,.903)],dark,2)
            rect(-.683,0,.461,.64,dark,3)
            for j in range(2):rect(-.025+.351*j,.298,.251,.299,PAPER,4)
    elif kind=="pump":
        mini_asset(ax,x+.4*r,y,r*.54,"mill","#746659",z-.3)
        rect(-.972,.047,.975,.18,"#a5a19d")
        line([(-.882,.224),(-.618,1.13),(-.259,.224)],rust,1.486)
        line([(-.85,.337),(-.426,.634),(-.669,.909),(-.403,.326)],rust,.782)
        line([(-.144,.756),(-.938,1.388)],"#6b4940",2.439)
        line([(-.939,1.386),(-.981,.242)],stone,.607)
        poly([(-1.04,1.201),(-.942,1.556),(-.733,1.651),(-.826,1.223)],rust,5)
    elif kind=="dump":
        for j in range(6):
            for k in range(6-j):
                u=-.781+j*.145+k*.295
                poly([(u-.24,.011+j*.166),(u+.043,.304+j*.181),(u+.283,.029+j*.176)],
                       blend(tone,"#d79555",.19+.198*((j+2*k)%4)),j)
    elif kind=="leaf":
        line([(0,0),(0,1.5)],dark,1.865)
        for u in range(3):
            for s in [-1,1]:
                v=.219+.418*u
                p=[(0,v),(.48*s,v+.067),(.78*s,v+.383),(.48*s,v+.426),(.143*s,v+.289)]
                poly(p,tone,3)
                line([(0,v),(.652*s,v+.335)],light,.698,4)
    elif kind=="tree":
        rect(-.077,.018,.17,.938,"#855940")
        for a,b in [[.02,1.13],[-.273,.914],[.326,.923]]:light_orb(ax,x+a*r,y+b*r,.498*r,tone,z=z+.06)
    elif kind=="box":
        rect(-.923,.033,1.488,1.069,"#d69a58")
        poly([(.566,.033),(.978,.352),(.978,1.358),(.566,1.12)],"#bc7337")
        for a,c in [(-.648,tone),(-.276,rust),(.137,"#79b24a")]:rect(a,.708,.298,.949,c,2)
        poly([(-.921,1.089),(.574,1.089),(.242,.638),(-1.101,.653)],"#ffce8b",3)
    elif kind=="washer":
        rect(-.787,.02,1.49,1.756,tone)
        rect(-.714,1.386,1.348,.296,light,1)
        disc(-.061,.727,.59,PAPER);disc(-.061,.727,.47,dark,j=4);disc(-.076,.691,.336,glass,.849,5)
    elif kind=="wire":
        soft_path(ax,np.array([[-.937,1.236],[-.53,.479],[.948,-.32],[.739,1.114]])*r+[x,y],INK,2.887,z=z)
        for a in [-.928,.732]:
            rect(a-.091,1.09,.22,.473,rust,4)
    elif kind=="vial":small_vial(ax,x,y+r*.874,.514*r,tone)
    else:raise ValueError("图标名未定义 "+kind)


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


def soft_path(ax,p,c=INK,lw=1,ls="-",z=2,fc="none"):
    n=(len(p)-1)//3
    if not n or len(p)!=3*n+1:raise ValueError("三次曲线每段需两控制点和终点")
    b=patches.PathPatch(Shape(p,[Shape.MOVETO]+[Shape.CURVE4]*3*n),fc=fc,ec=c,lw=lw,ls=ls,zorder=z,capstyle="round")
    ax.add_patch(b)
    return b


def small_vial(ax,x,y,r,c):
    shape_fill(ax,[(x-r,y+r*1.4),(x-r*.78,y-r),(x,y-1.83*r),(x+r*.78,y-r),(x+r,y+r*1.4)],"#e1e6eb","#829ba4",.6)
    shape_fill(ax,[(x-r*.78,y+.36*r),(x-r*.58,y-r),(x,y-1.66*r),(x+r*.58,y-r),(x+r*.78,y+.36*r)],c,z=2.12)
    plate_rect(ax,[x-r*1.12,y+r*1.24,2.24*r,.513*r],fc="#b6bfc7",ec="#8e9096",lw=.536,r=.09*r,z=2.223)
    wire(ax,[[x-.51*r,y+r],[x-.39*r,y-.78*r]],PAPER,1.05,0,alpha=.633)


def tinted_poly(ax,v,c1,c2,horiz=False,edge="none",lw=.46,z=1.04,steps=61):
    """以矢量色带沿坐标方向填充自定义轮廓，保留可编辑的外缘。"""
    from matplotlib.collections import PolyCollection
    p=np.array(v);mask=shape_fill(ax,p,c1,edge,lw,z)
    low=p.min(axis=0);high=p.max(axis=0);scale=high-low
    xx=np.linspace(.0,1.,steps+1)
    out=np.array([[[0,s],[1,s],[1,t+.013],[0,t+.013]] for s,t in zip(xx,xx[1:])])
    if horiz:out=out[:,:,::-1]
    f=PolyCollection(out*scale+low,fc=[blend(c1,c2,t) for t in xx[:-1]],ec="none",lw=0,zorder=z+.011)
    f.set_clip_path(mask);ax.add_collection(f)
    if edge!="none":shape_fill(ax,p,"none",edge,lw,z+.02)
    return mask


def prism_house(ax,x,y,w,h,c,roof=None,z=3,windows=False):
    v=.346*w;g=.224*w
    plate_rect(ax,[x-w/2,y,w,h],fc=c,ec="none",z=z)
    shape_fill(ax,[(x+w/2,y),(x+w/2+v,y+g),(x+w/2+v,y+h+g),(x+w/2,y+h)],blend(c,INK,.31),z=z+.033)
    shape_fill(ax,[(x-w/2,y+h),(x-w/2+v,y+h+g),(x+w/2+v,y+h+g),(x+w/2,y+h)],roof or blend(c,PAPER,.62),z=z+.056)
    if windows:
        for k in np.arange(.4,h/w,.38):
            for j in [-.29,0,.29]:
                plate_rect(ax,[x+(j-.09)*w,y+k*w-.17*w,.157*w,.194*w],fc=blend(c,INK,.42),ec="none",z=z+.031)


def sample_coastCases(rng):
    titles = ['No strategy', 'Protect-open', 'Protect-closed', 'Accommodate', 'Advance', 'Retreat']
    towns = [[86, 118, 3], [166, 84, 7], [269, 136, 2], [199, 155, 1]]
    d = {}
    for j, name in enumerate(titles):
        d['abcdef'[j]] = dict(title=name, tone=['#777c81', '#76aa38', '#398868', '#232e78', '#a18f35', '#914514'][j], mode=j, shift=[-4, 39], water='#55afd4')
    d['a'].update(towns=towns, trees=[[76, 173], [84, 170], [96, 156], [55, 160], [237, 138], [246, 138]], channels=[[(96, 192), (121, 168), (79, 140), (34, 117)], [(185, 192), (135, 149), (171, 109), (84, 75)], [(256, 192), (198, 155), (247, 148), (154, 119)], [(316, 141), (249, 123), (259, 71), (211, 51)]])
    for k in 'bcdef':
        d[k]['geometry_from'] = 'a'
    return d


def draw_estuary(ax,d,i):
    drawing_board(ax,323,238)
    land="#91c551";shade="#70aa4a";sea=d["water"];wall="#4c616d"
    tinted_poly(ax,[(0,0),(323,0),(323,194),(0,194)],blend(sea,"#3769ac",.24),sea,True)
    bank=[(46,193),(323,193),(323,81),(277,71),(218,53),(174,53),(137,58),(112,68),(83,83),(56,112)]
    shape_fill(ax,np.array(bank)-[0,3],"#e6dcb1",z=1.37)
    tinted_poly(ax,bank,land,shade,z=1.49)
    for x,y,r,h in [(234,173,30,18),(276,146,41,44),(312,177,20,42),(134,165,18,21)]:
        shape_fill(ax,[(x-r,y),(x+r,y),(x+4,min(y+h,193))],"#76a345",z=1.649)
        shape_fill(ax,[(x-r,y),(x-3,y),(x+4,min(y+h,193))],"#578e49",z=1.695)
    for j,path in enumerate(d["channels"]):
        w=[10.6,12.3,6.8,6.7][j]
        soft_path(ax,path,"#518973",w+1.34,z=1.86)
        soft_path(ax,path,sea,w,z=1.91)
    for j,(x,y) in enumerate(d["trees"]):mini_asset(ax,x,y,4.5+1.5*(j%2),"tree","#2e6c35")
    for k in range(5):
        a=np.array([137-k*3,162+k*3])
        wire(ax,[a,a+[16,12]],"#dcdd71",1.1,0,z=2.31)
    m=d["mode"]
    for j,(x,y,n) in enumerate(d["towns"]):
        if m==5 and j<2:
            x,y=np.array([x,y])+d["shift"]
        if m==3 and j<2:
            p=np.array([[-31,0],[22,-11],[42,6],[-13,21]])+[x-6,y-12]
            shape_fill(ax,[p[0]-[0,6],p[1]-[0,9],p[1],p[0]],"#555e63",z=2.39)
            shape_fill(ax,p,"#bdb4ae",z=2.49)
        for k in range(n):
            p=x+9.48*(k%4-1.36)+5*(k//4);q=y+3.34*np.sin(k*6.79)-8*(k//4)
            prism_house(ax,p,q,6.94,11+14.71*(.5+.5*np.sin(3.5*k+3*j)),"#b0b0a1",z=3.135+.2*k)
    if m in (1,2,4):
        for pts in [[(52,117),(98,150),(118,180),(113,193)],[(143,76),(184,57),(259,67),(322,85)],
                    [(180,136),(206,147),(248,135),(278,143)]]:
            if m!=1 and pts[-1][1]!=85:continue
            soft_path(ax,np.array(pts)-[0,4],wall,4.54,z=4.43)
            soft_path(ax,pts,"#b8b593",2.39,z=4.47)
    if m==1:
        wire(ax,[(57,103),(89,88),(114,101),(145,112)],wall,3.821,0,z=4.6)
        for x,y in [(97,73),(124,60)]:wire(ax,[(x+7,y+15),(x,y)],PAPER,1.72,7,z=4.61)
    if m==2:
        wire(ax,[(54,107),(88,87),(143,75)],wall,4.273,0,z=4.46)
        for x,y in [(92,83),(219,62)]:
            for k in range(6):
                q=np.array([x+4*k,y-1.32*k])
                wire(ax,[q,q+[-6,-14]],"#3688b2",3.01,0,z=4.66)
                wire(ax,[q,q+[-6,-14]],"#9cdded",.481,0,z=4.69)
    if m==3:
        for p in [[(90,121),(116,141),(124,94),(162,93)],[(199,88),(227,101),(239,89),(273,82)]]:
            soft_path(ax,p,"#cfc3b0",3.541,z=4.51)
            soft_path(ax,p,"#ffffff",.619,z=4.529)
    if m==4:
        shape_fill(ax,[(33,74),(86,61),(116,36),(152,39),(183,25),(219,39),(122,66),(56,94)],land,"#ddddbf",.996,z=4.69)
        for j in range(4):
            prism_house(ax,80+24*j,67-8*j,8,14-1.8*j,"#aab1a9",z=4.71)
    if m==5:
        for x,y in [(78,90),(148,74),(194,56),(266,50)]:
            shape_fill(ax,[(x-21,y+11),(x+9,y-5),(x+21,y-6),(x,y-6)],"#dec998",z=4.82)
    for j in range(3):
        x=59-j*12;y=51-j*6
        shape_fill(ax,[(x,y),(x+2,y+3),(x+7,y+4)],"#2d7897",z=4.89)
        wire(ax,[(198+15*j,21+5*j),(210+15*j,24+5*j)],"#92d1e0",.62,0,z=4.91)
    shape_fill(ax,[(125,105),(146,112),(159,122),(154,111),(128,99)],"#687777",z=4.98)
    wire(ax,[(135,105),(153,117)],PAPER,2.085,0,z=5)
    plate_rect(ax,[0,192,323,46],fc=d["tone"],ec="none",z=5)
    plate_rect(ax,[0,192,46,46],["○","□","⊏","≈","<",">"][m],blend(d["tone"],PAPER,.216),"none",19.62,tc=PAPER,z=5.11)
    sheet_note(ax,52,215,d["title"],13.4,PAPER,ha="left",z=5.471)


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
    if geo:=d.get("geometry_from"):
        for field in ("points","edges","borders","zones","routes","stage","topology","towns","trees","channels","times","time_windows"):
            if field in spec[geo]:d[field]=spec[geo][field]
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
    'estuary': draw_estuary,
}
EXAMPLE = sample_coastCases
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
