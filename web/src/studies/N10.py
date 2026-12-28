"""N10 · 应用场景与双管线对照
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-68659-y/figures/1

python N10.py --write-example demo.json
python N10.py --data demo.json --out result --format svg pdf png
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
ID = 'N10'
SEED = 10
PALETTE = ['#CFDAE3', '#3465A5', '#E2807F', '#0C8B8C', '#FACC53']
SIZE = (13.75, 6.745)
PANELS = [
    ('a', 'roadScene', (0.005, 0.041, 0.299, 0.948)),
    ('b', 'sceneAlgorithm', (0.313, 0.347, 0.681, 0.643)),
    ('c', 'roadPerformance', (0.312, 0.043, 0.684, 0.269)),
]
MARKS = [[0.006, 0.993], [0.309, 0.994], [0.308, 0.338]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def sample_roadSystem(rng):
    return dict(a=dict(tasks=['Motion prediction', 'Object segmentation', 'Object tracking'], vehicles=[[153, 294, 34, 1], [59, 223, 36, 0], [99, 152, -35, 1], [219, 60, -35, 1]], walker=[204, 339], target=[127, 92]), b=dict(title='Motion extraction pipeline', stages=['Filter', 'Optical flow\ncalculation', 'Motion state\nextraction', 'Integrated\nhardware', 'Conventional flow', 'Image sequences', 'Temporal guidance', 'Conventional pipeline'], focus=[0.53, 0.58], shift=0.22, grid=[6, 7]), c=dict(title='Performance comparison', label=['Prediction', 'Segmentation', 'Tracking'], models=['New', 'Baseline'], time=rng.uniform(0.14, 0.916, (3, 2)), score=rng.uniform(0.49, 1, (3, 2)), units=['Duration', 'Accuracy']))


def car_pose(ax,x,y,r,bearing,tone,z=3):
    t=np.deg2rad(bearing);a=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])
    def pts(p,dz):return np.array(p)*r @ a.T+[x,y+r*dz]
    def patch(p,dz,c,layer):shape_fill(ax,pts(p,dz),c,blend(c,INK,.42),.407,z+.03*layer)
    for side in [-.356,.356]:
        for u in (-.622,.68):
            p=pts([u,side],0)
            light_orb(ax,*p,r*.173,"#30313b",z=z-.19 if side>0 else z+.264)
            light_orb(ax,*p,r*.082,"#a8c4da",z=z-.078 if side>0 else z+.375)
    for j in np.arange(0,.223,.043):
        patch([(-.957,-.338),(.752,-.34),(.989,-.164),(.957,.192),(.706,.34),(-.842,.34),(-.978,.204)],
              j,blend(tone,INK,.55-2.33*j),j*15)
    patch([(-.641,-.299),(.523,-.301),(.547,.31),(-.64,.315)],.361,"#132237",4)
    patch([(-.442,-.275),(.198,-.265),(.228,.268),(-.429,.26)],.445,tone,5)
    patch([(-.947,-.26),(-.877,-.26),(-.887,.26),(-.924,.26)],.234,"#ed4144",6)
    patch([(.867,-.25),(.929,-.195),(.927,.15),(.87,.209)],.243,"#ffec9a",7)


def tiny_walker(ax,x,y,r,c,z=4,bike=False):
    if bike:
        for k in [-1,1]:plate_rect(ax,[x+k*.41*r-r*.278,y-.25*r,r*.527,r*.57],fc="none",ec=INK,r=-1,lw=.723,z=z)
        wire(ax,np.array([[-.4,0],[0,0],[.24,.41],[-.13,.38],[-.4,0]])*r+[x,y],"#e9ba3c",1.52,0,z=z)
    for j in (-1,1):
        wire(ax,np.array([[0,.575],[j*.162,.304],[j*.18+.086,0]])*r+[x,y],"#4c6175",r*.141,0,z=z+.06)
        wire(ax,np.array([[0,.94],[j*.139,.776],[j*.219+.057,.53]])*r+[x,y],"#ebaf71",r*.091,0,z=z+.19)
    plate_rect(ax,[x-.142*r,y+.469*r,.288*r,.566*r],fc=c,ec="none",r=r*.147,z=z+.31)
    light_orb(ax,x,y+r*1.123,r*.162,"#dd946a",z=z+.45)
    ax.add_patch(patches.Wedge((x,y+r*1.124),r*.171,24,222,fc="#683b2c",ec="none",zorder=z+.52))


def draw_roadScene(ax,d,i):
    drawing_board(ax,285,454)
    plate_rect(ax,[0,0,285,454],fc=color(0),ec="none",z=.12)
    path=[(257,365),(212,333),(66,233),(45,210),(20,189),(43,165),(62,149),(94,125),(195,53),(236,28)]
    for w,c in [(67,"#38393e"),(57,"#f3f5fa"),(54,"#393a3e")]:
        soft_path(ax,path,c,w,z=.41)
    soft_path(ax,path,PAPER,1.26,ls=(0,(6,9)),z=.85)
    for j in range(8):
        p=np.array([201+j*4,296+j*2.88])
        wire(ax,[p,p+[24,32]],PAPER,2.639,0,z=1.16)
    for x,y in [(18,274),(41,294),(235,125),(257,108)]:mini_asset(ax,x,y,17,"tree","#86a928")
    for x,y in [(29,391),(266,198)]:mini_asset(ax,x,y,31,"home","#b25940" if x>100 else "#bac5cd")
    for x,y,a,j in d["vehicles"]:car_pose(ax,x,y,36,a,[color(4),color(1)][j])
    for x,y in [(139,220),(43,70)]:
        wire(ax,[[x,y],[x,y+55],[x+9,y+65],[x+16,y+64]],"#466276",1.464,0)
        wire(ax,[[x,y-4],[x,y+9]],"#364856",3.346,0)
    xx,yy=d["walker"]
    shape_fill(ax,[[166,300],[xx,yy+23],[xx+31,yy-13]],"#ffea62",z=3.6,alpha=.58)
    tiny_walker(ax,xx,yy,23.6,"#f8ce40")
    tiny_walker(ax,*d["target"],19.4,"#f6cc39",bike=True)
    for k,(x,y) in enumerate([(63,358),(164,208),(30,36)]):
        sheet_note(ax,x,y,"Task "+str(k+1),11.43,ha="left")
        sheet_note(ax,x,y-20,d["tasks"][k].replace(" ","\n",1) if k==1 else d["tasks"][k],10.89,ha="left",va="top")


def scene_crop(ax,x,y,w,h,focus,box=False,c="#f08e43",z=2):
    plate_rect(ax,[x,y,w,h],fc="#e8e8e9",ec=INK,lw=.694,z=z)
    for k in range(8):
        p=[x+(.049+.094*k)*w,y+.521*h]
        wire(ax,[p,p+np.array([w*.128,-h*.496])],PAPER,w*.049,0,z=z+.043)
    u,v=focus;xx=x+u*w;yy=y+v*h-.26*h
    tiny_walker(ax,xx,yy,h*.42,c,z+.184)
    if box:plate_rect(ax,[xx-.156*h,yy-.037*h,.312*h,.659*h],fc="none",ec="#e54543",lw=.851,z=z+.864)


def plane_grid(ax,x,y,w,h,grid,fc="#fff8e5",offset=.317):
    p=np.array([x,y]);a=np.array([w*(1-offset),0]);b=np.array([w*offset,h])
    shape_fill(ax,[p,p+a,p+a+b,p+b],fc,INK,.608)
    for i in range(grid[0]):
        for j in range(grid[1]):
            q=p+a*(j+.5)/grid[1]+b*(i+.5)/grid[0]
            light_orb(ax,*q,.976,INK,steps=1)
    for m in range(2):
        u,v=(a,b) if m else (b,a)
        for j in range(1,grid[m]):wire(ax,[p+u*j/grid[m],p+u*j/grid[m]+v],INK,.528,0)


def draw_sceneAlgorithm(ax,d,i):
    drawing_board(ax,655,312)
    sheet_note(ax,18,302,d["title"],11.862,color(1),ha="left",ital=True)
    for x,y,w,h,j in [(175,274,68,23,0),(363,258,126,42,1),(175,197,126,42,2),(363,197,126,42,3),(31,30,128,42,1)]:
        plate_rect(ax,[x,y,w,h],d["stages"][j],"#eff9fc" if j==3 else PAPER,INK,10.478)
    plate_rect(ax,[206,8,263,100],fc="#fff7f3",z=.31)
    plate_rect(ax,[508,8,143,183],fc="#eff9fc",z=.31)
    for j in range(2):scene_crop(ax,16+j*19,154-j*25,113,61,d["focus"] if j else [d["focus"][0]+d["shift"],.56],z=1+j)
    sheet_note(ax,165,148,d["stages"][5],10.827,ha="left")
    for pts in [[[86,215],[86,286],[175,286]],[[243,286],[363,286]],[[130,217],[174,217]],[[207,240],[207,274]],
                [[489,281],[578,281],[578,231]],[[95,129],[95,73]],[[159,50],[199,50]]]:wire(ax,pts,INK,.837,7.218)
    for pts in [[[301,217],[363,217]],[[489,217],[562,217]],[[578,200],[578,183]]]:wire(ax,pts,"#539de8",.951,8.126)
    plate_rect(ax,[568,207,20,20],"+",PAPER,"#569df0",14.66,r=-1,tc="#569df0")
    for j in range(2):
        q=np.arange(13)
        wire(ax,np.c_[309+q*3.65,223-11*j+(1-2*j)*8*(q%4<2)],["#ef6673","#91c9eb"][j],.648,0)
    plane_grid(ax,219,19,105,54,d["grid"]);plane_grid(ax,521,111,100,49,d["grid"],"#cfe8f7")
    plane_grid(ax,521,129,100,53,d["grid"])
    scene_crop(ax,342,18,114,61,d["focus"],True)
    scene_crop(ax,522,49,111,54,d["focus"],True)
    sheet_note(ax,335,95,d["stages"][4],10.237)
    sheet_note(ax,579,28,d["stages"][6],10.19)
    sheet_note(ax,25,12,d["stages"][7],10.281,ha="left",ital=True)
    wire(ax,[[148,129],[488,129],[488,8]],INK,.56,0,"--")


def draw_roadPerformance(ax,d,i):
    drawing_board(ax,654,125)
    sheet_note(ax,334,116,d["title"],11.368)
    for j,x in enumerate([6,233,452]):
        for k in (0,1):
            c=INK if not k else "#66a2ea"
            wire(ax,[[344+187*k,106],[344+187*k,87+k*5],[x+48+k*13,87+k*5],[x+48+k*13,68]],c,.765,7.914)
        if j==1:plate_rect(ax,[x,2,119,65],fc="#ededed",ec="none");mini_asset(ax,x+63,11,29,"auto","#060606")
        else:scene_crop(ax,x,2,119,65,[.497,.385],j>0)
        sheet_note(ax,x+59,60,d["label"][j],9.657)
        for k in (0,1):
            for h in range(2):
                a=x+124;y=48-k*26-h*7
                plate_rect(ax,[a,y,38*d[["time","score"][k]][j][h],6.5],fc=["#6b9dda","#ed7974","#027f78","#febc15"][k*2+h],ec="none")
            sheet_note(ax,x+165,46-k*26,d["units"][k],6.983,ha="left")
    for j,s in enumerate(d["models"]):
        plate_rect(ax,[587,110-12*j,7,7],fc=["#6b9dda","#ed7974"][j],ec="none")
        sheet_note(ax,598,114-12*j,s,7.318,ha="left")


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
    'roadPerformance': draw_roadPerformance,
    'roadScene': draw_roadScene,
    'sceneAlgorithm': draw_sceneAlgorithm,
}
EXAMPLE = sample_roadSystem
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
