"""N105 · 负荷峰值与时刻的联合诊断
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41560-022-01105-7/figures/3

python N105.py --data data.json --out figures --format svg pdf png
python N105.py --write-example copy.json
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
ID = 'N105'
SEED = 105
PALETTE = ['#dfc27d', '#f6e8c3', '#80cdc1', '#299689', '#015749']
SIZE = (10.75, 10.13)
PANELS = [
    ('a', 'powerClocks', (0.079, 0.087, 0.882, 0.884)),
]
MARKS = [[]]
DESIGN = {'font': 7.81}


def color(i):
    return PALETTE[i % len(PALETTE)]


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



def sample_powerClocks(rng):
    group = sample_charging(rng)['a']
    x = group['x']
    schedules = np.array(group['scenarios'])[[0, 10, 5, 12]]
    hours = np.arange(10, 101, 10)
    base = 97 + 11 * np.sin((x - 10) * np.pi / 12) + 5.1 * np.sin((x - 17) * np.pi / 6)
    peaks = np.array([[[21, 17, 18, 19, 18, 17, 17.5], [21, 17, 18, 18, 18.5, 17, 18], [9, 9.5, 10, 11, 10.5, 17, 9.5], [9, 9.5, 10, 10, 11, 17, 9]], [[21, 19, 20, 19, 18.64, 20, 19.5], [21, 20, 20, 20, 11, 17, 19], [9, 10, 10, 10, 11, 10, 9.5], [9, 10, 10, 10, 11, 10, 9.5]]])
    lines = np.array([np.outer([v, 0.88 * v, 0.66 * v, 1.24 * v], (hours / 100) ** (1.47 + k * 0.096)) for k, v in enumerate([14, 20, 15, 10, 12, 21])])
    return dict(a=dict(x=x, baseline=base, load=schedules, categories=group['names'], hatches=group['hatches'], labels=['Home', 'High home', 'High work', 'Limited access'], peak=peaks, policies=['Timer A', 'Timer B', 'Flexible', 'Work A', 'Work B', 'Uncontrolled', 'Default'], keys=['#e71b07', '#ff9b55', '#92d54c', '#93b8df', '#873498', '#777777', '#fcf6c8'], adoption=hours, lines=lines, xlabel='EV adoption (%)', ylabel='Change in peak demand (%)'))


def clock_face(ax,hours,palette):
    """24 小时输入转为十二小时钟面。上午灰色细边，下午深边。"""
    h=vector(hours)
    if len(h)!=len(palette) or np.any((h<0)|(h>=24)):raise ValueError("各策略峰时应落在 0 至 24 小时以内")
    ax.set_aspect("equal");ax.set_xlim(-1.05,1.05);ax.set_ylim(-1.05,1.05);ax.set_axis_off()
    ax.add_patch(patches.Circle((0,0),1.0,ec=INK,lw=1.24,fc=PAPER))
    for end in [(0,.673),(.673,0)]:arrow(ax,(0,0),end,INK,.91)
    placed=[]
    for k,value in enumerate(h):
        angle=value*np.pi/6
        direction=np.array([np.sin(angle),np.cos(angle)])
        choices=[r*direction for r in [.795,.595,.395,.904]]
        point=next((p for p in choices if all(np.linalg.norm(p-v)>.176 for v in placed)),choices[-1])
        placed.append(point)
        ax.add_patch(patches.Circle(point,.127,ec=INK if value>=12 else "#aaaaaa",lw=1.91 if value>=12 else .66,
                         fc=palette[k],hatch=["//","//","//","","","..",""][k],zorder=3.2-k*.06))


def draw_powerClocks(ax,d,i):
    schematic(ax)
    x=vector(d["x"]);base=vector(d["baseline"])
    total=np.asarray(d["load"]);high=np.max(total.sum(1)+base)*1.094
    for j,table in enumerate(total):
        a=subpanel(ax,[j*.213,.777,.198,.216],7.02,True,5)
        a.fill_between(x,0,base,fc="#ababab",lw=0,label="Baseline")
        level=base.copy()
        for k,y in enumerate(table):
            a.fill_between(x,level,level+y,fc=color(k),ec="#223c38",hatch=d["hatches"][k],lw=.43,label=d["categories"][k])
            level+=y
        for v in [base,level]:a.plot(x,v,lw=1.22,color="#132825")
        a.set_title(d["labels"][j],fontsize=8.31,pad=2.85)
        a.set_xlabel("Hour of day",fontsize=7.56,labelpad=1.06)
        a.set_xticks([4,8,12,16,20]);a.set_xlim(0,24);a.set_ylim(0,high)
        if not j:a.set_ylabel("Load (GW)",fontsize=8.32)
        else:a.tick_params(labelleft=False)
        if j==3:a.legend(loc="upper left",bbox_to_anchor=(1.013,1.034),handletextpad=.56,fontsize=6.86)
        for r in range(2):
            q=ax.inset_axes([.213*j,.511-.225*r,.198,.221])
            clock_face(q,d["peak"][r][j],d["keys"])
        if j<3:ax.plot([.205+j*.213]*2,[.29,1.01],color=INK,lw=.79)
    for k,c in enumerate(d["keys"]):
        y=.644-.0342*k
        ax.add_patch(patches.Rectangle((.861,y-.0092),.035,.0184,ec=INK,lw=.71,fc=c,hatch=["//","//","//","","","..",""][k]))
        ax.text(.904,y,d["policies"][k],fontsize=7.02,va="center")
    ax.text(.86,.365,"Grey edge   a.m.\nBlack edge  p.m.",fontsize=7.23,linespacing=1.57)
    ticks=vector(d["adoption"]);v=np.asarray(d["lines"])
    for j,indices in enumerate([[5],[0,1,2],[3,4]]):
        a=subpanel(ax,[j*.283,.009,.249,.222],7.22,True,5)
        for k in indices:
            for l,values in enumerate(v[k]):
                a.plot(ticks,values,color=d["keys"][k],ls=["-",":","--","-."][l],marker=["o","^","s","o","v","*"][k],
                    mec="none",ms=4.76 if k!=5 else 6.48,lw=1.08,label=d["policies"][k] if not l else None)
        a.set_ylim(0,1.092*np.max(v));a.set_xlim(ticks.min(),ticks.max());a.set_xlabel(d["xlabel"],fontsize=8.16,labelpad=2)
        a.legend(fontsize=6.94,handlelength=1.73,loc="upper left")
        if not j:a.set_ylabel(d["ylabel"],fontsize=8.27)
        else:a.tick_params(labelleft=False)
    handles=[Line2D([],[],lw=1.04,c=INK,ls=s) for s in ["-",":","--","-."]]
    ax.legend(handles,d["labels"],loc="center left",bbox_to_anchor=(.833,.155),fontsize=7.39)
    for y,key in zip([1.008,.72,.493,.244],"abcd"):ax.text(-.071,y,key,fontsize=10.51,weight="bold")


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


def sample_charging(rng):
    x = np.linspace(0, 24, 289)

    def kernel(cx, s):
        return np.exp(-(((x - cx + 12) % 24 - 12) / s) ** 2)
    scenarios = []
    for j in range(14):
        peak = 0
        load = np.stack([16.42 * kernel(21 + peak, 4.58), 6 * kernel(19 + peak, 5.03), 4 * kernel(9 + peak, 2.28), 6.8 * kernel(10 + peak, 3.45), 7.72 * kernel(11 + peak, 4.21)])
        factors = [[1, 1, 0.77, 0, 0], [0.72, 0.77, 0.15, 0, 0], [0.07, 0.06, 1, 1.51, 0.28], [0.28, 0.52, 0.16, 0.077, 0.26], [0.14, 0.56, 0.53, 0.64, 0.47], [0.11, 0.15, 1.42, 1.89, 1.39], [0.25, 0.21, 0.15, 0.094, 0.07], [0.236, 0.084, 1.57, 2.0, 1.02], [0.261, 0.25, 0.09, 0.093, 0.13], [0.9, 1, 0.58, 0.06, 0.11], [0.41, 0.76, 0.9, 1.46, 0.24], [0.36, 0.44, 0.24, 0.62, 0.93], [0.12, 0.73, 0.88, 1.36, 1.53], [0.26, 0.51, 0.72, 0.82, 0.77]][j]
        scenarios.append(load * np.asarray(factors)[:, None] + 0.45 * rng.uniform(0, 0.28, (5, len(x))))
    return dict(a=dict(x=x, scenarios=scenarios, names=['Home L2', 'Shared L2', 'Workplace', 'Public L2', 'Fast charge'], hatches=['//', '///', '\\\\', 'x', '.'], xlabel='Hour of day', ylabel='Load (GW)'))


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'powerClocks': draw_powerClocks,
}
EXAMPLE = sample_powerClocks
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
