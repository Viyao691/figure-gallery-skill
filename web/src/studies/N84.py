"""N84 · 推导文本与几何构造逐项对应
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-023-06747-5/figures/5

python N84.py --write-example demo.json
python N84.py --data demo.json --out result --format svg pdf png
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
ID = 'N84'
SEED = 84
PALETTE = ['#F9CB9C', '#4D934D', '#A4C2F4', '#016502']
SIZE = (8.59, 8.65)
PANELS = [
    ('a', 'proofTrace', (0.022, 0.046, 0.954, 0.942)),
]
MARKS = [[]]
DESIGN = {'font': 8.39}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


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


def sample_constructions(rng):
    return dict(a=dict(corners=[[0.56, 1.45], [0, 0], [1.63, -0.073]], context='Geometry of an acute triangle', heading=['Initial construction', 'Segment calculations', 'Auxiliary construction'], steps=['Set the three vertices A, B and C.', 'Drop perpendiculars from C to AB and B to AC.', 'Use the midpoint O of BC to draw the diameter circle.', 'Join the two feet N, M and plot the third altitude.'], legend=['Input vertex', 'Calculated point', 'Construction circle', 'Auxiliary line']))


def triangle_measure(points):
    a,b,c=np.asarray(points,float)
    def foot(x,y,z):
        v=z-y
        return y+v*((x-y) @ v)/(v @ v)
    def circ(x,y,z):
        matrix=2*np.array([y-x,z-x])
        if abs(np.linalg.det(matrix))<1.e-10:raise ValueError("三点不能共线")
        centre=np.linalg.solve(matrix,np.array([y @ y-x @ x,z @ z-x @ x]))
        return centre,np.linalg.norm(centre-x)
    if any((y-x) @ (z-x)<=0 for x,y,z in ((a,b,c),(b,c,a),(c,a,b))):raise ValueError("此构形仅示范锐角三角形")
    o=(b+c)*.5;n=foot(c,a,b);m=foot(b,a,c);p=foot(a,b,c)
    pos=dict(A=a,B=b,C=c,O=o,N=n,M=m,P=p)
    circles=[(o,np.linalg.norm(b-c)/2),circ(a,n,m),circ(m,c,p)]
    return pos,circles


def draw_proofTrace(ax,d,i):
    schematic(ax)
    pos,circles=triangle_measure(d["corners"])
    ax.text(.018,.964,d["context"],fontsize=10.47,weight="bold")
    for j,txt in enumerate(d["steps"]):
        ax.text(.026,.921-.029*j,f"{j+1}.  "+txt,fontsize=8.18,
            bbox=dict(fc="#d9eed0" if j==1 else PAPER,ec="none",pad=.41))
    arrow(ax,(.262,.813),(.262,.748))
    for j,y in enumerate([.729,.412]):
        ax.text(.049,y,d["heading"][j],fontsize=9.14,weight="bold")
    for j,(key,p) in enumerate(pos.items()):
        y=.694-.0272*j
        tone=blend(color(1 if j<3 else 0),PAPER,.61)
        ax.text(.062,y,key,fontsize=8.56,bbox=dict(fc=tone,ec="none",pad=1.23))
        ax.text(.105,y,f"= ( {p[0]: .4f} , {p[1]: .4f} )",family="DejaVu Sans Mono",fontsize=7.94)
        ax.text(.339,y,["input","input","input","midpoint B C","foot C → AB","foot B → AC","foot A → BC"][j],
                 fontsize=7.92,bbox=dict(fc=tone,ec="none",pad=1.17))
        ax.plot([.026+j*.002,.026+j*.002,.054],[.394,y,y],lw=.49,c="#b1b2af")
    arrow(ax,(.262,.495),(.262,.436))
    for k,(p,q) in enumerate(["AB","AC","BC","CN","BM","AP","MN","ON","OM","OB","OC"]):
        y=.373-.0237*k
        ax.text(.046,y,f"[{k+1:02d}]",fontsize=7.96,bbox=dict(fc=blend(color(k),PAPER,.47),ec="none",pad=1.07))
        v=pos[p]-pos[q]
        ax.text(.124,y,f"{p}{q}   dx {v[0]: .3f}    dy {v[1]: .3f}    |{p}{q}| {np.linalg.norm(v):.3f}",family="DejaVu Sans Mono",fontsize=7.45)
    for j,name in enumerate(d["legend"]):
        ax.text(.017,.092-.026*j,"Abc",fontsize=7.63,bbox=dict(fc=blend(color([1,0,3,2][j])),ec="none",pad=.78))
        ax.text(.072,.092-.026*j,name,fontsize=7.6)
    for k in (0,1):
        q=ax.inset_axes([.532,.557-.507*k,.461,.437])
        q.set_aspect("equal");q.set_axis_off()
        for r,(o,h) in enumerate(circles):
            q.add_patch(patches.Circle(o,h,ec=color(3) if not r else INK,lw=1.33 if not r else 1.04,fc="none"))
        for p,z in ["AB","AC","BC","CN","BM","MN"]+(["AP","ON","OM","MP"] if k else []):
            q.plot(*np.array([pos[p],pos[z]]).T,lw=1.11,c=color(3) if p+z in ("MN","CN","BM") else "#2776b6" if p+z=="MP" else INK)
        xy=np.array(list(pos.values()))
        q.scatter(*xy.T,s=[29,24,24,92,25,25,24],ec=INK,fc=[INK,INK,INK,color(1),INK,INK,INK],lw=.62,zorder=5)
        line=np.vstack([np.array([o-h,o+h]) for o,h in circles])
        q.set(xlim=tight_limits(line[:,0],.087),ylim=tight_limits(line[:,1],.085))
        point_names(q,xy,[(name,*p,INK,(0,9)) for name,p in pos.items()],block=3.67,fs=8.57)
    ax.text(.769,.511,d["heading"][2],ha="center",fontsize=8.27)
    arrow(ax,(.77,.502),(.77,.471))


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


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


def point_names(ax,xy,items,block=6,fs=8.8):
    """按排版点距试排，优先避开所有点、相邻标签和边框。"""
    from matplotlib.textpath import TextPath
    ax.get_xlim();ax.get_ylim()  # 在计算字距前刷新惰性缩放。
    scatter=np.array(ax.transData.transform(np.asarray(xy,float)))*72/ax.figure.dpi
    frame=np.array(ax.bbox.extents)*72/ax.figure.dpi
    reserved=[(x-block,y-block,x+block,y+block) for x,y in scatter]
    for name,a,b,c,prefer in items:
        x,y=ax.transData.transform((a,b))*72/ax.figure.dpi
        bounds=TextPath((0,0),str(name),size=fs).get_extents()
        w,h=max(fs*.27,bounds.width*.5)+1.7,fs*.56+1
        def cost(delta):
            u,v=x+delta[0],y+delta[1]
            box=(u-w,v-h,u+w,v+h)
            edge=sum(max(0,z) for z in (frame[0]+2-box[0],frame[1]+2-box[1],box[2]-frame[2]+2,box[3]-frame[3]+2))
            overlap=sum(max(0,min(box[2],t)-max(box[0],s))*max(0,min(box[3],q)-max(box[1],r)) for s,r,t,q in reserved)
            return 50*edge+overlap,box
        options=[prefer]
        for off in (0,5,11,17,25):
            dx,dy=w+block+off,h+block+off
            options+=[(dx,0),(-dx,0),(0,-dy),(0,dy),(dx,-dy),(-dx,dy),(dx,dy),(-dx,-dy)]
        chosen=min(options,key=lambda p:cost(p)[0])
        reserved.append(cost(chosen)[1])
        ax.annotate(str(name),(a,b),xytext=chosen,textcoords="offset points",ha="center",va="center",color=c,fontsize=fs)


DRAW = {
    'proofTrace': draw_proofTrace,
}
EXAMPLE = sample_constructions
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
