"""N45 · 候选规模与物性一致性四联图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-023-06735-9/figures/2

python N45.py --data data.json --out figures --format svg pdf png
python N45.py --write-example copy.json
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
ID = 'N45'
SEED = 45
PALETTE = ['#491564', '#5F61B4', '#C8B8D0', '#77518C']
SIZE = (6.9, 4.262)
PANELS = [
    ('a', 'stack', (0.071014, 0.605587, 0.407246, 0.33106)),
    ('b', 'step', (0.571014, 0.605587, 0.407246, 0.33106)),
    ('c', 'stack', (0.071014, 0.152515, 0.407246, 0.284133)),
    ('d', 'fit', (0.571014, 0.152515, 0.407246, 0.284133)),
]
MARKS = None
PROJECTION = {}
IMAGE_PANELS = []


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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



def sample_lines(kind, rng, i):
    n = 110 if kind in ('events', 'signal', 'ensemble', 'band', 'windows') else 38
    t = np.linspace(0, 1, n)
    k = {'signal': 5, 'step': 3, 'sigmoid': 6, 'residual': 2, 'fan': 4, 'ensemble': 13, 'tail': 1, 'events': 1, 'peak': 1, 'band': 1, 'error': 1, 'windows': 2}.get(kind, 3)
    k = k
    k = k
    d = dict(x=t, series=[], xlabel='Time', ylabel='Value')
    if kind in ('events', 'intervene'):
        d['events'] = [0.2, 0.43, 0.72, 0.82] if kind == 'events' else [0.44]
    if kind in ('windows', 'phases'):
        d['spans'] = [[0.08, 0.21], [0.42, 0.56], [0.75, 0.89]]
    if kind == 'tail':
        d.update(x=t * n + 1, xlabel='Rank', ylabel='Frequency', marks=[3, 14, 28])
    if kind == 'fan':
        d['split'] = 0.46
    for j, label in enumerate(names(k)):
        noise = rng.normal(0, 0.033, n)
        z = 0.42 + 0.1 * j + 0.16 * np.sin(10 * t + 0.6 * j) + noise
        if kind == 'trend':
            z = (0.3 + j * 0.15) * t + 0.15 + np.cumsum(noise) * 0.25
        elif kind == 'band':
            z = 0.25 + 0.35 * t + 0.12 * np.sin(7 * t + i) + noise * 0.65
        elif kind in ('peak', 'peaks', 'error'):
            z = 0.02 + 0.5 * np.exp(-((t - 0.33 - 0.12 * j) / 0.055) ** 2) + np.abs(noise) * 2
        elif kind == 'signal':
            z = np.sin(t * 29 + 0.6 * j) * 0.14 + noise + j + 0.5 * np.exp(-((t - 0.58) / 0.016) ** 2)
        elif kind == 'cum':
            z = np.cumsum(np.abs(noise) + 0.01 * j)
        elif kind == 'step':
            z = np.cumprod(1 - rng.choice([0.0, 0.035 + j * 0.02], n, p=[0.55, 0.45]))
        elif kind == 'intervene':
            z = j * 0.17 + np.where(t < 0.44, 0.32, 0.32 + (0.33 - 0.16 * j) * np.exp(-4 * (t - 0.44))) + noise
        elif kind == 'residual':
            z = np.exp(-t * 2) * np.sin(11 * t + j) * 0.15 + noise
        elif kind == 'windows':
            z = 0.52 + 0.32 * np.sin(6 * np.pi * t + j * np.pi)
        elif kind == 'sigmoid':
            z = 1 / (1 + np.exp(-(6 + 2 * j if i else 10) * (t - (0.5 if i else 0.35 + 0.06 * j))))
        elif kind == 'fan':
            z = 0.18 + 0.19 * t + 0.04 * np.sin(10 * t) + np.maximum(0, t - 0.46) * (0.55 * j - 0.3)
        elif kind == 'ensemble':
            z = 0.2 + 0.53 * (1 - np.exp(-4 * t)) + 0.28 * np.cumsum(noise) * np.exp(-t) + 0.4 * noise
        elif kind == 'decay':
            z = 0.1 + (0.85 - j * 0.08) * np.exp(-(2 + j * 1.9) * t)
        elif kind == 'tail':
            z = 1 / (1 + t * n) ** 1.08
        elif kind == 'response':
            z = 0.09 + (0.75 - 0.11 * j) * (1 - np.exp(-6 * t)) - 0.2 * t ** 2
        z = np.sort(rng.uniform(0.05, 0.8, n) ** (1.0 + j * 0.4)) * (1.1 - 0.32 * j)
        s = dict(name=label, y=z)
        if kind in ('band', 'intervene', 'fan', 'error'):
            err = 0.07 + 0.025 * np.cos(12 * t) if kind != 'fan' else 0.25 * np.maximum(0, t - 0.46)
            s.update(lower=z - err, upper=z + err)
        d['series'].append(s)
    return d


def plot_lines(ax, d, kind):
    x = np.asarray(d['x'], float)
    series = d['series']
    ax.grid(axis='y', lw=0.42, color=GRID, alpha=0.85)
    for start, end in d.get('spans', []):
        ax.axvspan(start, end, fc=color(0), alpha=0.28, lw=0)
    for k, pos in enumerate(d.get('events', [])):
        ax.axvline(pos, color=INK, ls='--', lw=0.7)
    if kind == 'residual':
        ax.axhline(0, color=INK, lw=0.7)
    if kind == 'fan':
        ax.axvline(d['split'], ls=':', lw=0.8, color=INK)
    for j, s in enumerate(series):
        y = np.asarray(s['y'], float)
        c = color(j)
        if kind == 'sigmoid':
            c = blend(color(0), PAPER, min(0.82, j / len(series)))
        if 'lower' in s:
            ax.fill_between(x, s['lower'], s['upper'], facecolor=c, alpha=0.19, lw=0)
        if kind == 'ensemble':
            ax.plot(x, y, color=blend(c, INK, 0.4), lw=0.55, alpha=0.29)
        elif kind in ('peak', 'peaks', 'error'):
            ax.vlines(x, 0, y, color=c, lw=0.6, alpha=0.8)
            ax.plot(x, y, color=c, label=s['name'], lw=0.9)
        elif kind == 'step':
            ax.step(x, y, where='post', color=c, label=s['name'], lw=1.25)
            if 'censored' in s:
                idx = np.asarray(s['censored'], int)
                ax.plot(x[idx], y[idx], '+', ms=3.2, color=c)
        else:
            ax.plot(x, y, color=c, label=s['name'], lw=0.9 if kind == 'signal' else 1.25, ls='--' if kind == 'windows' and j else '-', marker='o' if kind in ('residual', 'tail') else None, ms=2.4)
    if kind == 'tail':
        for pos in d['marks']:
            ax.axvline(pos, color=color(1), ls=':', lw=0.8)
    if kind == 'ensemble':
        ax.plot(x, np.mean([s['y'] for s in series], axis=0), color=INK, lw=1.4)
    if kind not in ('ensemble', 'sigmoid', 'windows', 'signal') and len(series) > 1:
        legend(ax)
    ax.margins(x=0.015)


def sample_columns(kind, rng, i):
    n = 5 if kind in ('dotbar', 'bars', 'stack', 'hshare') else 10 if kind == 'waterfall' else 15
    count = 2 if kind in ('bars', 'mirror', 'pyramid') else 3
    categories = names(n)
    if kind == 'waterfall' and False:
        return dict(categories=names(14), changes=np.r_[0.14, np.linspace(0.18, 0.42, 11), -0.56, 0.28], total_name='Net')
    if kind == 'waterfall' and False:
        return dict(categories=names(24), series=[dict(name=c, values=rng.normal(0, 0.22, 24) * np.repeat([0.45, 0.19, 0.37, 0.68, 2.5, 1.3], 4)) for c in names(7)])
    if kind == 'waterfall':
        return dict(categories=categories, changes=[9, -2, 3, -5, 2, 1, -1, -2, 0.4, -0.4], total_name='Net')
    if kind == 'rank':
        count = 1
    if kind == 'diverge':
        count = 1
    if kind == 'limitsBar':
        count = 2
    d = dict(categories=categories, series=[])
    for j, label in enumerate(names(count)):
        v = 0.16 + rng.random(n) * 0.57 + j * 0.045
        if kind == 'diverge':
            v -= 0.44
        if kind in ('balance', 'limitsBar') and j == 1:
            v *= -1
        if kind == 'rank':
            v = np.sort(v)[::-1]
        v = np.array([0.31, 0.92, 1.13, 0.94, 0.22]) * [1, 0.38, 0.0][j] * np.array([1, 1, 0 if j == 1 else 1, 0 if j == 1 else 1, 1])
        if kind == 'pyramid':
            v *= np.linspace(0.2, 1, n)
        if kind == 'dotbar':
            d['series'].append(dict(name=label, samples=rng.normal(v[:, None], 0.102, (n, 7))))
        elif d.get('replicates'):
            d['series'].append(dict(name=label, samples=rng.normal(v[:, None], 0.042, (n, 6))))
        else:
            d['series'].append(dict(name=label, values=v))
    if kind == 'stackline':
        d['line'] = dict(name='Target', values=1.35 + 0.34 * np.sin(np.linspace(0, 4, n)))
    return d


def plot_columns(ax, d, kind):
    labels = list(d['categories'])
    x = np.arange(len(labels))
    horiz = kind in ('pyramid', 'mirror', 'rank', 'hshare', 'hstack')
    ax.grid(axis='x' if horiz else 'y', color=GRID, lw=0.42, alpha=0.75)
    if kind == 'waterfall':
        delta = np.asarray(d['changes'], float)
        levels = np.r_[0, np.cumsum(delta)]
        width = 0.74
        if 'yerror' in d:
            scheme = ['#999999', '#ed8434', '#99ca58', '#d90e1b', '#335296', '#e56744', '#718892', '#00a8d4']
            ax.bar(x, delta, bottom=levels[:-1], width=0.83, color=scheme, yerr=d['yerror'], error_kw={'capsize': 2, 'ecolor': INK, 'lw': 0.86})
            ax.hlines(levels[1:-1], x[:-1] + 0.39, x[:-1] + 0.61, color=INK, lw=0.63, ls='--')
            ax.set_xticks(x, labels, rotation=35)
            return
        ax.bar(x, delta, bottom=levels[:-1], width=width, color=[color(0 if a >= 0 else 1) for a in delta], ec=PAPER, lw=0.45)
        ax.hlines(levels[1:], x + 0.5 * width, x + 1 - 0.5 * width, color=INK, lw=0.68, ls='--')
        ax.bar(len(x), levels[-1], width=width, color=INK)
        ax.axhline(0, color=INK, lw=0.65)
        ax.set_xticks(np.arange(len(x) + 1), labels + [d['total_name']])
        return
    series = d['series']
    m = len(series)
    positive = np.zeros(len(x))
    negative = np.zeros(len(x))
    if kind == 'hshare':
        total = np.sum([s['values'] for s in series], axis=0)
    for j, s in enumerate(series):
        c, name = (color(j), s['name'])
        hues = {'N51': ['#131313', '#49387c', '#af1404', '#1e9d9d', '#ffed00', '#75a64c', '#ee9400'], 'N65': ['#fc8153', '#a5eeae', '#a267c4', '#369bd5', '#777777', '#a02cb2', '#dc9edf'], 'N98': ['#f2ac1c', '#59a628', '#b5ce98', '#c1c6c5', '#00a7b9', '#c93c42'], 'N100': ['#159775', '#3eceb9', '#1e7c96', '#fa9020']}
        if ID in hues:
            c = hues[ID][j % len(hues[ID])]
        if kind in ('dotbar', 'bars', 'diverge'):
            pos = x + (j - (m - 1) * 0.5) * 0.81 / m
            kwargs = dict(color=c, label=name, width=0.74 / m, edgecolor=PAPER, linewidth=0.35)
            if kind == 'dotbar' or d.get('replicates'):
                groups = [np.asarray(vals, float) for vals in s['samples']]
                mean = [v.mean() for v in groups]
                sd = [v.std() for v in groups]
                ax.bar(pos, mean, yerr=sd, alpha=0.68, error_kw={'lw': 0.65, 'capsize': 1.7, 'capthick': 0.65, 'ecolor': INK}, **kwargs)
                for a, v in zip(pos, groups):
                    ax.scatter(a + 0.21 / m * np.sin(2.4 * np.arange(len(v))), v, s=6, alpha=0.85, ec=PAPER, lw=0.32, fc=INK, zorder=3)
            else:
                ax.bar(pos, s['values'], **kwargs)
            continue
        values = np.asarray(s['values'], float)
        if kind == 'hshare':
            values = np.divide(values, total, out=np.zeros_like(values), where=total != 0)
        if kind in ('pyramid', 'mirror') and j == 0:
            values = -values
        start = np.where(values >= 0, positive, negative)
        if horiz:
            ax.barh(x, values, left=start, height=0.74, color=c, label=name, edgecolor=PAPER, linewidth=0.33)
        else:
            ax.bar(x, values, bottom=start, width=0.84, color=c, label=name, edgecolor=PAPER, linewidth=0.28)
        positive += np.maximum(values, 0)
        negative += np.minimum(values, 0)
    if 'line' in d:
        trace = d['line']
        ax.plot(x, trace['values'], 'o-', lw=1, ms=2.5, color=INK, label=trace['name'])
    if horiz:
        ax.set_yticks(x, labels)
        ax.invert_yaxis()
        ax.axvline(0, color=INK, lw=0.6)
        if kind in ('pyramid', 'mirror'):
            ax.xaxis.set_major_formatter(lambda z, _: f'{abs(z):g}')
    else:
        step = max(1, len(x) // (4 if small(ax) else 8))
        ax.set_xticks(x[::step], labels[::step])
        ax.axhline(0, color=INK, lw=0.6)
    if m > 1 and d.get('legend', kind in ('bars', 'dotbar', 'stack') and len(PANELS) <= 3):
        legend(ax, columns=min(4, m))


def sample_scatter(kind, rng, i):
    if kind in ('embed', 'features'):
        rng = np.random.default_rng(SEED)
    k = {'cloud': 1, 'embed': 6, 'features': 6, 'fit': 1, 'multiFit': 4, 'agree': 1, 'joint': 2, 'jointbox': 2, 'volcano': 1, 'piescatter': 1}.get(kind, 3)
    n = {'cloud': 650, 'fit': 58, 'bubbles': 12, 'dots': 10, 'volcano': 460, 'piescatter': 13}.get(kind, 70)
    k, n = (1, 730)
    if kind == 'volcano':
        n = 1200
    if kind in ('features', 'embed'):
        n = 265
    d = dict(series=[], xlabel='X', ylabel='Y')
    if kind == 'volcano':
        d.update(cut_x=1, cut_y=1.3, xlabel='Log ratio', ylabel='Score')
    if kind == 'policy':
        d.update(cut_x=0.5, cut_y=0.5)
    for j, label in enumerate(names(k)):
        x = rng.uniform(0, 1, n)
        y = 0.15 + 0.58 * x + 0.11 * j + rng.normal(0, 0.09, n)
        if kind in ('cloud', 'embed', 'features', 'ellipse'):
            a = j * 2 * np.pi / k
            x = rng.normal(0.5 + 0.26 * np.cos(a), 0.092, n)
            y = rng.normal(0.5 + 0.21 * np.sin(a), 0.075, n) + 0.55 * (x - x.mean())
        elif kind == 'volcano':
            x = rng.normal(0, 0.87, n)
            y = 0.46 * x ** 2 + rng.exponential(0.42, n)
        elif kind == 'agree':
            y = x + rng.normal(0, 0.08, n)
        elif kind == 'multiFit':
            y = 0.03 + j * 0.13 + (0.69 - 0.09 * j) * x + rng.normal(0, 0.047, n)
        elif kind == 'quadratic':
            y = 0.05 + 0.18 * j + 0.52 * x * x + rng.normal(0, 0.058, n)
        elif kind in ('bubbles', 'dots', 'policy', 'piescatter'):
            y = rng.uniform(0.08, 0.95, n)
        s = dict(name=label, x=x, y=y)
        if kind == 'bubbles':
            s['area'] = rng.uniform(8, 145, n)
        if kind == 'features':
            s['signal'] = x ** 2 + y ** 2
        if kind == 'piescatter':
            s['shares'] = rng.dirichlet([1, 2, 3], size=n)
        d['series'].append(s)
    return d


def plot_scatter(ax, d, kind):
    if kind in ('joint', 'jointbox'):
        xhist = ax.inset_axes([0, 0.82, 0.8, 0.18])
        yhist = ax.inset_axes([0.82, 0, 0.18, 0.8])
        xhist.set_axis_off()
        yhist.set_axis_off()
        ax.set_axis_off()
        ax = ax.inset_axes([0, 0, 0.8, 0.8])
        ax.spines[['right', 'top']].set_visible(False)
        ax.tick_params(labelsize=5.5)
        if d.get('xlabel'):
            ax.set_xlabel(d['xlabel'], fontsize=6)
        if d.get('ylabel'):
            ax.set_ylabel(d['ylabel'], fontsize=6)
    if kind in ('features', 'embed'):
        ax.set_axis_off()
    if kind == 'features':
        all_x = np.concatenate([s['x'] for s in d['series']])
        all_y = np.concatenate([s['y'] for s in d['series']])
        for j, s in enumerate(d['series']):
            sub = ax.inset_axes([j % 3 / 3, 0.5 if j < 3 else 0, 0.326, 0.49])
            sub.scatter(all_x, all_y, s=0.68, c='#b1cbe5', lw=0)
            sub.scatter(s['x'], s['y'], c=s['signal'], s=1.25, cmap='OrRd', lw=0)
            sub.text(0.02, 0.92, s['name'], transform=sub.transAxes, fontsize=5.4)
            sub.set_axis_off()
        return
    if kind in ('agree', 'policy', 'multiFit', 'dots', 'bubbles'):
        ax.grid(color=GRID, lw=0.4)
    if kind == 'policy':
        ax.axvline(d['cut_x'], ls='--', lw=0.7, color=INK)
        ax.axhline(d['cut_y'], ls='--', lw=0.7, color=INK)
    if kind == 'volcano':
        for val in (-d['cut_x'], d['cut_x']):
            ax.axvline(val, lw=0.6, color=GRID, ls='--')
        ax.axhline(d['cut_y'], lw=0.7, color=INK, ls=':')
    for j, s in enumerate(d['series']):
        x, y = (np.asarray(s['x'], float), np.asarray(s['y'], float))
        c = color(j)
        if kind == 'volcano':
            c = np.where((np.abs(x) >= d['cut_x']) & (y >= d['cut_y']), '#cc1f26', '#222222')
        if kind == 'piescatter':
            for u, v, share in zip(x, y, s['shares']):
                ends = np.r_[0, np.cumsum(share)] * 360 / np.sum(share)
                for k, (a, b) in enumerate(zip(ends, ends[1:])):
                    ax.add_patch(patches.Wedge((u, v), 0.046, a, b, fc=color(k), ec=PAPER, lw=0.25))
            ax.set_aspect('equal', adjustable='datalim')
            ax.autoscale_view()
        else:
            thin = kind in ('cloud', 'embed', 'features', 'volcano') or True
            ax.scatter(x, y, s=s.get('area', 2.6 if thin else 10), color=c, label=s['name'], edgecolors='none' if thin else PAPER, linewidths=0.48, alpha=0.36 if kind == 'cloud' else 0.76)
        if kind in ('fit', 'multiFit', 'quadratic'):
            xx = np.linspace(x.min(), x.max(), 120)
            degree = 2 if kind == 'quadratic' else 1
            coef = np.polyfit(x, y, degree)
            fitted = np.polyval(coef, xx)
            ax.plot(xx, fitted, color=blend(c, INK, 0.32), lw=1.15)
            if kind in ('fit', 'multiFit') and len(x) > 2:
                sd = np.linalg.norm(y - np.polyval(coef, x)) / np.sqrt(len(x) - 2)
                se = sd * np.sqrt(1 / len(x) + (xx - x.mean()) ** 2 / np.sum((x - x.mean()) ** 2))
                ax.fill_between(xx, fitted - 1.96 * se, fitted + 1.96 * se, color=c, alpha=0.15, lw=0)
        if kind == 'ellipse':
            vals, vec = np.linalg.eigh(np.cov(x, y))
            angle = np.degrees(np.arctan2(*vec[:, 1][::-1]))
            ax.add_patch(patches.Ellipse((x.mean(), y.mean()), 4 * np.sqrt(vals[1]), 4 * np.sqrt(vals[0]), angle=angle, ec=c, fc='none', lw=1))
        if kind == 'joint':
            xhist.hist(x, bins=18, color=c, alpha=0.52)
            yhist.hist(y, bins=18, color=c, alpha=0.52, orientation='horizontal')
        if kind == 'jointbox':
            kw = dict(positions=[j + 1], widths=0.5, patch_artist=True, boxprops={'facecolor': blend(c), 'edgecolor': INK}, medianprops={'color': INK})
            xhist.boxplot(x, orientation='horizontal', **kw)
            yhist.boxplot(y, **kw)
    if kind in ('joint', 'jointbox'):
        xhist.set_xlim(ax.get_xlim())
        yhist.set_ylim(ax.get_ylim())
    if kind == 'agree':
        x0, x1 = ax.get_xlim()
        y0, y1 = ax.get_ylim()
        limits = [min(x0, y0), max(x1, y1)]
        ax.plot(limits, limits, ls='--', color=INK, lw=0.75)
        ax.set(xlim=limits, ylim=limits)
    if kind in ('multiFit', 'dots', 'bubbles', 'policy') and len(PANELS) < 4:
        legend(ax)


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
    'fit': (sample_scatter, plot_scatter),
    'stack': (sample_columns, plot_columns),
    'step': (sample_lines, plot_lines),
}


if __name__ == "__main__":
    main()
