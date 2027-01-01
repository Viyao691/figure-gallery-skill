"""N374 · 个体轨迹与阶梯生存曲线
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s43587-026-01238-4/figures/8

python N374.py --data data.json --out figures --format svg pdf png
python N374.py --write-example copy.json
直接运行优先读取同目录 data.json。用 _style 改画布和主面板，固定颜色可在绘图函数中修改。
用 --panel a 单独导出一级面板。另核对整页共享图例、标注与跨面板连线。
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
ID = 'N374'
SEED = 374
PALETTE = ['#d10051', '#848484', '#488fe7', '#f17e18']
SIZE = (10.22, 11.69)
PANELS = [
    ('a', 'trajectorySteps', (0.069, 0.06, 0.902, 0.889)),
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


def normalise(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


# 面板的相对位置和基础版式可在 JSON 中修改。局部间距、字距和固定色在对应绘图函数里。
_ORIGINAL_SIZE, _ORIGINAL_PANELS = SIZE, list(PANELS)
_ORIGINAL_STYLE, _ORIGINAL_PALETTE = dict(STYLE), list(PALETTE)

def _before_panel(fig):
    return tuple(map(len,(fig.axes,fig.texts,fig.legends,fig.artists,fig.patches,fig.lines,fig.images)))

def _panel_groups(fig):
    return (fig.axes,fig.texts,fig.legends,fig.artists,fig.patches,fig.lines,fig.images)

def _tag_panel(fig,start,key):
    """SVG 中保留图号及面板组名，包含该面板派生的子图和手写标注。"""
    def tag(obj,part):
        obj._gallery_key=key
        obj.set_gid(ID+'-'+key+'-'+part)
        for idx,child in enumerate(getattr(obj,'child_axes',[])):
            tag(child,part+'-detail'+str(idx+1))
    for kind,n,group in zip(('axis','label','key','element','patch','line','image'),start,_panel_groups(fig)):
        for j,obj in enumerate(group[n:]):tag(obj,kind+str(j+1))

def _letter(index,x,y,top_down=False):
    _,_,(x0,y0,_,h0)=_ORIGINAL_PANELS[index]
    _,_,(x1,y1,_,h1)=PANELS[index]
    return x+(x1-x0), y+(-1 if top_down else 1)*((y1+h1)-(y0+h0))

def _isolate(fig,key,demo):
    """收起其余面板。共享图例、跨面板引线与跨图注释请回看整页。"""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.transforms import Bbox
    from matplotlib.axes import Axes
    keep=[]
    for group in _panel_groups(fig):
        for obj in group:
            if getattr(obj,'_gallery_key',None)==key:
                if obj.get_visible():keep.append(obj)
            else:obj.set_visible(False)
    canvas=FigureCanvasAgg(fig)
    canvas.draw()
    renderer=canvas.get_renderer()
    boxes=[]
    for obj in keep:
        bounds=obj.get_tightbbox(renderer)
        if bounds is not None and np.isfinite(bounds.extents).all() and (bounds.width>0 or bounds.height>0):
            boxes.append(bounds.transformed(fig.dpi_scale_trans.inverted()))
    if not boxes:raise ValueError('面板没有可见元素 '+key)
    box=Bbox.union(boxes)
    if max(box.width,box.height)>48:raise ValueError('面板有远离画布的对象，请检查外置标签')
    crop=Bbox.from_extents(box.x0-.055,box.y0-(.179 if demo else .066),box.x1+.055,box.y1+.071)
    if demo:
        fig.text(box.x1/SIZE[0],(crop.y0+.022)/SIZE[1],ID+"   /   DEMO DATA",ha="right",va="bottom",
                 fontsize=6,color="#596b77")
    return crop


def configure(spec):
    """版式参数只在本次程序内生效。面板坐标用左下为原点的相对值。"""
    global SIZE, PALETTE, PANELS
    SIZE, PALETTE, PANELS = _ORIGINAL_SIZE, list(_ORIGINAL_PALETTE), list(_ORIGINAL_PANELS)
    STYLE.update(_ORIGINAL_STYLE)
    cfg = spec.get("_style", {})
    if not isinstance(cfg,dict):raise ValueError("_style 必须是对象")
    forbidden = set(cfg) - {"canvas_in", "panels", "palette", "font_family", "axis_pt"}
    if forbidden:
        raise ValueError("未知版式字段 " + ", ".join(sorted(forbidden)))
    def numbers(v, n):
        return (isinstance(v, (list, tuple)) and len(v) == n
                and all(type(x) in (int, float) and np.isfinite(x) for x in v))
    if "canvas_in" in cfg:
        x = cfg["canvas_in"]
        if not numbers(x, 2) or min(x) < 1 or max(x) > 32:
            raise ValueError("canvas_in 应给出 1 至 32 英寸的宽和高")
        SIZE = tuple(x)
    if "palette" in cfg:
        cols = cfg["palette"]
        if not isinstance(cols, list) or len(cols) < len(PALETTE) or not all(colors.is_color_like(c) for c in cols):
            raise ValueError("palette 需提供不短于原色板的有效颜色列表")
        PALETTE = list(cols)
    if "font_family" in cfg:
        family = cfg["font_family"]
        if not isinstance(family, list) or not family or not all(isinstance(v,str) and v.strip() for v in family):
            raise ValueError("font_family 请给字体名列表")
        STYLE["font.family"] = family
    if "axis_pt" in cfg:
        v = cfg["axis_pt"]
        if type(v) not in (float, int) or not 0 < v <= 8:
            raise ValueError("axis_pt 超过范围")
        STYLE["axes.linewidth"] = v
    positions = cfg.get("panels", {})
    if not isinstance(positions, dict) or set(positions) - {p[0] for p in PANELS}:
        raise ValueError("panels 面板键与当前图不符")
    for key, box in positions.items():
        if (not numbers(box, 4) or min(box[:2]) < 0 or min(box[2:]) <= 0
                or box[0]+box[2] > 1.00001 or box[1]+box[3] > 1.00001):
            raise ValueError(key + " 应为画布内的 [左, 下, 宽, 高]")
    PANELS = [(k, t, tuple(positions.get(k, box))) for k, t, box in PANELS]
    if type(spec.get("_demo")) is not bool:
        raise ValueError("保留布尔型 _demo。仅在全部换为自己的数据后才设为 false")
    if not spec["_demo"] and spec.get("_case"):
        raise ValueError("练习输入不能作为正式数据，请完整换数并移除 _case")
    if spec.get("_figure", ID) != ID:
        raise ValueError("输入与图号不符")
    missing = [k for k, _, _ in PANELS if not isinstance(spec.get(k), dict)]
    if missing:
        raise ValueError("缺少面板或其格式有误 " + ", ".join(missing))
    json.dumps(spec, default=normalise, allow_nan=False)


def editable_example():
    d = make_example()
    return {"_figure":ID, "_style":{"canvas_in":list(SIZE), "panels":{k:list(b) for k,t,b in PANELS},
                                  "palette":list(PALETTE), "font_family":STYLE["font.family"],
                                  "axis_pt":STYLE["axes.linewidth"]}, **d}


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    choice = p.add_mutually_exclusive_group()
    choice.add_argument("--write-example", type=Path, help="导出完整示例及可编辑参数，保留已有文件")
    choice.add_argument("--data", type=Path, help="改图用 JSON，素材相对该文件定位")
    p.add_argument("--out", type=Path, default=Path("figures"))
    p.add_argument("--format", choices=("svg","pdf","png"), nargs="+", default=["svg","pdf","png"])
    p.add_argument("--dpi", type=int, default=300)
    p.add_argument("--panel", help="单独输出一级面板，隐藏其余面板，检查共享图例")
    args = p.parse_args()
    if args.write_example:
        with args.write_example.open("x", encoding="utf-8") as f:
            json.dump(editable_example(), f, default=normalise, ensure_ascii=False, indent=2, allow_nan=False)
        return
    if not 48 <= args.dpi <= 1200:
        p.error("dpi 应在 48 至 1200 之间")
    data = args.data
    if not data:
        default = Path(__file__).resolve().with_name("data.json")
        data = default if default.is_file() else None
    spec = json.loads(data.read_text("utf-8-sig")) if data else editable_example()
    root = data.parent if data else Path(".")
    configure(spec)
    suffix = "_trial" if spec.get("_case") else "_demo" if spec["_demo"] else ""
    stem = ID + suffix
    crop = None
    if args.panel:
        rect = next((rect for k, t, rect in PANELS if k == args.panel), None)
        if rect is None:
            p.error("可选面板 " + ", ".join(k for k,t,r in PANELS))
        stem += "_panel_" + args.panel
    args.out.mkdir(parents=True,exist_ok=True)
    with rc_context({**STYLE, "svg.hashsalt":ID}):
        fig = render(spec,root)
        if args.panel:
            crop = _isolate(fig, args.panel, spec["_demo"])
        for ext in args.format:
            dest = args.out/(stem+"."+ext)
            meta = {"Creator":None, "Date":None} if ext=="svg" else (
                {"Creator":None, "Producer":None, "CreationDate":None} if ext=="pdf" else {"Software":None})
            fig.savefig(dest,dpi=args.dpi,bbox_inches=crop,metadata=meta)
            print(dest)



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


def sample_trajectorySteps(rng):
    sets = []
    x = np.arange(1, 26, 2)
    for j in range(5):
        curves = []
        for k in range(4 if j != 4 else 3):
            n = 4
            rate = rng.uniform(0.84, 1.19, (n, 1)) * (j + 1) * 0.344
            y = rate * ((x + 1) / (2.0 + k * 0.44)) ** 2.16 + rng.uniform(0, 8, (n, len(x)))
            t = rng.integers(9 + k * 2, 26 + k * 2, n)
            curves.append(dict(values=y, event=t <= x[-1], time=t.clip(max=x[-1])))
        sets.append(curves)
    return dict(a=dict(curves=sets, x=x, labels=['A', 'B', 'C', 'D'], metrics=names(16, 'M'), scores=survey_groups(rng, [2] * 12, 16), records=[field_clusters(rng, 495, j + 2) for j in range(18)], pair=['A', 'B'], xlabel='Time (days)', ylabel='Score'))


def path_step_pair(ax,rect,series,d,draw_average=False):
    x,y,w,h=rect
    q=subpanel(ax,[x,y,w*.425,h],6.36,False,3)
    a=subpanel(ax,[x+w*.619,y,w*.382,h],6.37,False,3)
    keys=d["labels"][:len(series)]
    time_paths(q,d["x"],[v["values"] for v in series],keys,draw_average,5.84,True)
    for j,row in enumerate(series):time_steps(a,row["time"],row["event"],color(j),keys[j],d["x"][-1],6.42)
    a.set_xlabel(d["xlabel"],fontsize=6.6,labelpad=1.17)
    a.set_ylabel("Active (%)",fontsize=6.67,labelpad=.729)
    q.set_xlabel(d["xlabel"],fontsize=6.6,labelpad=1.17);q.set_ylabel(d["ylabel"],fontsize=6.81,labelpad=1.02)


def draw_trajectorySteps(ax,d,i):
    schematic(ax)
    def mini(x,y,w,h,index,count=1):
        window_grid(ax,[x,y,w*.398,h],d["records"][index*2:index*2+2],1,fs=5.48)
        for j in range(count):
            paired_bars(ax,[x+w*(.568+.351*j),y,.085/count,h*.905],d["scores"][index+j],
                   ["I"],d["metrics"][index+j],5.67)
    path_step_pair(ax,[.001,.866,.437,.134],d["curves"][0],d)
    path_step_pair(ax,[.546,.866,.455,.134],d["curves"][1],d)
    mini(.014,.657,.163,.14,0)
    p=subpanel(ax,[.294,.657,.158,.137],6.51,False,3)
    time_paths(p,d["x"],[h["values"] for h in d["curves"][2]],d["labels"],True,5.81,False)
    p.set_xlabel(d["xlabel"],fontsize=6.58,labelpad=1.87)
    p.set_ylabel("Mean ± SE",fontsize=6.47,labelpad=1.87)
    path_step_pair(ax,[.531,.657,.471,.137],d["curves"][2],d)
    for j,pos in enumerate([.009,.258,.537,.804]):mini(pos,.447,.181,.135,j+1)
    path_step_pair(ax,[.006,.245,.303,.137],d["curves"][3],d)
    path_step_pair(ax,[.396,.245,.309,.137],d["curves"][4],d)
    for j in range(3):
        paired_bars(ax,[.778+j*.087,.243,.061,.143],d["scores"][5+j],[d["metrics"][5+j]],"",5.87)
    for j,pos in enumerate([.012,.274,.529,.785]):
        k=5+j
        window_grid(ax,[pos,.032,.084,.148],d["records"][k*2:k*2+2],1,fs=5.69)
        paired_bars(ax,[pos+.138,.032,.068,.141],d["scores"][8+j],["I"],d["metrics"][8+j],5.77)
    frame_key(ax,d["pair"],.895,1.037)
    panel_letters(ax,[(-.05,1.031),(.477,1.031),(-.049,.819),(.232,.819),(-.052,.608),(.474,.608),(-.056,.411),
                     (.348,.411),(.739,.419),(-.052,.2),(.715,.2)])


def time_steps(ax,times,observed,tone,name=None,stop=None,fs=6.53):
    """按事件时刻聚合阶梯。在同一时刻，先按全部风险集计算事件，再移出删失。"""
    t=vector(times);d=np.asarray(observed)
    if len(t)!=len(d) or min(t)<0 or not np.isin(d,[False,True]).all():raise ValueError("时间和事件标记应等长，时间不能为负")
    start=[0];v=[1.];at=[];h=[]
    for point in np.unique(t):
        risk=(t>=point).sum();events=int(np.sum(d[t==point]))
        if events:
            start.append(point);v.append(v[-1]*(1-events/risk))
        if (t==point).sum()>events:at.append(point);h.append(v[-1])
    start.append(max(t));v.append(v[-1])
    ax.step(start,v,where="post",lw=.979,c=tone,label=name)
    ax.plot(at,h,ls="none",marker="|",c=tone,ms=4.67,mew=.741)
    ax.set_xlim(0,(stop or max(t))*1.023)
    ax.set_ylim(-.027,1.064);ax.set_yticks([0,.5,1],["0","50","100"],fontsize=fs)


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
            start=_before_panel(fig)
            d=page_data(spec,i,root)
            ax=fig.add_axes(rect,projection=DESIGN.get("proj",{}).get(kind))
            page_paint(ax,d,i)
            if MARKS[i]:
                x,y,*label=MARKS[i]
                x,y=_letter(i,x,y)
                default=label[0] if label else key.upper() if ID.startswith("S") else key
                fig.text(x,y,d.get("panel_label",default),fontsize=d.get("letter_size",DESIGN.get('letter',10)),
                         va="top",weight="bold",color=DESIGN.get('letter_color',INK))
            _tag_panel(fig,start,key)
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
    'trajectorySteps': draw_trajectorySteps,
}
EXAMPLE = sample_trajectorySteps
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
