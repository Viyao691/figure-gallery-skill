"""N73 · 多情景散点与合并样本的主次布局
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-64179-3/figures/4

python N73.py --data data.json --out figures --format svg pdf png
python N73.py --write-example copy.json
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
ID = 'N73'
SEED = 73
PALETTE = ['#28359d', '#5896ce', '#94e5d9', '#dfeb98']
SIZE = (8.2, 8.32)
PANELS = [
    ('a', 'scenarioCloud', (0.079, 0.556, 0.119, 0.351)),
    ('b', 'scenarioCloud', (0.231, 0.556, 0.119, 0.351)),
    ('c', 'scenarioCloud', (0.383, 0.556, 0.119, 0.351)),
    ('d', 'scenarioCloud', (0.079, 0.107, 0.119, 0.351)),
    ('e', 'scenarioCloud', (0.231, 0.107, 0.119, 0.351)),
    ('f', 'scenarioCloud', (0.383, 0.107, 0.119, 0.351)),
    ('g', 'scenarioCloud', (0.551, 0.107, 0.425, 0.8)),
]
MARKS = [[0.041, 0.941, 'A'], [], [], [], [], [], [0.516, 0.941, 'B']]
DESIGN = {'font': 6.4}


def color(i):
    return PALETTE[i % len(PALETTE)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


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



def trial_cloud(rng, i, n):
    """演示多峰点云。每个样本有横、纵坐标和类别，汇总面板使用全部行。"""
    if None is not None:
        x = rng.beta(1.1 + 0.4 * i, 1.8, n)
        y = np.sin(x * np.pi) * 0.37 + 0.25 * x + 0.036 * i + rng.normal(0, 0.067, n)
        group = np.clip(np.floor((y + 0.2) * 3.2), 0, 3).astype(int)
        return (x, y, group)
    p = [(0.08, 0.26, 0.4, 0.26), (0.96, 0.04, 0, 0), (0.92, 0.08, 0, 0), (0.04, 0.08, 0.31, 0.57), (0.19, 0.07, 0.63, 0.11), (0.4, 0.085, 0.48, 0.035)][i]
    group = rng.choice(4, n, p=p)
    x = 2.2 * rng.beta(1.38, 2.13, n)
    y = 2.38 + 0.98 * x + rng.normal(0.64, 0.51, n)
    if i in (1, 2):
        x = 0.62 * rng.beta(0.74, 3.8, n)
        y = rng.normal(5.31, 0.35, n) - 0.67 * x
    if i == 3:
        x = 0.4 * rng.beta(0.85, 3, n)
        y = rng.normal(4.39, 0.41, n)
    if i == 4:
        x += 0.3
        y = 2.19 + 0.8 * x + rng.normal(0.5, 0.32, n)
    if i == 5:
        y = 2 + 0.57 * x + rng.exponential(0.21, n)
    return (x, y, group)


def sample_scenarios(rng):
    labels = ['Random', 'Productivity', 'Prices', 'Similarity', 'Balance', 'Distance']
    xlabel, ylabel = ('Within-group standard deviation', 'Group mean')
    sample = [trial_cloud(rng, i, 815) for i in range(6)]
    allpts = [np.concatenate(v) for v in zip(*sample)]
    limx = tight_limits(allpts[0])
    limy = tight_limits(allpts[1])
    cap = limy[0] + (limy[1] - limy[0]) * 1.34
    doc = {}
    for j, (x, y, z) in enumerate(sample + [allpts]):
        doc[chr(97 + j)] = dict(x=x, y=y, group=z, categories=['0', '1', '2', '3'], xlim=limx, ylim=limy if j == 6 else [limy[0], cap], xlabel=xlabel if j == 6 else '', ylabel=ylabel if j == 3 else '', title=labels[j] if j < 6 else '', key='Count', cut=0.61, aggregate=j == 6)
    doc['g']['pool'] = list('abcdef')
    for key in ('x', 'y', 'group'):
        del doc['g'][key]
    return doc


def draw_scenarioCloud(ax,d,i):
    x,y=paired(d)
    group=np.asarray(d["group"])
    labels=d["categories"]
    if group.shape!=x.shape or not np.isin(group,np.arange(len(labels))).all():
        raise ValueError('每个点必须有一个有效类别')
    pooled=d.get("aggregate")
    ax.spines[:].set_visible(True)
    ax.tick_params(labelsize=6.4,length=1.7,width=.54,pad=1.3)
    for j,label in enumerate(labels):
        use=group==j
        ax.scatter(x[use],y[use],s=6.7 if pooled else 4.8,fc=color(j),lw=0,alpha=.9)
    ax.xaxis.set_major_locator(MaxNLocator(5 if pooled else 3))
    ax.yaxis.set_major_locator(MaxNLocator(5))
    if "cut" in d:ax.axvline(d["cut"],c="#474747",ls=(0,(2,2)),lw=.68)
    if not pooled:
        if i%3:ax.tick_params(labelleft=False)
        if i<3:ax.tick_params(labelbottom=False)
        counts=np.bincount(group.astype(int),minlength=len(labels))
        pie=ax.inset_axes(d.get("inset",[.195,.731,.79,.283]))
        pie.pie(counts,colors=[color(j) for j in range(len(labels))],startangle=90,wedgeprops=dict(ec=PAPER,lw=.47))
        ax.set_title(d["title"],fontsize=7.5,pad=5,weight="bold")
        if d.get("ylabel"):ax.set_ylabel(d["ylabel"],fontsize=9.6,weight="bold",y=1.14)
    else:
        ax.set_xlabel(d.get("xlabel",""),fontsize=9.3,weight="bold",x=-.12,labelpad=5)
        h=[Line2D([],[],lw=0)]+[Line2D([],[],marker="o",ms=5,color=color(j),lw=0) for j in range(len(labels))]
        ax.legend(h,[d["key"]]+labels,loc="lower center",bbox_to_anchor=(-.12,1.06),ncol=len(h),fontsize=8.6,
                  columnspacing=.48,handlelength=.83,handletextpad=.25)
    for key in ('xlim','ylim'):
        if key in d:ax.set(**{key:d[key]})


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
    if sources:=d.get("pool"):
        if any(spec[s]['categories']!=d["categories"] for s in sources):
            raise ValueError("合并面板前，先按同一类别顺序编码")
        for name in ("x","y","group"):
            d[name]=np.concatenate([spec[s][name] for s in sources])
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


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


DRAW = {
    'scenarioCloud': draw_scenarioCloud,
}
EXAMPLE = sample_scenarios
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
