"""N228 · 土地用途的分类层次
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41597-025-04991-0/figures/2

python N228.py --data data.json --out figures --format svg pdf png
python N228.py --write-example copy.json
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
from matplotlib.ticker import MaxNLocator

INK, GRID, PAPER = "#243344", "#d6dee4", "#ffffff"
STYLE = {"font.family": ["DejaVu Sans", "Microsoft YaHei"] if sys.platform == "win32" else ["DejaVu Sans"],
         "font.size": 7.5, "axes.linewidth": .65, "axes.edgecolor": INK,
         "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
         "xtick.major.width": .55, "ytick.major.width": .55,
         "xtick.major.size": 2.4, "ytick.major.size": 2.4,
         "svg.fonttype": "none", "pdf.fonttype": 42, "ps.fonttype": 42,
         "lines.solid_capstyle": "round", "legend.frameon": False}


INK = "#1c2024"
GRID = "#dee1e3"
STYLE.update({"font.family": ["Arial", "DejaVu Sans", "Microsoft YaHei"] if sys.platform=="win32" else ["DejaVu Sans"], "text.color":INK,"axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK,"axes.edgecolor":INK,"axes.linewidth":.74,"hatch.linewidth":.36})
ID = 'N228'
SEED = 228
PALETTE = ['#73DFFF', '#FF73DF', '#FF7F7F', '#FFD37F']
SIZE = (7.8, 5.8206)
PLATE = {'0': {'background': '#ffffff',
       'objects': [{'shape': 'disc', 'box': [2, 2.5, 14, 15], 'fill': '#edc05e', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [18.5, 1.5, 29, 5], 'fill': '#edc05e', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [18.5, 7.5, 29, 5], 'fill': '#edc05e', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [18.5, 13.5, 29, 5], 'fill': '#edc05e', 'accent': '#da9660'},
                   {'shape': 'disc', 'box': [52, 2.5, 14, 15], 'fill': '#619ac9', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [68.5, 1.5, 29, 5], 'fill': '#619ac9', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [68.5, 7.5, 29, 5], 'fill': '#619ac9', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [68.5, 13.5, 29, 5], 'fill': '#619ac9', 'accent': '#da9660'},
                   {'shape': 'disc', 'box': [2, 22, 14, 15], 'fill': '#46a89c', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [18.5, 21, 29, 5], 'fill': '#46a89c', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [18.5, 27, 29, 5], 'fill': '#46a89c', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [18.5, 33, 29, 5], 'fill': '#46a89c', 'accent': '#da9660'},
                   {'shape': 'disc', 'box': [52, 22, 14, 15], 'fill': '#d17b9d', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [68.5, 21, 29, 5], 'fill': '#d17b9d', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [68.5, 27, 29, 5], 'fill': '#d17b9d', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [68.5, 33, 29, 5], 'fill': '#d17b9d', 'accent': '#da9660'},
                   {'shape': 'disc', 'box': [2, 41.5, 14, 15], 'fill': '#75a864', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [18.5, 40.5, 29, 5], 'fill': '#75a864', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [18.5, 46.5, 29, 5], 'fill': '#75a864', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [18.5, 52.5, 29, 5], 'fill': '#75a864', 'accent': '#da9660'},
                   {'shape': 'disc', 'box': [52, 41.5, 14, 15], 'fill': '#c85a56', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [68.5, 40.5, 29, 5], 'fill': '#c85a56', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [68.5, 46.5, 29, 5], 'fill': '#c85a56', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [68.5, 52.5, 29, 5], 'fill': '#c85a56', 'accent': '#da9660'},
                   {'shape': 'disc', 'box': [2, 61, 14, 15], 'fill': '#ae8aca', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [18.5, 60, 29, 5], 'fill': '#ae8aca', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [18.5, 66, 29, 5], 'fill': '#ae8aca', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [18.5, 72, 29, 5], 'fill': '#ae8aca', 'accent': '#da9660'},
                   {'shape': 'disc', 'box': [52, 61, 14, 15], 'fill': '#939ca6', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [68.5, 60, 29, 5], 'fill': '#939ca6', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [68.5, 66, 29, 5], 'fill': '#939ca6', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [68.5, 72, 29, 5], 'fill': '#939ca6', 'accent': '#da9660'},
                   {'shape': 'disc', 'box': [2, 80.5, 14, 15], 'fill': '#6b695e', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [18.5, 79.5, 29, 5], 'fill': '#6b695e', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [18.5, 85.5, 29, 5], 'fill': '#6b695e', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [18.5, 91.5, 29, 5], 'fill': '#6b695e', 'accent': '#da9660'},
                   {'shape': 'disc', 'box': [52, 80.5, 14, 15], 'fill': '#7bbed9', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [68.5, 79.5, 29, 5], 'fill': '#7bbed9', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [68.5, 85.5, 29, 5], 'fill': '#7bbed9', 'accent': '#da9660'},
                   {'shape': 'box', 'box': [68.5, 91.5, 29, 5], 'fill': '#7bbed9', 'accent': '#da9660'}],
       'arrows': [[[16, 10], [18.5, 4], '#939ca6', 0],
                  [[16, 10], [18.5, 10], '#939ca6', 0],
                  [[16, 10], [18.5, 16], '#939ca6', 0],
                  [[66, 10], [68.5, 4], '#939ca6', 0],
                  [[66, 10], [68.5, 10], '#939ca6', 0],
                  [[66, 10], [68.5, 16], '#939ca6', 0],
                  [[16, 29.5], [18.5, 23.5], '#939ca6', 0],
                  [[16, 29.5], [18.5, 29.5], '#939ca6', 0],
                  [[16, 29.5], [18.5, 35.5], '#939ca6', 0],
                  [[66, 29.5], [68.5, 23.5], '#939ca6', 0],
                  [[66, 29.5], [68.5, 29.5], '#939ca6', 0],
                  [[66, 29.5], [68.5, 35.5], '#939ca6', 0],
                  [[16, 49], [18.5, 43], '#939ca6', 0],
                  [[16, 49], [18.5, 49], '#939ca6', 0],
                  [[16, 49], [18.5, 55], '#939ca6', 0],
                  [[66, 49], [68.5, 43], '#939ca6', 0],
                  [[66, 49], [68.5, 49], '#939ca6', 0],
                  [[66, 49], [68.5, 55], '#939ca6', 0],
                  [[16, 68.5], [18.5, 62.5], '#939ca6', 0],
                  [[16, 68.5], [18.5, 68.5], '#939ca6', 0],
                  [[16, 68.5], [18.5, 74.5], '#939ca6', 0],
                  [[66, 68.5], [68.5, 62.5], '#939ca6', 0],
                  [[66, 68.5], [68.5, 68.5], '#939ca6', 0],
                  [[66, 68.5], [68.5, 74.5], '#939ca6', 0],
                  [[16, 88], [18.5, 82], '#939ca6', 0],
                  [[16, 88], [18.5, 88], '#939ca6', 0],
                  [[16, 88], [18.5, 94], '#939ca6', 0],
                  [[66, 88], [68.5, 82], '#939ca6', 0],
                  [[66, 88], [68.5, 88], '#939ca6', 0],
                  [[66, 88], [68.5, 94], '#939ca6', 0]],
       'labels': [[9, 10, 'Group 1', 6.5, '#182e36'],
                  [33, 4, 'Low intensity', 6, '#182e36'],
                  [33, 10, 'Medium intensity', 6, '#182e36'],
                  [33, 16, 'High intensity', 6, '#182e36'],
                  [59, 10, 'Group 2', 6.5, '#182e36'],
                  [83, 4, 'Low intensity', 6, '#182e36'],
                  [83, 10, 'Medium intensity', 6, '#182e36'],
                  [83, 16, 'High intensity', 6, '#182e36'],
                  [9, 29.5, 'Group 3', 6.5, '#182e36'],
                  [33, 23.5, 'Low intensity', 6, '#182e36'],
                  [33, 29.5, 'Medium intensity', 6, '#182e36'],
                  [33, 35.5, 'High intensity', 6, '#182e36'],
                  [59, 29.5, 'Group 4', 6.5, '#182e36'],
                  [83, 23.5, 'Low intensity', 6, '#182e36'],
                  [83, 29.5, 'Medium intensity', 6, '#182e36'],
                  [83, 35.5, 'High intensity', 6, '#182e36'],
                  [9, 49, 'Group 5', 6.5, '#182e36'],
                  [33, 43, 'Low intensity', 6, '#182e36'],
                  [33, 49, 'Medium intensity', 6, '#182e36'],
                  [33, 55, 'High intensity', 6, '#182e36'],
                  [59, 49, 'Group 6', 6.5, '#182e36'],
                  [83, 43, 'Low intensity', 6, '#182e36'],
                  [83, 49, 'Medium intensity', 6, '#182e36'],
                  [83, 55, 'High intensity', 6, '#182e36'],
                  [9, 68.5, 'Group 7', 6.5, '#182e36'],
                  [33, 62.5, 'Low intensity', 6, '#182e36'],
                  [33, 68.5, 'Medium intensity', 6, '#182e36'],
                  [33, 74.5, 'High intensity', 6, '#182e36'],
                  [59, 68.5, 'Group 8', 6.5, '#182e36'],
                  [83, 62.5, 'Low intensity', 6, '#182e36'],
                  [83, 68.5, 'Medium intensity', 6, '#182e36'],
                  [83, 74.5, 'High intensity', 6, '#182e36'],
                  [9, 88, 'Group 9', 6.5, '#182e36'],
                  [33, 82, 'Low intensity', 6, '#182e36'],
                  [33, 88, 'Medium intensity', 6, '#182e36'],
                  [33, 94, 'High intensity', 6, '#182e36'],
                  [59, 88, 'Group 10', 6.5, '#182e36'],
                  [83, 82, 'Low intensity', 6, '#182e36'],
                  [83, 88, 'Medium intensity', 6, '#182e36'],
                  [83, 94, 'High intensity', 6, '#182e36']]}}
PANELS = [
    ('a', 'plate', (0.015, 0.054, 0.97, 0.921)),
]
MARKS = [[]]
PROJECTION = {}
IMAGE_PANELS = []


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


def make_example():
    """仅示例模式调用。所有数据均为演示值。"""
    rng = np.random.default_rng(SEED)
    doc = {"_demo": True}
    for i, (key, kind, rect) in enumerate(PANELS):
        doc[key] = HANDLERS[kind][0](kind, rng, i)
    return study_example(doc)


def normalise(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


def render(spec, root=Path(".")):
    """传入各面板的真实数据。缺少数据时报错，避免混入随机值。"""
    if type(spec.get("_demo")) is not bool:
        raise ValueError("请保留 _demo 布尔标记。示例数据用 true，确认替换全部数据后用 false")
    demo = spec["_demo"]
    expected = {key for key, _, _ in PANELS}
    missing = expected - spec.keys()
    if missing:
        raise ValueError("缺少面板 " + ", ".join(sorted(missing)))
    with rc_context(STYLE):
        fig = Figure(figsize=SIZE, facecolor=PAPER)
        main_axes=[]
        for i, (key, kind, rect) in enumerate(PANELS):
            start=_before_panel(fig)
            data = spec[key]
            mode = PROJECTION.get(kind)
            ax = fig.add_axes(rect, projection=mode)
            narrow = small(ax)
            fs = data.get("font", 5.6 if narrow else 7.1)
            if mode is None:
                ax.spines[["top", "right"]].set_visible(False)
                ax.xaxis.set_major_locator(MaxNLocator(4 if narrow else 6))
                ax.yaxis.set_major_locator(MaxNLocator(3 if rect[3]*SIZE[1]<1.6 else 5))
            ax.tick_params(labelsize=fs, pad=1.8)
            ax.set_axisbelow(True)
            if kind in IMAGE_PANELS:
                data = dict(data, _root=root, _demo=demo)
            check_panel(data,kind,key)
            main_axes.append(ax)
            HANDLERS[kind][1](ax, data, kind)
            panel_style(ax,data,kind,i)
            if data.get("title") and kind!="leadbox":
                ax.set_title(data["title"], fontsize=data.get("title_size",fs+1), weight=data.get("weight","medium"), pad=4)
            if data.get("xlabel"):
                ax.set_xlabel(data["xlabel"], fontsize=fs, labelpad=2)
            if data.get("ylabel"):
                ax.set_ylabel(data["ylabel"], fontsize=fs, labelpad=2)
            for name in ("xlim", "ylim"):
                if name in data:
                    ax.set(**{name: data[name]})
            if MARKS is not None:
                if MARKS[i]:
                    x,y = _letter(i,*MARKS[i],top_down=True)
                    tag=data.get("panel_label",key)
                    fig.text(x,1-y,tag.upper() if ID.startswith("S") or ID in ("N58","N59") else tag,
                             fontsize=data.get("letter_size",10),weight="bold",va="top",color="#161616")
            elif len(PANELS) > 1:
                x, y, w, h = rect
                fig.text(max(.006,x - .29/SIZE[0]), min(1-.19/SIZE[1],y + h + .055/SIZE[1]),
                         key.upper() if ID.startswith("S") else key,
                         fontsize=7.8 if narrow else 9, weight="bold", va="bottom")
            _tag_panel(fig,start,key)
        style_legend(fig,main_axes)
        if demo:
            fig.text(.99, .04/SIZE[1], f"{ID}   /   " + "DEMO DATA   ·   STYLE STUDY", ha="right",
                     va="bottom", color="#63768a", fontsize=6.5)
        return fig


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



def sample_canvas(kind,rng,i):
    import copy
    return copy.deepcopy(PLATE[str(i)])


def symbol(ax,kind,x,y,w,h,c,accent):
    """在矩形内绘制一个图元，坐标原点在左上方。"""
    from matplotlib.transforms import Affine2D
    tr=Affine2D().scale(w,h).translate(x,y)+ax.transData
    def block(a,b,u,v,fill,stroke="none",lw=.6):
        ax.add_patch(patches.Rectangle((a,b),u,v,facecolor=fill,edgecolor=stroke,lw=lw,transform=tr))
    def dot(a,b,r,fill,ec="none",lw=.55):
        ax.add_patch(patches.Circle((a,b),r,fc=fill,ec=ec,lw=lw,transform=tr))
    def poly(points,fill,edge="none",lw=.5):
        ax.add_patch(patches.Polygon(points,facecolor=fill,edgecolor=edge,lw=lw,transform=tr))
    def line(points,tone=INK,lw=.7,ls="-"):
        ax.plot(*np.asarray(points).T,c=tone,lw=lw,ls=ls,transform=tr,clip_on=True)
    soft=blend(c,PAPER,.76)
    shade=blend(c,INK,.36)
    if kind in ("box","round","solid","frame"):
        ax.add_patch(patches.FancyBboxPatch((0,0),1,1,boxstyle="round,pad=0,rounding_size="+(".115" if kind=="round" else ".012"),
                     fc=c if kind=="solid" else "none" if kind=="frame" else soft,ec=shade,lw=.76,transform=tr))
    elif kind in ("disc","hub","orbit","wheel","sun","cell","lens"):
        dot(.5,.5,.467,soft if kind!="orbit" else "none",shade,.86)
        if kind=="wheel":
            for j in range(6):
                ax.add_patch(patches.Wedge((.5,.5),.461,60*j,60*(j+1),width=.20,
                             fc=blend([accent,c,"#f1ca8a"][j%3],PAPER,.69),ec=shade,lw=.49,transform=tr))
                a=np.pi*(j+.5)/3
                dot(.5+.35*np.cos(a),.5+.35*np.sin(a),.044,c,PAPER)
        if kind in ("cell","lens","hub"):
            dot(.5,.5,.41,blend(c,PAPER,.91),c)
            for j in range(15):
                a=j*2.4
                r=.115+.233*(j%5)/4
                dot(.5+r*np.cos(a),.5+r*np.sin(a),.046 if kind!="lens" else .025,[accent,c,soft][j%3],shade,.21)
            if kind=="cell": dot(.45,.52,.115,accent,shade)
        if kind=="sun":
            dot(.5,.5,.31,c)
            for a in np.arange(12)*np.pi/6:
                line([(.5+.32*np.cos(a),.5+.32*np.sin(a)),(.5+.49*np.cos(a),.5+.49*np.sin(a))],shade,.9)
    elif kind in ("hex","diamond","triangle"):
        m={"hex":6,"diamond":4,"triangle":3}[kind]
        a=np.arange(m)*np.pi*2/m-np.pi/2
        poly(np.c_[.5+.48*np.cos(a),.5+.49*np.sin(a)],soft,shade,.8)
    elif kind in ("graph","mesh","cluster","nodegrid"):
        count=6 if kind=="graph" else 13 if kind=="cluster" else 16
        if kind in ("mesh","nodegrid"):
            p=np.array([(.115+j%4*.25,.115+j//4*.25) for j in range(count)])
        else:
            t=np.arange(count)*2.4
            r=np.linspace(.06,.45,count)
            p=np.c_[.5+r*np.cos(t),.5+r*np.sin(t)]
        for j,p0 in enumerate(p):
            for k in np.argsort(np.linalg.norm(p-p0,axis=1))[1:4]:
                if j<k: line([p0,p[k]],shade,.65)
        for j,p0 in enumerate(p): dot(*p0,.047 if count>6 else .072,c if j%3 else accent,shade)
    elif kind in ("wave","curve","spectrum","bands"):
        u=np.linspace(.04,.97,106)
        line([(.04,.04),(.04,.94),(.98,.94)],INK,.65)
        for j in range(3):
            if kind=="spectrum":
                v=.9-.2*j-.34*np.maximum(np.cos(u*(28+3*j)),0)**9
            elif kind=="wave":
                v=.22+j*.28+.093*np.sin(u*24+2*j)*np.cos(u*7)
            else:
                v=.9-.68*np.minimum(1,(u+.13)**(1+j))
            if kind=="bands": ax.fill_between(u,v-.06,v+.06,color=[c,shade,accent][j],lw=0,alpha=.26,transform=tr)
            line(np.c_[u,v],[c,accent,shade][j],.92)
    elif kind in ("grid","bars","table","heat"):
        if kind=="bars":
            for j in range(9):
                v=.18+.6*np.sin(j*.87+.33)**2
                block(.06+j*.097,.92-v,.077,v,[c,accent,shade][j%3])
            line([(.04,.05),(.04,.92),(.97,.92)])
        else:
            for j in range(6):
                for k in range(7):
                    fc=blend(c,accent,.5+.49*np.sin(5*j+k)) if kind=="heat" else shade if j==0 else blend(c,PAPER,.92-.16*(k%2))
                    block(k/7,j/6,1/7,1/6,fc,PAPER,.41)
                    if kind=="table": line([(k/7+.029,j/6+.083),(k/7+.112,j/6+.083)],PAPER if j==0 else INK,.4)
    elif kind in ("tank","film","stack","chip","cube","slab"):
        if kind=="tank":
            block(.075,.14,.85,.78,soft,shade)
            block(.085,.43,.83,.48,blend(c,PAPER,.4))
            for u in (.19,.74):
                block(u,.04,.06,.77,shade,INK)
            for j in range(26): dot(.29+.403*((j*.62)%1),.45+.4*((j*.51)%1),.016,accent)
        else:
            depth=4 if kind in ("film","stack") else 1
            for k in range(depth-1,-1,-1):
                v=k*.15+(.15 if depth==1 else 0)
                p=np.array([[.02,.26],[.58,.04],[.99,.18],[.42,.43]])+[0,v]
                tone=[c,accent,soft,shade][k%4]
                dy=.36 if kind=="cube" else .065
                poly([p[0],p[3],p[3]+[0,dy],p[0]+[0,dy]],blend(tone,INK,.33),INK,.22)
                poly([p[3],p[2],p[2]+[0,dy],p[3]+[0,dy]],blend(tone,INK,.56),INK,.22)
                poly(p,tone,shade,.48)
                if kind=="chip":
                    for q in range(7):
                        a=p[0]+(p[3]-p[0])*(q+.5)/7
                        line([a,a+np.array([.52,-.206])],"#ecc67a",1.2)
            if kind=="film":
                for j in range(15):
                    dot(.2+.56*((j*.67)%1),.15+.13*((j*.42)%1),.021,shade)
    elif kind in ("person","walker","seat"):
        dot(.49,.147,.093,soft,shade)
        poly([(.36,.28),(.64,.28),(.61,.58),(.39,.58)],c,shade)
        for sign in (-1,1):
            line([(.5+.13*sign,.3),(.5+.24*sign,.49),(.5+.3*sign,.58)],shade,1.52)
            line([(.5+.06*sign,.58),(.5+.105*sign,.75),(.5+.19*sign,.957)],shade,2.06)
        if kind=="seat":
            dot(.49,.72,.216,"none",INK,1.4)
            line([(.26,.38),(.34,.68),(.73,.68),(.83,.89)],accent,1.53)
    elif kind in ("tree","forest","farm"):
        for j in range(1 if kind=="tree" else 7):
            a=.5 if kind=="tree" else .09+.135*j
            r=.19 if kind=="tree" else .069
            b=.45 if kind=="tree" else .32+.078*np.sin(j)
            block(a-.104*r,b,.208*r,.88-b,"#77462b")
            for q in range(5):
                dot(a+r*.84*np.cos(1.24*q),b+r*.63*np.sin(1.24*q),r,[c,shade,c,soft,c][q%5])
            if kind=="tree":
                for q in range(7):
                    line([(a,.78),(.25+.09*q,.923),(.126+.134*q,.97)],"#76401e",.76)
    elif kind in ("town","plant","house"):
        for j in range(5 if kind!="house" else 1):
            a=.07+j*.177
            v=.17+.35*np.sin(j+1)**2
            width=.16 if kind!="house" else .81
            block(a,v,width,.91-v,[c,shade,soft][j%3],shade,.5)
            for q in range(3):
                block(a+.12*width,v+.1*q+.053,width*.74,.043,accent)
        if kind=="plant":
            block(.69,.06,.067,.54,shade)
            for k in range(4): block(.69,.13*k+.06,.067,.047,accent)
        if kind=="house":
            poly([(.04,.47),(.48,.11),(.92,.47)],accent,shade)
    elif kind in ("car","bus","device"):
        block(.073,.34,.84,.396,c,shade)
        block(.185,.128,.52,.324,soft,shade)
        if kind=="device":
            block(.22,.17,.45,.47,INK)
            line([(.23,.49),(.35,.49),(.42,.29),(.46,.54),(.51,.41),(.65,.41)],accent,.9)
        else:
            for u in (.26,.73): dot(u,.76,.123,INK)
    elif kind in ("road","coast","earth","river","ground","water","sky"):
        if kind=="road":
            line([(.62,-.14),(.17,.36),(.12,.48),(.18,.63),(.69,1.06)],"#343d4e",30)
            line([(.62,-.14),(.17,.36),(.12,.48),(.18,.63),(.69,1.06)],PAPER,.88,"--")
        elif kind=="river":
            t=np.linspace(.02,.99,80)
            line(np.c_[.42+.22*np.cos(7*t)+.08*np.sin(t*13),t],c,10)
        elif kind=="sky":
            for j in range(28):
                block(0,j/28,1,1.04/28,blend(c,PAPER,j/32))
        elif kind=="water":
            block(0,.06,1,.94,c)
            for j in range(7):
                u=np.linspace(.04,.96,60)
                line(np.c_[u,.14+.12*j+.035*np.sin(24*u+2*j)],soft,.48)
        else:
            u=np.linspace(0,1,56)
            t=.12+.64*u+.105*np.sin(8*u+.45)+.04*np.sin(u*22)
            if kind=="coast":
                block(0,.29,1,.71,accent)
                poly([(0,0),*zip(u,t),(1,1),(0,1)],"#937252")
                line(np.c_[u,t],c,4.1)
            else:
                block(0,0,1,1,accent)
                for j in range(4):
                    line(np.c_[u,.16+j*.177+.047*np.sin(u*15+j*.55)],soft,.64)
                block(0,.01,1,.096,c)
    elif kind=="barrier":
        line([(.02,.23),(.21,.7),(.49,.45),(.74,.84),(.99,.6)],INK,2.8)
        line([(.02,.23),(.21,.7),(.49,.45),(.74,.84),(.99,.6)],c,1.7)
    elif kind in ("path","filter","hourglass"):
        if kind=="hourglass":
            poly([(.12,.06),(.88,.06),(.49,.5),(.86,.92),(.14,.92),(.51,.5)],soft,shade,.8)
            poly([(.27,.218),(.73,.218),(.5,.504)],c)
            poly([(.198,.89),(.51,.735),(.802,.89)],accent)
            line([(.5,.49),(.5,.77)],c,.6)
        else:
            for j in range(6):
                v=.12+j*.15
                line([(.01,v),(.43,.5+(v-.5)*.24),(.76,.5-(v-.5)*.6),(.99,.5-(v-.5)*.77)],c,.76)
            for a in (.42,.77): ax.add_patch(patches.Ellipse((a,.5),.082,.82,fc=soft,ec=shade,lw=.65,alpha=.65,transform=tr))


def plot_canvas(ax, d, kind):
    ax.set(xlim=(0, 100), ylim=(100, 0))
    ax.set_axis_off()
    if d.get('background'):
        ax.add_patch(patches.Rectangle((0, 0), 100, 100, fc=d['background'], lw=0, zorder=-1))
    for item in d['objects']:
        symbol(ax, item['shape'], *item['box'], item['fill'], item.get('accent', '#e99961'))
    for a, b, c, bend in d.get('arrows', []):
        arrow(ax, a, b, c, 1.06, bend, zorder=2.5)
    for x, y, label, pt, tone in d.get('labels', []):
        ax.text(x, y, label, fontsize=pt, ha='center', va='center', color=tone, zorder=4)


def study_example(doc):
    for j, label in enumerate(doc['a']['labels']):
        label[3] = 8.6 if j % 4 else 9.1
    return doc


def check_panel(d, kind, key):
    for s in d.get('series', []):
        if not isinstance(s, dict):
            continue
        if 'low' in s and 'value' in s:
            values = np.array([s['low'], s['value'], s['high']], float)
            if not np.isfinite(values).all() or (np.diff(values, axis=0) < 0).any():
                raise ValueError(key + ' 区间必须覆盖点估计，且端点和估计均须有限')
        if 'y' in s:
            x = s['x'] if 'x' in s else d['x']
            if len(s['y']) != len(x):
                raise ValueError(key + ' 横纵数据长度不一致')
            if kind in ('fit', 'multiFit', 'quadratic') and len(set(x)) < (3 if kind == 'quadratic' else 2):
                raise ValueError(key + ' 拟合需要不同横坐标')
            if 'lower' in s or 'upper' in s:
                lo, hi = (np.asarray(s['lower']), np.asarray(s['upper']))
                if len(lo) != len(x) or len(hi) != len(x) or (not (lo <= hi).all()):
                    raise ValueError(key + ' 包络上下界或长度错误')
        if 'samples' in s and 'categories' in d:
            if len(s['samples']) != len(d['categories']) or not all((len(v) for v in s['samples'])):
                raise ValueError(key + ' 分组和样本数量不匹配或有空组')
    if kind == 'zoom':
        x0, x1, y0, y1 = d['zoom']
        if x0 >= x1 or y0 >= y1 or (not any((x0 <= v <= x1 for v in d['x']))):
            raise ValueError(key + ' 放大窗范围无效')
    if kind in ('matrix', 'table') and np.shape(d['values']) != (len(d['rows']), len(d['columns'])):
        raise ValueError(key + ' 矩阵形状须与行列标记相符')


def panel_style(ax, d, kind, i):
    if kind in ('residual', 'fit', 'cloud', 'transition', 'table', 'clock', 'rankerr', 'variance', 'lag', 'citydensity'):
        ax.tick_params(direction='in', length=2.8)
    for j, item in enumerate(ax.patches[1:1 + len(d['objects'])]):
        c = d['objects'][j]['fill']
        item.set_facecolor(c if j % 4 == 0 else PAPER)
        item.set_edgecolor(c)
        item.set_linewidth(1.05)
    for j, t in enumerate(ax.texts):
        if j % 4 == 0:
            t.set_fontweight('bold')
    if 'guide' in d:
        for item in d['guide']:
            ax.annotate(item['label'], xy=item['xy'], xytext=item['at'], textcoords='axes fraction', fontsize=7, ha='center', va='center', arrowprops=dict(arrowstyle='->', lw=0.78, color=INK))


def style_legend(fig, axes):
    """为同一语义的系列共用底部图例。"""


HANDLERS = {
    'plate': (sample_canvas, plot_canvas),
}


if __name__ == "__main__":
    main()
