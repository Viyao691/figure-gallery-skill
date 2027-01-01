"""N58 · 足球传球网络与邻接矩阵对读
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41598-020-76835-3/figures/1

python N58.py --data data.json --out figures --format svg pdf png
python N58.py --write-example copy.json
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
ID = 'N58'
SEED = 58
PALETTE = ['#503EB8', '#7A7AFA', '#0071BD', '#D7D8F8']
SIZE = (9.2, 5.7573)
PANELS = [
    ('a', 'pitch', (0.105, 0.48, 0.37, 0.446)),
    ('b', 'adj', (0.555, 0.461, 0.265, 0.466)),
    ('c', 'pitch', (0.079, 0.031, 0.265, 0.304)),
    ('d', 'pitch', (0.37, 0.031, 0.265, 0.304)),
    ('e', 'pitch', (0.665, 0.031, 0.265, 0.304)),
]
MARKS = [[0.068, 0.01], [0.479, 0.01], [0.035, 0.59], [0.327, 0.59], [0.626, 0.59]]
PROJECTION = {}
IMAGE_PANELS = []


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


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
            if kind=="adj" and "source" in data:
                data=spec[data["source"]]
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



def sample_football(kind, rng, i):
    if kind == 'adj':
        return dict(source='a')
    if kind == 'matchstudy':
        return dict(top=['Same\nteam', 'Matrix\ncomparison', 'Other\nteams'], centre='Different\nscales', bottom=['Consistency', 'Identifiability'], xlabel='Number of nodes')
    if kind in ('consistent', 'identifiable'):
        n = np.arange(2, 20.01, 0.33) ** 2
        runs = []
        for j in range(8):
            z = 1 / (1 + n / (33 + j * 2.3)) ** 1.27 if kind == 'consistent' else 0.17 * (1 - np.exp(-n / 27)) * np.exp(-n / 278) + 0.014
            runs.append(z * rng.normal(1, 0.065, len(z)))
        return dict(nodes=n, runs=runs)
    g = {0: 5, 2: 3, 3: 7, 4: 11}[i]
    r = np.random.default_rng(SEED)
    start = r.beta([2.2, 1.1], [2.3, 1.05], (1070, 2))
    end = start + r.normal([0.007, 0], [0.142, 0.125], start.shape)
    end[::6] = r.uniform(0, 1, end[::6].shape)

    def zone(p):
        a, b = np.floor(p.clip(0, 0.99999) * g).astype(int).T
        return a * g + b
    mat = np.zeros((g * g, g * g), int)
    np.add.at(mat, (zone(start), zone(end)), 1)
    xy = [((a + 0.5) * 105 / g, (b + 0.5) * 68 / g) for a in range(g) for b in range(g)]
    extra = []
    return dict(xy=xy, passes=mat, labels=[str(k + 1) for k in range(g * g)], grid=g, other_matches=extra, threshold=1, highlights=[6, 16], letter_size=14)


def plot_football(ax, d, kind):
    if kind == 'matchstudy':
        schematic(ax)
        arrow(ax, (0.349, 1.62), (0.475, 1.62), '#aaa', 3.4, clip_on=False)
        ax.plot([0.625, 0.51], [1.04, 1.04], c='#aaa', lw=3.4, clip_on=False)
        arrow(ax, (0.51, 1.05), (0.51, 0.935), '#aaa', 3.4, clip_on=False)
        for x, txt in zip([0.19, 0.5, 0.81], d['top']):
            compare_label(ax, x, 0.83, txt)
        compare_label(ax, 0.5, 0.425, d['centre'])
        for x, txt in zip([0.245, 0.755], d['bottom']):
            compare_label(ax, x, 0.046, txt)
        for a, b in [((0.39, 0.83), (0.26, 0.83)), ((0.61, 0.83), (0.72, 0.83)), ((0.5, 0.74), (0.5, 0.54)), ((0.5, 0.34), (0.5, 0.16)), ((0.5, 0.16), (0.4, 0.16)), ((0.5, 0.16), (0.6, 0.16))]:
            arrow(ax, a, b, '#aaaaaa', 2.8)
        ax.text(0.5, 0.052, d['xlabel'], fontsize=8, ha='center', va='center')
        return
    if kind in ('consistent', 'identifiable'):
        for j, y in enumerate(d['runs']):
            ax.scatter(d['nodes'], y, s=6, c=['#b34b35', '#e3b340', '#157c77', '#34405f'][j % 4], lw=0)
        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)
        return
    pts = np.asarray(d['xy'])
    mat = np.asarray(d['passes'], float)
    tags = d['labels']
    n = len(pts)
    if mat.shape != (n, n) or len(tags) != n or (mat < 0).any():
        raise ValueError('passes 必须是与 xy 和 labels 顺序一致的非负方阵')
    for j, other in reversed(list(enumerate(d.get('other_matches', []), 1))):
        x, y, w, h = ax.get_position().bounds
        behind = ax.figure.add_axes([x - 0.028 * j, y + 0.029 * j, w, h], zorder=-j)
        plot_football(behind, dict(d, other_matches=[], passes=other), kind)
        behind.set_xticks([])
        behind.set_yticks([])
    if kind == 'adj':
        cmap = colors.LinearSegmentedColormap.from_list('passes', ['#462fa7', '#504abe', '#2899dc', '#18d0c0', '#dede34', '#fff244'])
        art = ax.pcolormesh(mat, cmap=cmap, vmin=0, edgecolors='none')
        every = max(1, n // 5)
        ix = np.arange(every - 1, n, every) if n > 12 else np.arange(n)
        for setter in (ax.set_xticks, ax.set_yticks):
            setter(ix + 0.5, [tags[k] for k in ix])
        ax.invert_yaxis()
        ax.set_aspect('equal')
        ax.tick_params(length=1.8, pad=2, labelsize=5)
        col, row = d.get('highlights', [n // 4, 2 * n // 3])
        if 0 <= col < n and 0 <= row < n:
            for left, top, w, h in [(col, 0, 1, n), (0, row, n, 1)]:
                ax.add_patch(patches.FancyBboxPatch((left, top), w, h, boxstyle='round,pad=.14,rounding_size=.61', fc='none', ec='black', lw=1, clip_on=False))
            diag = patches.FancyBboxPatch((0, -0.57), np.sqrt(2) * n, 1.14, boxstyle='round,pad=.06,rounding_size=.5', fc='none', ec='black', lw=1, clip_on=False)
            from matplotlib.transforms import Affine2D
            ax.add_patch(diag)
            diag.set_transform(Affine2D().rotate_deg(45) + ax.transData)
            for a, b, label in [((col + 0.5, 0), (col + 2, -1.27), 'INCOMING PASSES'), ((n, row + 0.5), (n + 2, row + 0.5), 'OUTGOING\nPASSES'), ((n - 1, n - 1), (n + 2, n - 1), 'PASSES\nINSIDE REGION')]:
                ax.annotate(label, a, xytext=b, weight='bold', fontsize=7.6, va='center', annotation_clip=False, arrowprops=dict(arrowstyle='-', color='black', lw=0.8))
        cb = ax.figure.colorbar(art, cax=ax.inset_axes([-0.215, 0, 0.08, 1]))
        cb.ax.tick_params(labelsize=5, length=1.4, pad=1.4)
        cb.solids.set_rasterized(False)
        cb.outline.set_linewidth(0.3)
        return
    g = d.get('grid', 0)
    ax.set(xlim=(0, 105), ylim=(0, 68), aspect='equal')
    ax.spines[:].set_visible(True)
    ax.tick_params(length=1.5, pad=1, labelsize=4.1)
    for k in range(1, g):
        ax.axvline(k * 105 / g, color='#d1514b', lw=0.4, zorder=0)
        ax.axhline(k * 68 / g, color='#d1514b', lw=0.4, zorder=0)
    ax.add_patch(patches.Circle((52.5, 34), 9.15, fc='none', ec='black', lw=0.9))
    ax.plot([52.5, 52.5], [0, 68], lw=0.84, color='black')
    for side in (0, 105):
        sign = 1 if not side else -1
        for width, height in ((16.5, 40.32), (5.5, 18.32)):
            ax.add_patch(patches.Rectangle((side, 34 - height / 2), sign * width, height, fc='none', ec='black', lw=0.86))
        a = 0 if not side else 180
        ax.add_patch(patches.Arc((side + 11 * sign, 34), 18.3, 18.3, theta1=a - 53, theta2=a + 53, color='black', lw=0.92))
    maximum = max(mat.max(), 1)
    for a, b in np.argwhere(mat >= d.get('threshold', 1)):
        q = mat[a, b] / maximum
        if a == b:
            angle = np.arctan2(*(pts[a] - [52.5, 34])[::-1])
            r = min(5.6, 15.4 / max(g, 1))
            t = np.linspace(0, 2 * np.pi, 50)
            p = pts[a] + r * np.column_stack((1 - np.cos(t), 0.53 * np.sin(t) * (1 - 0.54 * np.cos(t)))) @ np.array([[np.cos(angle), np.sin(angle)], [-np.sin(angle), np.cos(angle)]])
            ax.plot(*p.T, color='#4448ef', alpha=0.57, lw=0.32 + q * 3)
        else:
            arrow(ax, pts[a], pts[b], '#353ce6', 0.21 + 1.9 * q, 0.065, alpha=min(0.9, 0.28 + 0.54 * q), shrinkA=0, shrinkB=0)
    totals = mat.sum(1) + mat.sum(0)
    ax.scatter(*pts.T, fc='#0476b6', s=1 + (160 if g == 3 else 41 if g < 9 else 11) * (totals / max(totals.max(), 1)) ** 2, lw=0, zorder=3)
    for (x, y), label in zip(pts, tags):
        ax.annotate(label, (x, y), xytext=(1.6, 1.5), textcoords='offset points', fontsize=3.5, color='#0a2a4a', zorder=4)


def compare_label(ax,x,y,text):
    ax.text(x,y,text.upper(),fontsize=11.25,weight="bold",ha="center",va="center",color="black",
            bbox=dict(boxstyle="square,pad=.35",fc="#addae6",ec="#555555",lw=.8))


def study_example(doc):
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
    if 'guide' in d:
        for item in d['guide']:
            ax.annotate(item['label'], xy=item['xy'], xytext=item['at'], textcoords='axes fraction', fontsize=7, ha='center', va='center', arrowprops=dict(arrowstyle='->', lw=0.78, color=INK))


def style_legend(fig, axes):
    """为同一语义的系列共用底部图例。"""


HANDLERS = {
    'adj': (sample_football, plot_football),
    'pitch': (sample_football, plot_football),
}


if __name__ == "__main__":
    main()
