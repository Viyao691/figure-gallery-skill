"""N356 · 机器人分层决策架构
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s42256-023-00709-2/figures/4

python N356.py --write-example demo.json
python N356.py --data demo.json --out result --format svg pdf png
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
ID = 'N356'
SEED = 356
PALETTE = ['#D9EAD3', '#B4A7D6', '#F6B26B', '#B9342F']
SIZE = (10.594, 13.528)
PANELS = [
    ('a', 'policyLoop', (0.01, 0.542, 0.98, 0.447)),
    ('b', 'multiplePolicies', (0.01, 0.036, 0.98, 0.481)),
]
MARKS = [[0.009, 0.995], [0.009, 0.525]]
DESIGN = {'letter': 13.25}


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


def metal_arm(ax,x,y,size,angles):
    """底座固定在 (x,y)，各节方向为画板中的绝对角。"""
    g="#87898c"
    plate_rect(ax,[x-.48*size,y,.96*size,.323*size],fc="#9b9a9d",ec=g,r=2.412,z=3.116)
    p=np.array([x,y+size*.21])
    for j,(theta,length) in enumerate(zip(angles,[1.15,1.06,.74,.44])):
        v=np.deg2rad(theta)
        u=np.array([np.cos(v),np.sin(v)]);n=u[::-1]*[1,-1]
        q=p+size*length*u;z=3.22+.1*j
        for k in range(8):
            a=.224*size*(1-.088*j);b=a*(1-k/8)
            shape_fill(ax,[p-b*n,p+b*n,q+b*.739*n,q-b*.739*n],blend(g,PAPER,.381+.075*k),z=z+k*.005)
        light_orb(ax,*p,.22*size,g,edge="#76747b",z=z+.056,steps=3)
        light_orb(ax,*p,.11*size,"#282a2c",z=z+.077,steps=2)
        p=q
    for s in (-1,1):
        wire(ax,[p+n*.171*s*size,p+.272*size*u+n*.171*s*size,p+.418*size*u+n*.072*s*size],"#494a4d",1.318,0,z=4)
    for j,(dx,dy,c) in enumerate([(1,0,"#1c88bd"),(0,1,"#c53b35"),(-.71,-.49,"#45ad85")]):
        wire(ax,[p,p+size*.688*np.array([dx,dy])],c,.776,6.514,z=4.117)


def sample_controllers(rng):
    a = dict(labels=['Hybrid learning procedure and neural network architecture', 'Demonstrator', 'Generator', 'Policy network', 'State', 'Actions', 'Environment', 'Lower-level\ncontroller', 'BC', 'GAIL', 'Discriminator', 'Demonstrations', 'Target states', 'Generator states', 'Keyboard controls', 'Expert states', 'Policy inputs', 'Reward signal', 'Learning', 'Experts'], layout=[8, 9, 9, 9, 4], history=['N', 'N − 1', 'N − 2', 'N − 3'], pose=[77, 116, 197, 260], keys=rng.random((5, 14)))
    b = dict(labels=['Hierarchical framework and architecture', 'Training stages', 'Supervised\nlearning', 'Imitation\nreward', 'Environment\nfeedback', 'Expert weights', 'Mixture network', 'State history', 'Expert policies', 'Blending', 'Environment', 'Lower-level\ncontroller', 'Sequence of observations', 'Inputs', 'Action space'], names=['Pull', 'Pick and drop', 'Rotate', 'Pick and place', 'Pick and insert', 'Push', 'Push button'], weights=rng.random(7), pose=a['pose'], layers=[6, 5, 5, 4], tempo=rng.random((3, 5, 6)))
    return dict(a=a, b=b)


def policy_memory(ax,x,y,values):
    for j,k in enumerate(values[::-1]):
        c=blend("#b9241e","#f4bc6e",j/max(1,len(values)-1))
        plate_rect(ax,[x-26,y+j*11,52,16],fc=c,ec="#8d4e30",lw=.471,z=2.13+.143*j)
        plate_rect(ax,[x-26,y+j*11+9,52,13],fc=c,ec="#8d4e30",lw=.457,r=-1,z=2.211+.143*j)
        sheet_note(ax,x,y+j*11+6,k,7.629)


def draw_policyLoop(ax,d,i):
    drawing_board(ax,566,327);t=d["labels"];edge="#8d9397"
    sheet_note(ax,283,318,t[0],11.975,b=True)
    for x,y,w,h,c,r in [(5,184,152,119,"#dcebd3",19),(5,93,74,64,"#b5a7d9",9),(85,93,72,64,"#d5a6b9",9),
                       (194,94,332,209,"#eaf1f2",27),(207,103,153,171,"#cfe0e3",21),(398,103,117,171,"#e3e3e3",18),
                       (414,112,94,136,"#f3f3f3",16),(273,4,201,75,"#ffcd9a",11)]:
        plate_rect(ax,[x,y,w,h],fc=c,ec=edge if w>90 else "none",lw=.612,r=r,z=.723)
    for j,(x,y) in enumerate([(80,294),(350,294),(284,263),(226,243),(345,243),(457,263),(462,233),(43,132),(121,132),(373,70)]):
        sheet_note(ax,x,y,t[j+1],10.258 if j>6 else 8.917,b=True)
    tint_array(ax,16,249,91,30,d["keys"],INK,lf="#727172",lw=.392)
    sheet_note(ax,39,240,t[14],7.051)
    policy_memory(ax,91,186,d["history"])
    sheet_note(ax,130,230,t[15],7.255,rot=90)
    sheet_note(ax,43,111,t[18],8.342)
    sheet_note(ax,121,111,t[19],8.342)
    tier_net(ax,225,122,116,113,d["layout"],"#787c86",3.765,False)
    for j,n in enumerate(d["layout"]):sheet_note(ax,225+j*116/(len(d["layout"])-1),112,str(n),7.574)
    metal_arm(ax,466,129,29.3,d["pose"])
    tier_net(ax,293,14,69,45,[4,5,5,3],INK,2.428,True)
    for j,k in enumerate([11,12,13]):
        y=14+j*18
        sheet_note(ax,414,y,t[k],8.523)
    sheet_note(ax,377,201,t[16],7.261,rot=90)
    sheet_note(ax,493,83,t[17],8.192)
    for p,c in [([(80,184),(80,170),(44,170),(44,157)],"#c5dcb4"),([(80,170),(120,170),(120,157)],"#c5dcb4"),
                 ([(44,93),(44,82),(179,82),(179,201),(194,201)],"#d6cde6"),([(121,93),(121,46),(273,46)],"#e7cbd9"),
                 ([(522,218),(553,218),(553,67),(474,67)],"#cedee3"),([(272,24),(67,24),(67,68),(328,68),(328,94)],"#cedee3")]:
        wire(ax,p,c,8.474,9.482,z=.48)
    for a,b in [((157,218),(194,218)),((360,161),(398,161)),((398,252),(360,252))]:wire(ax,[a,b],edge,1.326,7.834)


def draw_multiplePolicies(ax,d,i):
    drawing_board(ax,566,350);t=d["labels"];g="#7b8085"
    sheet_note(ax,283,342,t[0],11.71,b=True)
    for x,y,w,h,c in [(4,230,178,83,"#ebf0f0"),(4,112,126,104,"#dddddd"),(156,112,26,104,"#e5e5e5"),
            (237,19,95,305,"#eeeeee"),(373,92,26,141,"#e1e1e1"),(419,112,22,105,"#d5d5d5"),
            (449,20,110,295,"#e3e3e3"),(456,113,96,179,"#f2f2f2")]:
        plate_rect(ax,[x,y,w,h],fc=c,ec=g,r=min(16,w*.286),lw=.533,z=.527)
    for x,y,k,rot in [(87,322,1,0),(142,222,5,0),(65,204,6,0),(40,39,7,0),(284,315,8,0),(430,164,9,90),
                 (504,304,10,0),(504,271,11,0),(503,103,12,0),(169,163,13,90),(385,255,14,0)]:
        sheet_note(ax,x,y,t[k],8.435,b=True,rot=rot)
    for k in range(3):
        x=35+57*k;plate_rect(ax,[x-25,238,50,40],t[2+k],"#f8f8f8",g,7.362,r=5)
        plate_rect(ax,[x-20,294,40,13],str(k+1),"#dddddd",g,8.019,r=2)
        wire(ax,[(x,294),(x,278)],g,1.363,7.116)
        tint_array(ax,460+29.568*k,44,26,44,d["tempo"][k],["#f7f0f3","#738668","#626173"],"none",0)
    tier_net(ax,18,129,96,63,d["layers"],"#77464c",3.92)
    policy_memory(ax,37,51,["t","t − 1","t − 2","t − 3"])
    metal_arm(ax,505,142,37.812,d["pose"])
    colorscheme=["#c0b0dd","#acc6ed","#b4d7ea","#c3e2b9","#ffdc9f","#f6b78b","#e9a9a8"]
    for k,v in enumerate(d["weights"]):
        dy=280/len(d["weights"]);y=310-dy*(k+.5);c=colorscheme[k%7]
        plate_rect(ax,[250,y-dy*.472,69,dy*.943],fc=c,ec=g,lw=.525,r=6)
        sheet_note(ax,284,y+dy*.297,d["names"][k],7.641)
        tier_net(ax,266,y-dy*.309,36,dy*.436,[3,3,3,3],INK,2.07,False)
        yy=214-103*k/max(1,len(d["weights"])-1)
        soft_path(ax,[(319,y),(341,y),(355,yy),(385,yy)],blend(g,PAPER,.154),.53+v*1.808)
        plate_rect(ax,[385-7*v,yy-7*v,14*v,14*v],fc="#555555",ec=g,r=-1,z=2.741)
        wire(ax,[(74,112),(74,6+k*1.4),(210+k*1.54,6+k*1.4),(210+k*1.54,y),(250,y)],c,1.945,6.927,z=.41)
        h=199-76*k/max(1,len(d["weights"])-1)
        wire(ax,[(130,h),(155,h)],g,.658,4.573)
        sheet_note(ax,142,h+4,f"{v:.2f}",5.975)
    for x,u in [(399,418),(441,450)]:wire(ax,[(x,165),(u,165)],INK,.762,6.468)
    wire(ax,[(93,230),(93,216)],g,1.36,6.484)


def tint_array(ax,x,y,w,h,values,c,lf=PAPER,lw=.63,z=2):
    from matplotlib.collections import PolyCollection
    a=np.asarray(values,float)
    if a.ndim!=2 or not np.isfinite(a).all():raise ValueError("需给出完整二维色块")
    rows,cols=a.shape
    fac=np.array([w/cols,h/rows])
    e=np.indices(a.shape)[::-1].reshape(2,-1).T
    xy=(e[:,None,:]+np.array([[0,0],[1,0],[1,1],[0,1]]))*fac+[x,y]
    t=np.clip(a[::-1,:].ravel(),0,1)[:,None]
    if isinstance(c,list):
        cm=colors.LinearSegmentedColormap.from_list("series",c)
        fc=cm(t.ravel())
    else:fc=t*np.asarray(colors.to_rgb(c))+(1-t)*np.asarray(colors.to_rgb(PAPER))
    ax.add_collection(PolyCollection(xy,fc=fc,ec=lf,lw=lw,zorder=z))


def tier_net(ax,x,y,w,h,layers,c=INK,r=3,full=True):
    for j,n in enumerate(layers):
        if n<1 or len(layers)<2:raise ValueError("给出至少两列，节点数为正数")
        xx=x+w*j/(len(layers)-1)
        t=np.linspace(-1,1,n) if n>1 else np.array([0.])
        ys=y+.5*h+.5*h*n/max(layers)*t
        if j:
            for a in last:
                for k,b in enumerate(ys):
                    if full or abs(a-b)<.517*h:wire(ax,[[left,a],[xx,b]],c,.388,0,z=2.21)
        for u in ys:plate_rect(ax,[xx-r,u-r,2*r,2*r],fc=PAPER,ec=c,lw=.722,r=-1,z=2.46)
        last=ys;left=xx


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
    'multiplePolicies': draw_multiplePolicies,
    'policyLoop': draw_policyLoop,
}
EXAMPLE = sample_controllers
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
