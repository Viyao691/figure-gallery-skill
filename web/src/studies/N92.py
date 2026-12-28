"""N92 · 仿生传感器的部位与信号对应图
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-024-48903-z/figures/1

python N92.py --write-example demo.json
python N92.py --data demo.json --out result --format svg pdf png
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
ID = 'N92'
SEED = 92
PALETTE = ['#F7C9C7', '#B77776', '#6BD4D8', '#E8D678']
SIZE = (11.3, 10.408)
PANELS = [
    ('a', 'rowLocator', (0.012, 0.038, 0.973, 0.953)),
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


def soft_path(ax,p,c=INK,lw=1,ls="-",z=2,fc="none"):
    n=(len(p)-1)//3
    if not n or len(p)!=3*n+1:raise ValueError("三次曲线每段需两控制点和终点")
    b=patches.PathPatch(Shape(p,[Shape.MOVETO]+[Shape.CURVE4]*3*n),fc=fc,ec=c,lw=lw,ls=ls,zorder=z,capstyle="round")
    ax.add_patch(b)
    return b


def sample_rowLocator(rng):
    x = np.linspace(0, 1, 160)
    v = 2 * np.pi * x
    ys = [np.cos(v * 3.56 + 1.231) * 0.477 + 0.5 + 0.044 * np.sin(17 * v), 0.55 - 0.364 * np.cos(4.13 * v) + 0.073 * np.cos(12.4 * v), 1 / (1 + np.exp(12 * (0.277 - x))), 0.08 + 0.84 * (0.5 - 0.496 * np.cos(3.307 * v)) ** 4]
    return dict(a=dict(names=['Flexible cuff', 'Surface patch', 'Folded ribbon', 'Segmented gripper'], labels=['Pressure', 'Strain', 'Response', 'Volume'], arrows='Time', slots=['vessel', 'heart', 'pouch', 'sac'], series=[dict(x=x, y=s) for s in ys], amplitudes=[8.66, 12.37, 10.71, 11.193], focus=[[151, 403], [119, 347], [111, 240], [102, 99]]))


def locus_icon(ax,x,y,r,kind,z=3,fade=.0):
    c=blend("#b13d42",PAPER,fade)
    pink=blend("#f4b6a8",PAPER,fade);dark=blend("#79262a",PAPER,fade)
    def p(v):return np.asarray(v)*r+[x,y]
    def tube(v,w,t=c):
        for j,k in enumerate([1,.742,.416,.186]):
            soft_path(ax,p(v)+np.array([-.013*j*r,.007*j*r]),blend(t,PAPER,[.037,.11,.34,.576][j]),max(.648,w*k*r),z=z+.027*j)
    if kind=="heart":
        tube([[-.043,.38],[.49,.85],[.06,1.14],[.36,1.34]],.42)
        tube([[-.27,-.037],[-.65,.19],[-.38,.96],[-.67,1.037]],.235)
        for j in range(7):
            a=j/7
            pts=p([(-.837,.408),(-.861,-.223),(-.081,-.962),(.529,-.937),(.941,-.421),
                  (.874,.199),(.407,.543),(.011,.829),(-.786,.975),(-.837,.408)])
            soft_path(ax,(pts-[x,y])*(1-.751*a)+[x-r*a*.154,y+r*.183*a],dark if not j else "none",.571,z=z+.22+j*.018,fc=blend(c,pink,.84*a))
        tube([[-.341,.642],[-.08,.346],[.078,.143],[-.202,-.515]],.043,dark)
        tube([[-.011,.131],[.377,.116],[.428,-.282],[.433,-.472]],.041,dark)
    elif kind=="vessel":
        tube([[.074,-1.465],[.57,-.444],[-.593,.985],[.41,1.561]],.352)
        tube([[.258,-.751],[.814,-.64],[.557,-.23],[1.007,.156]],.121)
        tube([[.733,-.204],[1.04,.114],[.635,.527],[.687,.776]],.067)
    elif kind=="pouch":
        for j in range(8):
            k=j/8
            points=p([(-.53,.429),(-.088,1.193),(1.05,1.112),(.95,.04),(.84,-1.175),(-.31,-1.09),(-.693,-.83),
                      (-.891,-.679),(-.492,-.519),(-.45,-.434),(-.062,-.376),(-.773,.089),(-.53,.429)])
            soft_path(ax,(points-[x,y])*(1-.646*k)+[x+.322*k*r,y+.493*r*k],"none",z=z+.11+j*.022,fc=blend(pink,c,k*.941))
        tube([[-.521,.297],[-.941,.772],[-.916,1.12],[-1.07,1.331]],.256,pink)
        tube([[-.51,-.643],[-1.278,-.648],[-1.344,-1.307],[-1.039,-1.406]],.269,pink)
    elif kind=="sac":
        for a in [-1,1]:
            tube([[a*.271,.315],[a*.745,.811],[a*.98,.864],[a*1.18,1.172]],.086,pink)
        tube([[0,-.55],[0,-.91],[-.14,-.966],[0,-1.27]],.287,pink)
        light_orb(ax,x,y,.911*r,blend("#9f5a4d",PAPER,.31+fade*.6),.773*r,z=z+.25,steps=11)
    else:raise ValueError("请指定受支持的定位符号")


def torso_hint(ax):
    for side in (-1,1):
        path=np.array([(0,522),(39,522),(14,467),(83,449),(116,443),(119,442),(132,404),(147,354),
             (122,303),(93,278),(83,220),(107,139),(97,98),(91,65),(92,43),(96,27),(91,0),(4,0),(0,36)])
        for j in range(8):
            p=path*np.array([side*(1-.053*j),1])+[99,0]
            soft_path(ax,p,"none",.2,z=.315+j*.023,fc=blend("#fbcbc6",PAPER,.18+.081*j))
    for j,c in enumerate(["#c86f73","#8a83b5"]):
        for k in [-1,1]:
            x=95+7*j
            soft_path(ax,[(x,355),(x-18*k,423),(x+12*k,425),(x+101*k,411-12*k)],c,2.17,z=.748)
            soft_path(ax,[(x,357),(x+2*k,270),(x+12*k,201),(x+13*k,181),(x+45*k,143),(x+68*k,71),(x+72*k,51)],
                      blend(c,PAPER,.275),5.69,z=.743)
            for h in range(8):
                y=408-h*13
                soft_path(ax,[(x,y),(x+83*k,y+57),(x+69*k,y-12),(x+k*22,y-14)],blend(c,PAPER,.338),.984,z=.938)
    for k,x,y,r in [("heart",95,351,32),("pouch",98,249,29),("sac",95,110,24)]:
        locus_icon(ax,x,y,r,k,1.342,.199)
    for j in range(11):
        t=j/11
        for y,h in [(510+j*4,4.6),(0+j*5,5.21)]:
            ax.add_patch(patches.Rectangle((0,y),243,h,ec="none",fc=PAPER,alpha=.876*(t if y>100 else 1-t),zorder=2.14))


def folded_shape(ax,x,y,r,k,stage,amplitude):
    t=np.linspace(-1,1,17)
    c=["#efd581","#a1d5e6","#efd15d","#ffdf54"][k]
    for j in range([1,3,2,2][k]):
        a=[-.36,np.pi/3*j,0,.885*j-.42][k]
        q=np.c_[r*t,amplitude*np.sin(3.771*t+1.584*stage)*(.56+stage*.171)]
        if k==1 and stage>0:q[:,1]=amplitude*(2.269-stage*.361)*t*t-5
        if k==2:q[:,1]+=((j-.5)*13.64)*(1-t**6)
        u=q @ np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+[x,y]
        v=np.gradient(u,axis=0)
        n=np.c_[-v[:,1],v[:,0]]/np.linalg.norm(v,axis=1)[:,None]
        for m in range(len(t)-1):
            p=[u[m]-4*n[m],u[m+1]-4*n[m+1],u[m+1]+4*n[m+1],u[m]+4*n[m]]
            shape_fill(ax,p,blend(c,INK if m%5==0 else PAPER,.433 if m%5==0 else .251),"#866e47",.32,3+m*.019)
        wire(ax,u,blend(c,PAPER,.656),.733,0,z=3.529)


def draw_rowLocator(ax,d,i):
    drawing_board(ax,641,568)
    torso_hint(ax)
    for j,y in enumerate([487,344,203,63]):
        sheet_note(ax,206,y+63,"ABCD"[j]+"     "+d["names"][j],11.547,b=True,ha="left")
        sheet_note(ax,571,y+39,d["labels"][j],10.14,b=True)
        if j in (0,1,2,3):
            u,v=d["focus"][j]
            soft_path(ax,[(u,v),(u+51,v+(42 if j!=2 else -19)),(202,y+19),(229,y+19)],"#6a7072",.825)
            plate_rect(ax,[u-8,v-7,16,14],fc="none",ec="#e3bf49",lw=.886,z=2.359,pattern="--")
        for k in range(3):
            x=242+69*k
            folded_shape(ax,x,y+(16 if k!=1 else -21),34 if not k else 23,j,k,d["amplitudes"][j])
            if k<2:
                wire(ax,[[x+18,y-1-33*k],[x+44,y-29+26*k]],"#63cace",2.163,10.515,bend=.42)
        shape_fill(ax,[(402,y+24),(461,y+2),(403,y-17)],"#e7e0fc",z=1.011)
        locus_icon(ax,469,y,31.6,d["slots"][j])
        t,v=paired(d["series"][j])
        if np.ptp(v)<=0 or min(np.diff(t))<=0:raise ValueError("波形为变化序列，时间应递增")
        wire(ax,np.c_[532+97*(t-t.min())/np.ptp(t),y-26+49*(v-v.min())/np.ptp(v)],INK,1.053,0)
        wire(ax,[[524,y-28],[524,y+24]],INK,1.182,8.495)
        wire(ax,[[524,y-28],[570,y-28]],INK,1.182,8.495)
        sheet_note(ax,549,y-39,d["arrows"],8.809,b=True)
        sheet_note(ax,511,y-3,"Scaled",8.063,rot=90)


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


DRAW = {
    'rowLocator': draw_rowLocator,
}
EXAMPLE = sample_rowLocator
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
