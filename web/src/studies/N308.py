"""N308 · 出行辅助设备的真实使用者
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-67126-4/figures/1

python N308.py --write-example demo.json
python N308.py --data demo.json --out result --format svg pdf png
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
ID = 'N308'
SEED = 308
PALETTE = ['#D7F1EB', '#A3C682', '#DDACB1', '#5D727A']
SIZE = (12.269, 8.174)
PANELS = [
    ('a', 'motionAids', (0.01, 0.039, 0.98, 0.946)),
]
MARKS = [[]]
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


def drawing_board(ax,w,h):
    """制图坐标以左下为原点。矢量图元共享等比例坐标，字号另用点指定。"""
    schematic(ax)
    ax.set(xlim=(0,w),ylim=(0,h))
    ax.set_aspect("equal",adjustable="box")


def shape_fill(ax,v,fc,ec="none",lw=.58,z=2,alpha=1,ls="-"):
    a=patches.Polygon(v,closed=True,fc=fc,ec=ec,lw=lw,zorder=z,alpha=alpha,linestyle=ls,joinstyle="round")
    ax.add_patch(a)
    return a


def axis_poly(ax,x,y,r,n=6,turn=0):
    t=np.linspace(0,2*np.pi,n,endpoint=False)+np.deg2rad(turn)
    return np.c_[x+r*np.cos(t),y+r*np.sin(t)]


def light_orb(ax,x,y,r,c,ry=None,edge=None,z=3,steps=5):
    if ry is None:ry=r
    for j in range(steps):
        q=j/steps
        ax.add_patch(patches.Ellipse((x-.229*r*q,y+.314*ry*q),2*r*(1-.813*q),2*ry*(1-.813*q),
                    ec=(edge if edge is not None else blend(c,INK,.31)) if j==0 else "none",lw=.354,fc=blend(c,PAPER,.835*q**1.74),
                    zorder=z+.012*j))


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


def sample_motionAids(rng):
    people = []
    for j, (x, y, s, skin, kind) in enumerate([(153, 161, 0.78, '#767d7b', 'guide'), (339, 164, 0.803, '#f3f3ef', 'leg'), (583, 19, 1.03, '#f4f4ee', 'frame'), (205, 20, 1.025, '#8ab1b0', 'chair')]):
        joints = [[[-31, 12], [6, 84], [41, 15], [12, 83], [-43, 112, -49, 65], [32, 115, 30, 71]], [[-57, 15], [-29, 92], [46, 12], [21, 89], [-43, 119, -48, 64], [34, 126, 73, 87]], [[-24, 13], [-17, 86], [20, 14], [26, 96], [-41, 109, -56, 69], [39, 110, 39, 63]], [[68, 18], [62, 80], [92, 20], [78, 82], [-37, 103, 38, 83], [47, 114, 105, 106]]][j]
        joints = np.concatenate(joints).astype(float)
        people.append(dict(origin=[x + 0, y], scale=s, joints=joints, cloth=skin, device=kind, facing=-1 if j in (0, 2) else 1))
    return dict(a=dict(people=people, labels=['Non-visual guidance', 'Smart wheelchair', 'Prosthesis', 'Support frame'], icons=['Central\ninterface', 'Peripheral\ninterface', 'Multimodal\nintegration'], active=[1, 1, 1, 1]))


def aid_person(ax,d,layer):
    x,y=d["origin"];r=d["scale"];c=d["cloth"];f=d["facing"];k=d["device"];seated=k=="chair"
    skin="#afb9bd";trouser="#5d7077";edge="#454e59";red="#bd6f6c";z=layer
    v=vector(d["joints"]).reshape(8,2)
    hip=91 if seated else 158;neck=hip+96
    def point(a,b):return np.array([x+a*r,y+b*r])
    def path(m,tone,lw=.76,a=.2,ec=edge):
        shape_fill(ax,np.array(m)*r+[x,y],tone,ec,lw,z+a)
    def thick(m,width,tone,a=.15):
        pts=np.array(m)*r+[x,y]
        for h,w,o in [(edge,width+1.25,0),(tone,width,.011)]:
            wire(ax,pts,h,w*r,0,z=z+a+o)
    def oval(a,b,w,h,tone,l=.4,ec=edge):
        plate_rect(ax,[x+(a-w/2)*r,y+(b-h/2)*r,w*r,h*r],fc=tone,ec=ec,lw=.686,r=-1,z=z+l)
    for i in (0,1):
        foot,knee=v[2*i:2*i+2]
        thick([[-12+24*i,hip],knee,foot],20.523,trouser,.064+.083*i)
        thick([foot-[0,3],foot+[f*18,-7]],11.449,"#5d6367",.183)
        if (k=="leg" or k=="frame") and i==1:
            thick([knee,foot+[0,7]],13.5,red,.248)
            thick([knee+[0,27],knee,foot+[0,7]],4.104,"#d6938e",.252)
            thick([knee+[-11,10],knee+[11,13]],5.168,red,.267)
            oval(*knee,15,15,red,.291);oval(*knee,7,7,"#e4b4a3",.308)
    if seated:
        thick([[-51,148],[-38,86],[28,82],[37,16],[91,15]],4.6,red,.332)
        oval(39,14,19,28,"#58646a",.346);oval(39,14,9,16,red,.358)
        oval(-36,60,100,109,"#aac181",.361);oval(-36,60,93,101,"none",.365)
        for u in np.linspace(0,2*np.pi,16,endpoint=False):
            wire(ax,[point(-36,60),point(-36+45*np.cos(u),60+48*np.sin(u))],edge,.693,0,z=z+.371)
        ax.add_patch(patches.Ellipse(point(-36,60),98*r,106*r,fc="none",ec=red,lw=5*r,zorder=z+.391))
        oval(-36,60,18,18,"#555a66",.404)
        thick([[-52,147],[-58,168],[-75,168]],4.81,"#a97976",.422)
    thick([[0,neck-16],[0,neck+6]],20.32,skin,.424)
    path([[-30,hip-2],[-29,hip+24],[-34,hip+66],[-28,hip+82],[-12,hip+91],[7,hip+85],
                [19,hip+89],[31,hip+73],[28,hip+18],[31,hip+1],[8,hip-5]],c,a=.43)
    for i in (0,1):
        elbow,wrist=v[4+i*2:6+i*2];sgn=2*i-1
        if seated and i==0:elbow=elbow+[2,6]
        p=np.array([24*sgn,hip+72]);q=p+.432*(elbow-p)
        thick([p,elbow,wrist],11.46,skin,.458+.068*i)
        thick([p,q],18.214,c,.484+.068*i)
        oval(*wrist,12.9,15.73,skin,.514+.068*i)
        if i==1 and seated:
            for a in range(4):thick([wrist+[2,a*3-4],wrist+[13+(a%2)*4,a*3-6]],1.343,skin,.612+.021*a)
        if not seated and k!="guide":
            if i==0:
                oval(*elbow,10.17,10.17,red,.689);oval(*elbow,4.86,4.86,INK,.694)
            else:thick([wrist+[-4,12],wrist+[4,12]],6.71,red,.69)
    if k=="guide":
        thick([[-29,hip+5],[30,hip+6]],7.743,red,.59)
        thick([[-5,hip+6],[5,hip+6]],12.628,"#d9a39c",.617)
        thick([v[5],v[5]+[-36,-65]],2.583,"#ded0b7",.627)
    head=neck+19
    oval(0,head,46,56,skin,.692)
    path([[f*16,head+6],[f*28,head-6],[f*19,head-7]],skin,a=.704)
    oval(-f*20,head,9.822,13,skin,.729)
    oval(f*10,head+4,4.359,4.196,edge,.731)
    thick([[f*9,head-12],[f*16,head-11]],1.076,edge,.745)
    ax.add_patch(patches.Wedge(point(0,head+4),24*r,10,173,fc=red if seated else "#59656a",ec=edge,lw=.58,zorder=z+.751))
    if k=="leg":oval(-f*24,head+11,20,24,"#59656a",.764)
    if k=="guide":thick([[f*4,head+6],[f*20,head+6]],6.921,"#a17669",.761)
    if k in ("chair","frame"):
        for t in range(5):
            oval(-17+8.5*t,head+12+6*np.sin(.788*t),5.652,5.551,"#ed523f" if not seated else PAPER,.773)
    return [point(0,hip+5),point(*v[3]),point(*v[3]),point(-36,65)][["guide","leg","frame","chair"].index(k)],point(0,head+16)


def draw_motionAids(ax,d,i):
    drawing_board(ax,710,465)
    blue="#69bfe4";red="#de7379"
    tinted_poly(ax,[(0,0),(710,0),(710,463),(0,463)],"#cfeadb","#d8f6ed",z=.24)
    shape_fill(ax,[(0,191),(0,254),(117,291),(190,260),(273,276),(434,232),(596,263),(710,248),(710,189)],"#acd5c4",z=.41)
    plate_rect(ax,[0,0,710,197],fc="#adc584",ec="none",z=.49)
    plate_rect(ax,[0,84,710,48],fc="#d8d7c6",ec="#79796e",z=.61)
    shape_fill(ax,[(14,390),(117,344),(117,236),(14,269)],"#e99ba2",z=.72,alpha=.736)
    points=[]
    for j,person in enumerate(d["people"]):points.append(aid_person(ax,person,1.516+1.204*j))
    for j,(x,y,w,k) in enumerate([(8,431,149,0),(4,102,131,3),(378,106,117,1),(417,38,114,2)]):
        t=red if d["active"][j] else "#8b9498"
        plate_rect(ax,[x,y,w,23],d["labels"][j],t,"none",9.81,tc=PAPER,bold=True,z=7)
        wire(ax,[(x+w*.6,y if j==0 else y+21),points[k][0]],t,.986,0,"--",z=6.52)
    for j,title in enumerate(d["icons"]):
        x=393+j*106
        plate_rect(ax,[x,381,93,77],fc=PAPER,ec=blue,r=12,z=6.227)
        plate_rect(ax,[x+3,350,87,29],title,blue,"none",9.212,tc=PAPER,bold=True,z=6.35)
        pts=axis_poly(ax,x+46,419,23,5+j,90)
        for k,p in enumerate(pts):
            wire(ax,[p,pts[(k+2)%len(pts)]],"#8496b1",2.21,0,z=6.52)
            light_orb(ax,*p,6.154,"#8595b4",z=6.66)
        wire(ax,[(x+43,349),(x+43,331),points[[3,1,2][j]][1]],blue,.945,0,"--",z=6.142)
    plate_rect(ax,[173,400,76,55],fc=PAPER,ec=red,r=7,z=7)
    for k,t in enumerate(["←","→","↓","↑"]):
        plate_rect(ax,[181+(k%2)*24,407+(k//2)*23,20,19],t,PAPER,red,11.71,r=-1,tc=red,z=7.32)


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


DRAW = {
    'motionAids': draw_motionAids,
}
EXAMPLE = sample_motionAids
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
