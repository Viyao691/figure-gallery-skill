"""N18 · 配对变化与双时间线
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10432-8/figures/6

python N18.py --write-example demo.json
python N18.py --data demo.json --out result --format svg pdf png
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
ID = 'N18'
SEED = 18
PALETTE = ['#141bfc', '#eb0a0c', '#111111', '#dfdff1']
SIZE = (9.84, 12.64)
PANELS = [
    ('a', 'testPairs', (0.067, 0.06, 0.907, 0.914)),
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


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


def density(values, xs):
    y = np.asarray(values, float)
    spread = np.std(y)
    h = max(spread * len(y) ** (-.2), np.ptp(xs) / 100, 1e-9)
    counts, edges = np.histogram(y, bins=min(len(y), 250), density=False)
    centres = (edges[:-1] + edges[1:]) / 2
    return np.exp(-.5 * ((xs[:, None] - centres) / h) ** 2) @ counts / (len(y) * h * np.sqrt(2*np.pi))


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


def bimodal_points(rng,n,offset=0):
    group=rng.choice(3,n,p=[.64,.205,.155])
    h=rng.normal(-.35+offset,.467,n)
    v=.413*h+rng.normal(-.14,.266,n)
    h+=np.choose(group,[.62,-.74,.75])
    v+=np.choose(group,[-.42,1.079,1.46])
    return np.c_[h,v]


def hotspot_points(q,xy,cut=(0,0),fs=5.88,fixed=None,rect=None,single=None,counts=True):
    """点按所在网格频数从低到高绘制。四区比例基于全部点，不按绘制范围截断。"""
    pos=np.asarray(xy,float)
    if pos.ndim!=2 or pos.shape[1]!=2 or not len(pos):raise ValueError("点云需为非空两列数组")
    u,v=pos.T
    h,xb,yb=np.histogram2d(u,v,bins=36)
    ix=np.searchsorted(xb[1:-1],u);iy=np.searchsorted(yb[1:-1],v)
    score=np.log1p(h[ix,iy])
    order=np.argsort(score)
    if single is None:
        q.scatter(u[order],v[order],s=1.29,lw=0,c=score[order],cmap="jet",alpha=.679)
    else:q.scatter(u,v,s=1.16,lw=0,c=single,alpha=.502)
    if fixed is None:fixed=[*tight_limits(u),*tight_limits(v)]
    q.set(xlim=fixed[:2],ylim=fixed[2:])
    if cut is not None:
        x,y=cut
        q.axhline(y,color=INK,lw=.738);q.axvline(x,color=INK,lw=.738)
        mask=(u>=x).astype(int)+2*(v>=y)
        if counts:
            for j,num in enumerate(np.bincount(mask,minlength=4)):
                q.text(.053+.897*(j%2),.048+.884*(j//2),f"{100*num/len(v):.1f}",transform=q.transAxes,
                   ha="left" if not j%2 else "right",va="bottom" if j<2 else "top",fontsize=fs,
                   bbox=dict(fc=PAPER,alpha=.793,ec="none",pad=.366))
    if rect is not None:
        a,b,w,h=rect
        q.add_patch(patches.Rectangle((a,b),w,h,fc="none",lw=.925,ec=INK))
        pct=np.mean((u>=a)&(u<a+w)&(v>=b)&(v<b+h))
        if counts:q.text(.954,.93,f"{pct:.1%}",ha="right",transform=q.transAxes,fontsize=fs,
                      va="center",bbox=dict(fc=PAPER,ec="none",pad=.557,alpha=.86))


def density_tiers(q,signals,tones,keys=None,fs=6.13):
    flat=np.concatenate(signals)
    xx=np.linspace(*tight_limits(flat,.077),165)
    for j,v in enumerate(signals):
        u=density(v,xx);u=u/max(1e-13,u.max())
        c=tones[j%len(tones)]
        level=len(signals)-1-j
        q.fill_between(xx,level,level+1.14*u,ec=blend(c,INK,.267),fc=c,lw=.551,alpha=.791)
        q.axhline(level,c=INK,lw=.522)
    q.set_yticks(range(len(signals)),list(reversed(keys)),fontsize=fs) if keys else q.set_yticks([])
    q.set_xlim(min(xx),max(xx));q.set_ylim(-.013,len(signals)+.177)


def sample_testPairs(rng):
    groups = []
    for j in range(16):
        n = 4 if j < 3 or j >= 12 else 14
        base = rng.gamma(3, 0.41, n)
        other = base * rng.uniform(0.68, 1.52, n)
        if j in [6, 7, 8, 10]:
            other = base * rng.uniform(0.144, 0.501, n)
        groups.append([base, other])
    x = np.arange(0, 95, 5)
    times = []
    for j in range(5):
        rate = np.array([7, 2, 6, 1]) if j % 2 == 0 else np.array([3, 2, 8, 2])
        scale = np.array([1, 1, 0.857, 0.58]) if j != 0 else np.array([1, 0.547, 0.527, 0.78])
        curves = np.vstack([rate[np.digitize(x, [15, 42, 73])], (rate * scale)[np.digitize(x, [15, 42, 73])]])
        times.append(np.maximum(curves[:, None, :] + rng.normal(0, 0.437, (2, 7, len(x))), 0))
    clouds = [bimodal_points(rng, 1748, k * 0.49) for k in range(4)]
    tails = [rng.normal(0.5 + k * 0.21, 0.54, (2, 327)) for k in range(6)]
    return dict(a=dict(scores=groups, times=times, x=x, clouds=clouds, peaks=tails, labels=['Pre', 'Post'], names=names(16, 'Pair '), cuts=[15, 42, 73], timeline=[[0, 2, 5, 7], [0, 4, 5, 8]], groups=['Phase I', 'Phase II'], axis='Time (min)'))


def endpoints(q,pairs,labels,tones,fs=6.49):
    values=np.asarray(pairs)
    if values.shape[0]!=2:raise ValueError("配对端点应按两行和相同列序输入")
    x=[0.,1.]
    q.plot(x,values,c="#333333",lw=.685,zorder=1)
    for j,y in enumerate(values):q.scatter(np.full(len(y),j),y,fc=PAPER,ec=tones[j],s=13.77,lw=.784,zorder=3)
    q.set_xlim(-.29,1.31);q.set_xticks(x,labels,fontsize=fs)
    q.set_ylim(*tight_limits(values,.133))


def trace_pairs(ax,rect,traces,x,cuts,unit):
    l,b,w,h=rect
    q=subpanel(ax,[l,b,w*.53,h],6.18,False,3)
    p=subpanel(ax,[l+w*.675,b,w*.315,h],6.06,False,2)
    edge=np.digitize(x,cuts);u=np.asarray(traces)
    if u.shape[0]!=2 or u.shape[2]!=len(x) or u.shape[1]<2:raise ValueError("轨迹需要两组重复观测")
    for k,tab in enumerate(u):
        s=tab.mean(0);se=tab.std(0,ddof=1)/len(tab)**.5
        q.errorbar(x,s,yerr=se,c=color(k),fmt=["o-","s-"][k],ms=2.88,lw=.945,capsize=1.29)
        means=[];err=[]
        for j in range(len(cuts)+1):
            if not np.any(edge==j):raise ValueError("每段至少需要一个时刻")
            r=tab[:,edge==j].mean(1)
            means.append(r.mean());err.append(r.std(ddof=1)/len(r)**.5)
        p.bar(np.arange(len(means))+(k-.5)*.377,means,yerr=err,width=.349,fc=color(k),ec=INK,lw=.366,
              error_kw=dict(elinewidth=.652,capsize=1.2))
    for t in cuts:q.axvline(t,c=INK,lw=.569,ls="--")
    q.set_xlim(min(x),max(x));q.set_xlabel(unit,fontsize=6.62,labelpad=1.32);q.set_ylabel("Score",fontsize=6.57,labelpad=1.45)
    p.set_xticks(range(len(means)),list("IJKL")[:len(means)])


def draw_testPairs(ax,d,i):
    schematic(ax)
    opts=d["labels"];p=PALETTE[:2]
    for k in range(2):
        b= .926 if k==0 else .575
        for j in range(2):
            q=subpanel(ax,[.006+.098*j,b,.094,.063],5.56,True,2)
            hotspot_points(q,d["clouds"][2*k+j],single=color(j),fs=5.43)
            q.tick_params(labelleft=j==0)
            q.set_title(opts[j],fontsize=6.36,pad=1.05)
        for j in range(3):
            q=subpanel(ax,[.258+.126*j,b,.085,.063],5.72,False,2)
            index=j+12*k
            endpoints(q,d["scores"][index],opts,p);q.set_title(d["names"][index],fontsize=6.54,pad=1.09)
    trace_pairs(ax,[.679,.927,.326,.074],d["times"][0],d["x"],d["cuts"],d["axis"])
    for j,seq in enumerate(d["scores"][3:12]):
        r,c=divmod(j,5)
        a=subpanel(ax,[.017+.133*c+(.068 if c>=3 else 0),.815-r*.118,.094,.082],6.12,False,3)
        endpoints(a,seq,opts,p)
        a.set_title("Δ "+f"{np.mean(seq[1])-np.mean(seq[0]):+.2f}",fontsize=6.57,pad=1.37)
    a=subpanel(ax,[.705,.572,.086,.068],6.13,False,2)
    endpoints(a,d["scores"][15],opts,p)
    for j in range(2):
        l=.0+.518*j
        y=.477
        ax.add_patch(patches.Ellipse((l+.021,y+.029),.024,.025,ec=INK,fc=PAPER,lw=1.11))
        ax.plot(l+np.array([.001,.008,.009,.032,.039,.044]),[y-.022,y+.007,y+.013,y+.013,y+.007,y-.022],color=INK,lw=1.04)
        for u in [-1,1]:ax.plot([l+.021,l+.021+.012*u],[y+.006,y-.026],c=INK,lw=1.03)
        steps=vector(d["timeline"][j]);xx=l+.086+.325*(steps-min(steps))/np.ptp(steps)
        ax.plot(xx,np.full(len(xx),y),lw=1.394,c=color(j))
        for t,z in zip(steps,xx):
            ax.text(z,y+.021,f"{t:g} h",ha="center",fontsize=6.75)
            arrow(ax,(z,y),(z,y-.033),color(j))
        ax.text(l+.249,y-.052,d["groups"][j],ha="center",fontsize=7.47,color=color(j))
        for k in range(2):trace_pairs(ax,[l+.013,.309-.135*k,.458,.096],d["times"][1+2*j+k],d["x"],d["cuts"],d["axis"])
        for k in range(3):
            q=subpanel(ax,[l+.011+.095*k,.034,.093,.071],5.76,True,2)
            density_tiers(q,d["peaks"][3*j+k],p)
        q=subpanel(ax,[l+.359,.034,.1,.071],5.8,False,2)
        means=np.array(d["peaks"][3*j:3*j+3]).mean(2)
        for k,s in enumerate(means):q.plot([k-.135,k+.135],s,lw=.629,c=INK)
        for k in range(2):q.scatter(np.arange(3)+(k-.5)*.27,means[:,k],fc=PAPER,ec=p[k],lw=.849,s=13.3)
        q.set_xticks(range(3),list("ABC"))
    ax.legend(handles=[Line2D([],[],c=c,marker="o",ms=3.53,label=t) for c,t in zip(p,opts)],
         loc="center",bbox_to_anchor=(.884,.768),fontsize=8.41)
    panel_letters(ax,[(-.041,1.025),(.621,1.025),(-.041,.909),(.416,.909),(-.041,.797),(.424,.797),(-.041,.666),
                       (.625,.666),(-.042,.531),(-.041,.132),(.484,.531),(.484,.132)])


def panel_letters(ax,coords,fs=10.16,start=0):
    for j,row in enumerate(coords):
        x,y,*tag=row
        ax.text(x,y,tag[0] if tag else chr((65 if ID.startswith("S") else 97)+j+start),fontsize=fs,weight="bold",va="top")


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


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'testPairs': draw_testPairs,
}
EXAMPLE = sample_testPairs
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
