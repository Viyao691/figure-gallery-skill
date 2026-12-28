"""N373 · 并行干预时间线与分面响应曲线
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s43587-026-01238-4/figures/6

python N373.py --write-example demo.json
python N373.py --data demo.json --out result --format svg pdf png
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
ID = 'N373'
SEED = 373
PALETTE = ['#d20050', '#828282', '#468ee5', '#f07c1b']
SIZE = (12.31, 8.91)
PANELS = [
    ('a', 'pairedTimeline', (0.057, 0.068, 0.907, 0.872)),
]
MARKS = [[]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def legend(ax, columns=2):
    if small(ax):
        return
    handles, labels = ax.get_legend_handles_labels()
    if handles and len(handles) <= 6:
        ax.legend(loc="best", ncol=columns, fontsize=5.8, handlelength=1.3,
                  borderaxespad=.3, labelspacing=.3, columnspacing=.8, handletextpad=.45)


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


def survey_groups(rng, counts, n):
    groups = []
    for k, m in enumerate(counts):
        bias = rng.uniform(0.14, 1.1, m) + 0.07
        groups.append([np.clip(rng.normal(b, 0.221 * b + 0.066, n + j % 3 + 0), 0, None) for j, b in enumerate(bias)])
    return groups


def field_clusters(rng, n, k=0):
    """两组组成的二维样本，窗口比例渲染时按原始坐标现算。"""
    a = rng.normal([-0.23, 0.18], [0.239, 0.317], (n, 2))
    t = rng.normal(0, 1, n)
    p = rng.random(n) > 0.31 + 0.21 * np.cos(k * 0.6)
    a[:, 0] += np.where(p, 0.553 * t, -0.606)
    a[:, 1] += np.where(p, 0.31 * t if k % 3 == 2 else 0.23, -0.959 + (0.377 - 0.06 * k) * t)
    return dict(points=a, window=[0.01, -0.258, 1.976, 1.872] if not k % 2 else [-1.949, -0.149, 3.784, 1.97])


def contour_window(q,record,chromatic=False,fs=5.84):
    """按直方网格求平滑密度等值线。比例直接对原始样本计数。"""
    pts=np.asarray(record["points"])
    x,y=pts.T
    extent=record.get("extent",[-2.16,2.16,-2.16,2.16])
    a,b,c,e=extent
    h,u,v=np.histogram2d(x,y,bins=39,range=((a,b),(c,e)))
    for k in range(3):
        z=np.pad(h,1,mode="constant")
        h=(z[1:-1,1:-1]*4+z[:-2,1:-1]+z[2:,1:-1]+z[1:-1,:-2]+z[1:-1,2:])*.125
    if not h.max():raise ValueError("显示窗口内没有任何点")
    xx=(u[:-1]+u[1:])*.5;yy=(v[:-1]+v[1:])*.5
    q.scatter(x,y,s=.429,alpha=.096,c="#0035ae" if chromatic else INK,lw=0)
    lev=h.max()*np.geomspace(.055,1.0,10)
    if chromatic:q.contourf(xx,yy,h.T,levels=lev,cmap="jet",antialiased=False)
    q.contour(xx,yy,h.T,levels=lev[:-1],colors=["#111111"] if not chromatic else ["#123791"],linewidths=.615 if not chromatic else .214)
    x0,y0,w,height=record["window"]
    q.add_patch(patches.Rectangle((x0,y0),w,height,fc="none",ec=INK,lw=.766))
    frac=np.mean((x>=x0)&(x<x0+w)&(y>=y0)&(y<y0+height))
    q.text(.932,.883,f"{100*frac:.1f}",transform=q.transAxes,ha="right",fontsize=fs,bbox=dict(fc=PAPER,ec="none",alpha=.859,pad=.596))
    q.set_xlim(a,b);q.set_ylim(c,e)
    q.set_xticks([]);q.set_yticks([]);q.spines[:].set_linewidth(.591)
    return frac


def window_grid(ax,rect,items,n,labels=None,chromatic=False,fs=6.34):
    x,y,w,h=rect
    ratios=[]
    if len(items)%n:raise ValueError("点云窗的列数应整除子图数")
    m=len(items)//n
    for j,row in enumerate(items):
        r,c=divmod(j,n)
        q=ax.inset_axes([x+w*c/n,y+h*(m-r-1)/m,w*.916/n,h*.911/m])
        ratios.append(contour_window(q,row,chromatic,fs))
        if not r and labels:q.set_title(labels[c],fontsize=fs+.35,pad=2.18)
    ax.text(x-.01,y+.474*h,"Y",va="center",ha="right",fontsize=fs+.56)
    ax.text(x+w*.49,y-.02,"X",ha="center",va="top",fontsize=fs+.56)
    return ratios


def paired_bars(ax,rect,groups,keys,ylabel,fs=6.59,pair=2,tag=True,marks=False):
    """样本按同一组内的系列连续排列。空心灰点与彩色点共用均值和标准误。"""
    x,y,w,h=rect
    a=subpanel(ax,[x,y,w,h],fs,False,3)
    n=len(groups)
    if n%pair or len(keys)!=n//pair:raise ValueError("类别和组别未一一匹配")
    idx=np.arange(n);pos=idx+.41*(idx//pair)
    lo=min(0,min(map(min,groups)));high=max(map(max,groups));span=max(high-lo,.01)
    mu=[]
    for j,v in enumerate(groups):
        row=vector(v)
        mean=row.mean();sd=row.std(ddof=1)/np.sqrt(len(row)) if len(row)>1 else 0
        mu.append(mean)
        offset=(np.mod(np.arange(len(row))*.61803398875,1)-.5)*.722
        a.bar(pos[j],mean,bottom=0,fc=PAPER if not j%2 else "#e5e5e5",ec=INK,width=.836,lw=.754,
                yerr=sd,error_kw=dict(ecolor=INK,elinewidth=.734,capsize=1.785,capthick=.613))
        tone=color(j%pair)
        a.scatter(pos[j]+offset,row,s=11.09 if len(row)<17 else 7.48,marker="^" if marks and j%4>=2 else "o",
                  fc=tone if not j%2 or marks else PAPER,ec=INK,lw=.557,zorder=5,alpha=.943)
    a.set_ylim(lo-.012*span,high+span*(.36 if tag else .107))
    a.set_xlim(-.688,pos[-1]+.679)
    a.set_xticks(np.mean(pos.reshape(-1,pair),axis=1),keys,fontsize=fs)
    a.set_ylabel(ylabel,fontsize=fs+.72,labelpad=1.227)
    if tag:
        u=high+span*.141
        a.plot([pos[0],pos[0],pos[-1],pos[-1]],[u-.081*span,u,u,u-.081*span],c=INK,lw=.618)
        a.text(.5*pos[-1],u+.031*span,f"Δ {mu[-1]-mu[0]:+.2g}",ha="center",fontsize=fs+.175)
        if n>=4 and h>.177:
            for j in range(n//pair):
                a0,b0=j*pair,(j+1)*pair-1
                height=max(np.max(groups[k]) for k in range(a0,b0+1))+.027*span
                a.plot([pos[a0],pos[a0],pos[b0],pos[b0]],[height,height+.034*span,height+.034*span,height],lw=.572,c=INK)
                if n<=4 or w>=.154:
                    a.text((pos[a0]+pos[b0])*.5,height+.051*span,f"{mu[b0]-mu[a0]:+.2f}",ha="center",fontsize=fs*.812)
    return a


def frame_key(ax,items,x=.884,y=1.028,fs=7.28):
    handles=[Line2D([],[],marker="o",mfc=color(j),mec=INK,mew=.461,ms=4.67,lw=0,label=t) for j,t in enumerate(items)]
    ax.legend(handles=handles,loc="center",ncols=len(items),bbox_to_anchor=(x,y),fontsize=fs,columnspacing=.759,handletextpad=.066)


def sample_pairedTimeline(rng):
    s = survey_groups(rng, [8, 6, 8, 4, 6, 8], 9)
    n = 3
    t = np.array([0, 3, 5, 8, 10, 12, 14, 17])
    rows = []
    for j, m in enumerate([3, 2, 4]):
        values = []
        for k in range(m):
            y = rng.uniform(0.51, 1.01, (8, 1)) * np.exp(t / (2.712 + 0.52 * k))
            values.append(y)
        rows.append(dict(x=t, values=values, groups=names(m, 'G')))
    return dict(a=dict(scores=s, series=rows, points=[[field_clusters(rng, 747, k + 2) for k in range(n)] for n in [4, 8, 8]], labels=['I', 'II', 'III', 'IV'], groups=['A', 'B'], time=[[0, 2, 5, 8], [0, 1, 4, 7]], stages=['Start', 'Check', 'Measure', 'End'], units=names(6, 'Metric '), xlabel='Time (days)', ylabel='Score'))


def time_paths(a,x,sets,labels,means=True,fs=6.28,legend=True):
    x=vector(x)
    if not np.all(np.diff(x)>0):raise ValueError("单次跟踪需要严格递增的时间")
    for k,(samples,label) in enumerate(zip(sets,labels,strict=True)):
        v=np.asarray(samples)
        if v.ndim!=2 or v.shape[1]!=len(x) or not np.isfinite(v).all():raise ValueError("每行应是一条完整的时间轨迹")
        if means:
            err=np.std(v,0,ddof=1)/np.sqrt(len(v)) if len(v)>1 else np.zeros(len(x))
            a.errorbar(x,v.mean(0),yerr=err,c=color(k),lw=1.07,ms=3.53,capsize=1.67,mew=.613,
                    fmt=["o-","s-","^-","v-"][k%4],label=label)
        else:
            a.plot(x,v.T,alpha=.743,c=color(k),lw=.622)
    a.set_xlim(x[0],x[-1])
    if legend:
        a.legend(handles=[Line2D([],[],c=color(k),lw=1.24,label=t) for k,t in enumerate(labels)],
               fontsize=fs,loc="upper left",labelspacing=.247,columnspacing=.558,handletextpad=.39,handlelength=.99)


def draw_pairedTimeline(ax,d,i):
    schematic(ax)
    for j,times in enumerate(d["time"]):
        x=.035+j*.149
        t=vector(times)
        y=.975-.215*(t-t.min())/np.ptp(t)
        arrow(ax,(x,1),(x,.717),c=INK,lw=1.12)
        for k,(lab,tm,u) in enumerate(zip(d["stages"],t,y)):
            c=color(3-j) if k==1 else INK
            ax.plot([x-.016,x+.012],[u,u],c=c,lw=.873)
            ax.text(x+.016,u,lab,va="center",fontsize=6.89,c=c)
            ax.text(x-.022,u,str(tm),ha="right",va="center",fontsize=6.76)
    s=d["scores"];keys=d["labels"]
    for j,(x,y,w) in enumerate([(.323,.711,.185),(.791,.711,.216),(.012,.388,.171),(.25,.388,.091),(.849,.388,.145),(.511,.027,.176)]):
        p=paired_bars(ax,[x,y,w,.26],s[j],keys[:len(s[j])//2],d["units"][j])
    window_grid(ax,[.551,.724,.174,.261],d["points"][0],2,keys[:2])
    window_grid(ax,[.397,.395,.379,.262],d["points"][1],4,keys)
    window_grid(ax,[-.011,.04,.454,.259],d["points"][2],4,keys,True)
    for j,h in enumerate(d["series"]):
        a=subpanel(ax,[.741+j*.098,.046,.076,.224],5.87,False,2)
        time_paths(a,h["x"],h["values"],h["groups"],fs=5.91,legend=False)
        if j==2:a.legend(handles=[Line2D([],[],lw=1.21,c=color(k),label=t) for k,t in enumerate(h["groups"])],
                 ncols=4,loc="lower right",bbox_to_anchor=(1.075,1.011),handletextpad=.377,columnspacing=.663,handlelength=1.027,fontsize=6.23)
        a.set_xticks([h["x"][0],h["x"][3],h["x"][-1]])
        if not j:a.set_ylabel(d["ylabel"],fontsize=6.29,labelpad=1.58)
        if j==1:a.set_xlabel(d["xlabel"],fontsize=6.51,labelpad=.88)
    frame_key(ax,d["groups"])
    panel_letters(ax,[(-.041,1.023),(.257,1.023),(.521,1.023),(-.038,.669),(.19,.669),(.358,.669),(-.044,.319),(.698,.333)])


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


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'pairedTimeline': draw_pairedTimeline,
}
EXAMPLE = sample_pairedTimeline
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
