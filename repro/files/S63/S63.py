"""S63 · 隐状态推断的行为与模型验证
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC7618349/figure/F1/

python S63.py --data data.json --out figures --format svg pdf png
python S63.py --write-example copy.json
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
ID = 'S63'
SEED = 1063
PALETTE = ['#60a3ad', '#d79da9', '#858585', '#242424']
SIZE = (9.86, 7.32)
PANELS = [
    ('a', 'choiceFlow', (0.024, 0.671, 0.272, 0.26)),
    ('b', 'lagWeights', (0.385, 0.728, 0.142, 0.192)),
    ('c', 'switchRate', (0.609, 0.728, 0.13, 0.192)),
    ('d', 'trialSummary', (0.808, 0.718, 0.17, 0.2)),
    ('e', 'decisionStates', (0.039, 0.073, 0.201, 0.537)),
    ('f', 'rewardTrace', (0.328, 0.398, 0.628, 0.192)),
    ('g', 'scorePair', (0.331, 0.088, 0.093, 0.174)),
    ('h', 'choiceGrid', (0.452, 0.073, 0.193, 0.229)),
    ('i', 'scorePair', (0.708, 0.088, 0.091, 0.171)),
    ('j', 'scorePair', (0.886, 0.088, 0.088, 0.171)),
]
MARKS = [[0.012, 0.984], [0.316, 0.984], [0.542, 0.984], [0.762, 0.984], [0.012, 0.637], [0.267, 0.637], [0.27, 0.334], [0.447, 0.334], [], [0.832, 0.334, 'I']]
DESIGN = {'font': 8.6, 'letter': 14}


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



def sample_rewardSchedule(rng):
    blocks = [28, 25, 37, 16, 40, 21, 43, 23, 43, 24]
    regime = np.arange(len(blocks)) % 2
    target = np.repeat(regime, blocks)
    n = len(target)
    truth = np.where(target, 0.04, 0.97)
    traces = []
    for rate in (0.57, 0.36, 0.23):
        p = 0.5
        out = []
        for a in truth:
            p = np.clip((1 - rate) * p + rate * a + rng.normal(0, 0.109), 0.024, 0.991)
            out.append(p)
        traces.append(out)
    chosen = (rng.random(n) < traces[1]).astype(int)
    wins = rng.random(n) < np.where(chosen == 1, truth, 1 - truth)
    offsets = np.arange(-7, 8)
    aligned = []
    for t in np.cumsum(blocks)[:-1]:
        aligned.append(np.where(offsets < 0, chosen[t + offsets] == 1 - target[t - 1], chosen[t + offsets] == 1 - target[t]))
    count = 14
    keys = ['Q', 'SI']

    def match(a, b, sd, ylabel):
        x = rng.normal(a, sd, count)
        return dict(values=[x, (x - a) * 0.64 + rng.normal(b, sd * 0.69, count)], keys=keys, ylabel=ylabel)
    return dict(a=dict(stages=['Available', 'Observe', 'Act', 'Choose'], options=['high', 'low'], weights=[[0.7, 0.3], [0.1, 0.9]], limits=[min(blocks), max(blocks)]), b=dict(lags=[-5, -4, -3, -2, -1], lines=[{'label': label, 'coef': np.array(series) + rng.normal(0, 0.022, 5)} for label, series in zip(['Reward', 'Choice', 'Miss'], [[0.06, 0.12, 0.22, 0.65, 1.11], [0.01, 0.03, 0.079, 0.25, 0.668], [0, -0.03, -0.09, -0.16, -0.145]])]), c=dict(time=offsets, aligned=np.array(aligned, dtype=int), xlabel='Trials from switch'), d=dict(samples=[rng.normal(0.87, 0.04, count), rng.normal(3.51, 0.48, count)], labels=['Pre-switch rate', 'Delay']), e=dict(titles=['Value based', 'State inference'], keys=keys, leaves=['R', 'L']), f=dict(probability=traces, expected=truth, actions=chosen, good=wins, periods=blocks, unit='Trial'), g=match(39, 2.1, 13, 'Δ loss'), h=dict(keys=keys + ['Agent'], lags=[-1, -2, -3], probabilities=rng.uniform(0, 1, (3, 3))), i=match(0.11, 0.03, 0.046, 'Diff. by agent'), j=match(0.78, 0.811, 0.041, 'Consistent choice'))


def draw_choiceFlow(ax,d,i):
    schematic(ax)
    for j,(x,title) in enumerate(zip([.075,.27,.46,.661],d['stages'])):
        ax.text(x,.918,title,ha="center",va="top",fontsize=7.41)
        if j<3:arrow(ax,(x+.057,.592),(x+.161,.592))
        y=.592
        for z in ([y] if j<3 else [.726,.449]):
            ax.plot([x-.06,x+.06],[z,z],c=INK,lw=1.92)
            for dx in [-.044,0,.044]:
                ax.scatter(x+dx,z-.037,marker="s",s=6.7,facecolors=("#e4b312" if j==0 and dx==0 else PAPER),ec=INK,lw=.6)
            ax.plot([x,x],[z-.12,z-.061],c=INK,lw=1.22)
        if j==3:
            for k,z in enumerate([.726,.449]):
                ax.text(x,z+.055,d['options'][k],ha="center",fontsize=6.95)
                for p,a in enumerate(d["weights"][k]):
                    yy=z+.04-p*.099
                    arrow(ax,(x+.06,z),(x+.211,yy),lw=.62)
                    ax.text(x+.154,yy+.018,f"{a:g}",ha="center",fontsize=6.7)
                    ax.plot(x+.247,yy,"D" if not p else "x",color=color(p),ms=3.89)
    ax.plot([.966,.966,.074],[.638,.094,.094],color=INK,lw=.957)
    arrow(ax,(.074,.094),(.074,.446))
    ax.text(.515,.012,"Repeat for %d–%d steps"%tuple(d["limits"]),ha="center",fontsize=7.16,style="italic")


def draw_lagWeights(ax,d,i):
    for j,item in enumerate(d["lines"]):
        x,y=paired(dict(x=d['lags'],y=item["coef"]))
        ax.plot(x,y,color=[INK,"#828282",INK][j],lw=1.44 if j<2 else .82,ls="--" if j==2 else "-",marker=".",ms=2.53,label=item["label"])
    ax.set_xticks(x)
    ax.axhline(0,lw=.63,c=INK)
    ax.set_ylim(top=max(.2,ax.get_ylim()[1]*1.34))
    ax.legend(loc="upper left",fontsize=7.23,handlelength=1.25,labelspacing=.08,handletextpad=.3,borderaxespad=.08)
    axis_names(ax,dict(xlabel="Lag",ylabel="β coefficients"),8.98)


def draw_switchRate(ax,d,i):
    x=vector(d['time']);a=np.asarray(d["aligned"],float)
    if a.ndim!=2 or a.shape[1]!=len(x) or not np.isin(a,[0,1]).all():raise ValueError("每行填写一个窗口的 0 和 1")
    m=a.mean(axis=0)
    u=a.std(axis=0)/len(a)**.5
    ax.axvspan(x[0],-.5,color="#ededed");ax.axvline(-.5,c=INK,ls="--",lw=1.15)
    ax.fill_between(x,m-u,m+u,color="#cdcdcd");ax.plot(x,m,c=INK,lw=.945)
    ax.set(xlim=[min(x),max(x)],ylim=[-.027,1.05])
    axis_names(ax,dict(xlabel=d['xlabel'],ylabel="P correct"),8.61)


def draw_trialSummary(ax,d,i):
    schematic(ax)
    for j,arr in enumerate(d["samples"]):
        a=subpanel(ax,[.043+j*.66,0,.254,1],7.51,ticks=4)
        y=vector(arr)
        a.bar(0,y.mean(),color="#979797",width=.84,yerr=y.std()/len(y)**.5,capsize=4)
        a.scatter(.49*((np.arange(len(y))*.618)%1-.5),y,c=INK,s=5,alpha=.53,zorder=4,lw=0)
        a.set(xticks=[],xlim=[-.6,.6],ylim=(max(0,min(y)-np.ptp(y)*2.5),max(y)*1.089))
        a.set_ylabel(d["labels"][j],fontsize=8.13,labelpad=2)


def draw_decisionStates(ax,d,i):
    schematic(ax)
    for j,y in enumerate([.736,.26]):
        tone=color(j)
        ax.add_patch(patches.Rectangle((.137,y-.216),.09,.423,fc=tone))
        ax.text(.054,y,d["titles"][j]+" ("+d["keys"][j]+")",ha="center",va="center",rotation=90,fontsize=8.38)
        centers=[(y,tone)] if not j else [(y+.106,tone),(y-.105,color(2))]
        for pos,c in centers:
            ax.scatter(.494,pos,s=737,fc=c,ec="none",zorder=3)
            for k,m in enumerate(d["leaves"]):
                z=pos+.047-k*.088
                arrow(ax,(.611,pos),(.774,z),c,1.06,-.14+k*.28)
                ax.text(.809,z,("Value " if j==0 else "")+m,fontsize=8.36,color=c if j else INK,va="center")
        if j:
            arrow(ax,(.395,y+.074),(.393,y-.068),color(1),.87,.37)
            arrow(ax,(.59,y-.071),(.588,y+.071),color(2),.87,.37)
            ax.text(.49,y,"P(s|o)",ha="center",fontsize=7.81,va="center")


def draw_rewardTrace(ax,d,i):
    y=vector(d["expected"]);x=np.arange(len(y));truth=vector(d["actions"]);good=vector(d["good"])
    cuts=np.r_[0,np.cumsum(d["periods"])]
    if cuts[-1]!=len(y) or len(truth)!=len(y) or len(good)!=len(y):raise ValueError("分段长度、动作及结果需对齐")
    for k in range(0,len(cuts)-1,2):ax.axvspan(cuts[k],cuts[k+1],fc="#dddddd")
    for k in (0,1):
        ix=truth==k
        ax.scatter(x[ix],np.where(good[ix],.019,-.034)+(-.128 if not k else 1.153),c=np.where(good[ix],color(0),color(1)),s=4.17,lw=0)
    ax.step(x,y,where="post",c=INK,lw=.784)
    for j,a in enumerate(d['probability']):ax.plot(x,vector(a),color=color(j),lw=1.24,alpha=1.0 if j!=2 else .24)
    ax.set(xlim=(0,len(y)),ylim=(-.227,1.296),yticks=[0,.5,1])
    axis_names(ax,dict(xlabel=d["unit"],ylabel="P right choice"),9.28)


def draw_scorePair(ax,d,i):
    a=np.asarray(d["values"],float)
    ax.bar(np.arange(len(a)),a.mean(axis=1),color=PALETTE[:len(a)],width=.794)
    ax.plot(np.arange(len(a)),a,lw=.74,c=INK,alpha=.47,marker="o",ms=2.47,mew=0)
    low,high=ax.get_ylim()
    if min(a.ravel())>.4:ax.set_ylim(bottom=min(a.ravel())-.17)
    ax.plot([0,0,1,1],[1.02,1.069,1.069,1.02],color=INK,transform=ax.get_xaxis_transform(),lw=.84,clip_on=False)
    ax.text(.5,1.087,"Δ %.2g"%(a[-1]-a[0]).mean(),ha="center",transform=ax.transAxes,fontsize=7.31)
    ax.set_xticks(range(len(a)),d["keys"]);axis_names(ax,dict(ylabel=d["ylabel"]),8.91)


def draw_choiceGrid(ax,d,i):
    schematic(ax)
    ax.text(.122,.862,"P switch",fontsize=7.83,ha="center")
    ax.text(.145,.366,"Past trial",fontsize=8,rotation=90,ha="center",va="center")
    for k,(x,label) in enumerate(zip([.356,.58,.847],d['keys'])):
        ax.scatter(x,.863,c=color(k),s=165,lw=0)
        ax.text(x,.013,label,ha="center",fontsize=8.27)
        for v,(n,p) in enumerate(zip(d["lags"],d["probabilities"][k])):
            y=.645-.197*v
            ax.scatter(x,y,s=146,fc=blend(color(k),PAPER,.33+.62*(1-p)),lw=0)
            ax.text(x,y,str(n),ha="center",va="center",fontsize=7.19,weight="bold")
        arrow(ax,(x,.707),(x,.796),color(k))
    ax.plot([.366,.366,.85,.85],[.953,.989,.989,.953],color=INK,lw=.82)
    ax.text(.598,1.015,"Δ ?",ha="center",fontsize=8.47)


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


def paired(s):
    x=vector(s['x'],'横坐标')
    y=vector(s['y'],'纵坐标')
    if len(x)!=len(y):
        raise ValueError('横坐标和纵坐标长度不同')
    return x,y


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'choiceFlow': draw_choiceFlow,
    'choiceGrid': draw_choiceGrid,
    'decisionStates': draw_decisionStates,
    'lagWeights': draw_lagWeights,
    'rewardTrace': draw_rewardTrace,
    'scorePair': draw_scorePair,
    'switchRate': draw_switchRate,
    'trialSummary': draw_trialSummary,
}
EXAMPLE = sample_rewardSchedule
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
