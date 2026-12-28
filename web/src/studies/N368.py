"""N368 · 博弈选择与网络关系更新
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-020-20436-1/figures/1

python N368.py --write-example demo.json
python N368.py --data demo.json --out result --format svg pdf png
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
ID = 'N368'
SEED = 368
PALETTE = ['#f55f58', '#40b6c1', '#94bc48']
SIZE = (12.197, 8.743)
PANELS = [
    ('a', 'gameUpdate', (0.008, 0.041, 0.985, 0.951)),
]
MARKS = [[]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def axis_poly(ax,x,y,r,n=6,turn=0):
    t=np.linspace(0,2*np.pi,n,endpoint=False)+np.deg2rad(turn)
    return np.c_[x+r*np.cos(t),y+r*np.sin(t)]


def sample_imitate(rng):
    return dict(a=dict(round=[[0, 2], [1, 3], [2, 1], [3, 0], [4, 1]], initial=[0, 1, 1, 1, 0], weights=rng.uniform(0.116, 1, (5, 5)), payoff=[[[0, 0], [3, -1]], [[-1, 3], [2, 2]]], copy=[2, 0], styles=['Spite', 'Social'], labels=['Player', 'selects', 'If better', 'Round avg.', 'Game play', 'Link reinforcement', 'Imitation'], notes=['Each player chooses a partner.\nThe line width reflects the\ncurrent connection weight.\nThe highlighted edge shows\none selected interaction.', 'For the selected pair, look up\nthe two strategies in the table.\nThe first payoff is for the\ninitiator and the second is for\nthe partner.', 'Compare the average payoffs\nfor the highlighted pair.\nThe first player adopts the\nother strategy only if that\naverage is strictly higher.']))


def draw_gameUpdate(ax,d,i):
    drawing_board(ax,660,445);t=d["labels"];a=list(d["initial"]);n=len(a);W=np.array(d["weights"]);pay=np.asarray(d["payoff"]);green="#83b230"
    if W.shape!=(n,n) or min(W.ravel())<0:raise ValueError("边权表应为人数乘人数的非负矩阵")
    def dot(x,y,k,styles,r=9.449):
        plate_rect(ax,[x-r,y-r,r*2,r*2],str(k+1),color(styles[k]),PAPER,10.845,.822,-1,PAPER,True,z=3.747)
    def net(x,y,styles,w,active=None,c=green):
        p=axis_poly(ax,x,y,60,n,0)
        for j in range(n):
            for k in range(n):
                if j==k or w[j,k]<=0:continue
                u,v=p[j],p[k];s=(v-u)/np.linalg.norm(v-u)
                wire(ax,[u+8*s,v-9*s],"#b6b6b6",.227+1.121*w[j,k],5.7,bend=.09,z=2.46)
        if active:
            u,v=p[active];s=(v-u)/np.linalg.norm(v-u)
            wire(ax,[u+9*s,v-10*s],c,2.872,10.323,bend=.098,z=3.226)
        for j,(u,v) in enumerate(p):dot(u,v,j,styles)
    for y in [297,185]:wire(ax,[(1,y),(658,y)],"#757575",.947,0,":")
    for j,y in enumerate([365,242,97]):
        sheet_note(ax,12,y,f"({j+1})",11.373,b=True)
        wire(ax,[(436,[312,190,5][j]),(436,[441,286,178][j])],"#bbb",.935,0)
        sheet_note(ax,450,[435,280,172][j],t[j+4],12.608,b=True,ha="left",ital=True)
        sheet_note(ax,450,[419,263,154][j],d["notes"][j],10.872,ha="left",va="top")
    for j,x in enumerate([100,249,380]):
        sheet_note(ax,x,434,f"{t[0]} {j+1 if j<2 else 'N'} {t[1]}",10.528,b=True)
        if j<2:net(x,364,a,W,d["round"][j])
        else:sheet_note(ax,x,360,"…",24.651,"#777777")
    u,v=d["round"][0]
    for j,x in enumerate([46,108]):
        k=[u,v][j];dot(x,242,k,a,12.43);sheet_note(ax,x,267,d["styles"][a[k]],10.98,b=True)
    wire(ax,[(60,242),(95,242)],green,3.176,11.44)
    for x in [202,263]:wire(ax,[(x,201),(x,280)],INK,.95,0)
    for y in [228,261]:wire(ax,[(145,y),(329,y)],INK,.986,0)
    for j,s in enumerate(d["styles"]):
        sheet_note(ax,172,244-32*j,s,10.875,b=True)
        sheet_note(ax,231+62*j,272,s,11.043,b=True)
        for k in range(2):sheet_note(ax,231+62*k,244-32*j,", ".join(map(str,pay[j,k])),11.76)
    dot(359,242,u,a,12.166);dot(415,242,v,a,12.166)
    wire(ax,[(372,242),(401,242)],green,3.533,11.781)
    sheet_note(ax,388,266,f"{pay[a[u],a[v],0]:+g}",11.772,b=True)
    scores=[[] for k in a];w=W.copy()
    for u,v in d["round"]:
        r,s=pay[a[u],a[v]]
        scores[u].append(r);scores[v].append(s)
        w[u,v]=max(0,w[u,v]+r)
    u,v=d["copy"];new=a.copy()
    if not scores[u] or not scores[v]:raise ValueError("比较对象必须参加过本轮互动")
    f,g=np.mean(scores[u]),np.mean(scores[v])
    if g>f:new[u]=a[v]
    net(127,110,a,W,[u,v],"#5b69bc")
    net(353,110,new,w/max(w.max(),1))
    sheet_note(ax,239,119,t[2],11.817,b=True)
    wire(ax,[(214,98),(263,98)],"#747474",7.419,13.61)
    for j,x in enumerate([127,353]):
        sheet_note(ax,x,36,t[3]+f"     {f:.2f}  /  {g:.2f}",10.625,b=True)
        dot(x-30,14,u,new if j else a,11);dot(x+30,14,v,new if j else a,11)
        sheet_note(ax,x,14,"<" if f<g else "≥",15.614)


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
    'gameUpdate': draw_gameUpdate,
}
EXAMPLE = sample_imitate
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
