"""N165 · 农产品产值与实物量的构成
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10775-2/figures/3

python N165.py --data data.json --out figures --format svg pdf png
python N165.py --write-example copy.json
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
ID = 'N165'
SEED = 165
PALETTE = ['#1589a2', '#481d51', '#c4ddf4', '#ffbc74', '#e76c42']
SIZE = (8.2, 6.39)
PANELS = [
    ('a', 'products', (0.1, 0.566, 0.873, 0.408)),
    ('b', 'mixShares', (0.1, 0.075, 0.873, 0.365)),
]
MARKS = [[0.014, 0.992], [0.014, 0.471]]
DESIGN = {'font': 8.1}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def scale(diverging=False, dark=False):
    stops = [INK, color(1), color(0), "#ffd677", PAPER] if dark else (
        [color(0), "#f6f7f6", color(1)] if diverging else ["#f6f8f9", blend(color(0)), color(0), blend(color(0), INK, .65)])
    return colors.LinearSegmentedColormap.from_list("local", stops)


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def legend(ax, columns=2):
    if small(ax):
        return
    handles, labels = ax.get_legend_handles_labels()
    if handles and len(handles) <= 6:
        ax.legend(loc="best", ncol=columns, fontsize=5.8, handlelength=1.3,
                  borderaxespad=.3, labelspacing=.3, columnspacing=.8, handletextpad=.45)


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



def sample_outputs(rng):
    items = ['AGR', 'CRP', 'LSP', 'RUM', 'NRM', 'DRY', 'SGC', 'OSD', 'CER', 'VFN']
    levels = ['Base', 'Plan A', 'Plan B']
    x = [[4.3, 5.92, 4.28], [2.76, 3.84, 3.41], [1.42, 2.07, 0.84], [0.38, 0.62, 0.14], [0.84, 1.13, 0.56], [0.48, 0.57, 0.4], [0.13, 0.17, 0.09], [0.19, 0.24, 0.2], [0.96, 1.26, 0.69], [1.72, 2.19, 2.64]]
    size = [[0.05, 0.06, 0.05], [0.06, 0.07, 0.06], [0.04, 0.05, 0.04], [0.08, 0.09, 0.04], [0.13, 0.14, 0.08], [0.055, 0.08, 0.05], [0.017, 0.021, 0.016], [0.03, 0.029, 0.025], [0.14, 0.16, 0.14], [0.39, 0.32, 0.47]]
    totals = [11.8, 16.2, 12.6]
    layers = [['Fresh', 'Crop', 'Dairy', 'Feed', 'Other'], ['Food', 'Export', 'Loss']]
    fragment = [1, 1, 3, 4, 3, 2, 4, 4, 1, 0]
    size = np.asarray(size, dtype=float)
    size /= size.sum(axis=0)
    shares = rng.dirichlet([13, 6, 5], len(levels))
    parts = [dict(title='Sector', layers=layers[0], assignment=[layers[0][k] for k in fragment]), dict(title='Use', layers=layers[1], values=shares * np.asarray(totals)[:, None])]
    return dict(a=dict(categories=items, positions=x, size=size, levels=levels, split=3, xlabel='Unit value (index)', size_key='Volume share', section='Sector'), b=dict(groups=levels, parts=parts, totals=totals, sector_source='a', ylabel='Production (index)', same_total=True))


def draw_products(ax,d,i):
    """每一行的气泡共用面积键，两块横坐标按各自数据求界。"""
    x=np.asarray(d["positions"],float);s=np.asarray(d["size"],float)
    keys=d["categories"];levels=d["levels"]
    if (x.shape!=(len(keys),len(levels)) or s.shape!=x.shape or not len(levels) or not len(keys)
        or not np.isfinite(x).all() or not np.isfinite(s).all() or np.min(x)<0 or np.min(s)<0 or np.max(s)>1):
        raise ValueError("位置须为非负有限数，面积须为 0 至 1 的比例，矩阵按类别和情景排列")
    k=d.get("split",0)
    if type(k)!=int or k<0 or k>=len(keys):raise ValueError("split 为第一段的行数，0 代表不分段，末段至少留一行")
    ax.set_axis_off()
    height=.80*k/len(keys) if k else 0
    colors3=["#909090","#fa3333","#2322ed"]
    scale=float(d.get("area_factor",680))
    if not np.isfinite(scale) or scale<=0:raise ValueError("面积系数为正")
    segments=[(0,k,1-height,height),(k,len(keys),0,.8-height)] if k else [(0,len(keys),0,1)]
    for start,end,y,h in segments:
        sub=ax.inset_axes([0,y,1,h])
        sub.spines[["top","right"]].set_visible(False)
        sub.spines[["left","bottom"]].set(color="#555555",linewidth=.63)
        sub.set_yticks(np.arange(end-start),keys[start:end],fontsize=7.6)
        sub.set_ylim(end-start-(.338 if end==len(keys) else .48),-.56)
        sub.tick_params(length=2.8,width=.52,pad=2,labelsize=7.6)
        sub.xaxis.set_major_locator(MaxNLocator(6))
        extent=max(.001,float(np.max(x[start:end])))
        if end==len(keys):
            need=min(end-start,max(1,int(np.ceil((end-start)*.63))))
            extent=max(extent,float(np.max(x[start:start+need]))/.67)
        sub.set_xlim(0,extent*1.055)
        sub.set_xlabel(d["xlabel"],fontsize=8.1,labelpad=1.4)
        if end==len(keys):sub.set_ylabel(d.get("section",""),fontsize=8.1,labelpad=3.2)
        for r in range(start,end):
            for j in np.argsort(-s[r]):
                sub.scatter(x[r,j],r-start,s=scale*s[r,j],c=colors3[j%3],lw=.43,ec=INK,alpha=.88,clip_on=False)
    for xx,title in [(.714,"Scenario"),(.89,d["size_key"])]:
        sub.text(xx,.961,title,fontsize=7.6,va="top",ha="center",transform=sub.transAxes)
    for j,name in enumerate(levels):
        yp=.806-.114*j
        sub.add_patch(patches.Rectangle((.671,yp-.019),.031,.044,color=colors3[j%3],transform=sub.transAxes,lw=0))
        sub.text(.714,yp,name,fontsize=7.2,va="center",transform=sub.transAxes)
    for share,y in zip([.05,.15,.4],[.78,.627,.429]):
        sub.scatter(.881,y,s=scale*share,fc="white",ec=INK,transform=sub.transAxes,lw=.57)
        sub.text(.923,y,f"{share:.0%}",va="center",fontsize=7.3,transform=sub.transAxes)


def draw_mixShares(ax,d,i):
    """两套分类可以具有不同层数。对同一总量作两种拆分时检查逐对合计。"""
    groups=d["groups"]
    if "parts" in d:
        parts=[dict(p) for p in d["parts"]]
        if "sector_data" in d:
            data=d["sector_data"]
            v=np.asarray(data["size"],float)
            part=parts[0];layers=part["layers"];assignment=part["assignment"]
            totals=np.asarray(d["totals"],float)
            if len(assignment)!=len(v) or len(set(layers))!=len(layers) or set(assignment)!=set(layers):
                raise ValueError("每一行须明确归属一项，每个类别至少有一行")
            if groups!=data["levels"] or v.shape!=(len(assignment),len(groups)) or totals.shape!=(len(groups),):
                raise ValueError("两幅图的情景及总量未按同一顺序给出")
            if not np.allclose(v.sum(axis=0),1,rtol=1e-8,atol=1e-10):
                raise ValueError("每个情景的产品份额相加须为 1")
            if "values" in part:raise ValueError("已从气泡计算构成，请勿再次输入第一组柱高")
            part["values"]=np.column_stack([v[np.asarray(assignment)==name].sum(axis=0) for name in layers])*totals[:,None]
    else:
        a=np.asarray(d["values"],float)
        parts=[dict(title=name,layers=d["layers"],values=a[:,j]) for j,name in enumerate(d["methods"])]
    if len(parts)!=2 or not groups:raise ValueError("每组应有两种构成，至少一组")
    totals=[]
    for part in parts:
        v=np.asarray(part["values"],float)
        if (v.shape!=(len(groups),len(part["layers"])) or not v.size or not np.isfinite(v).all()
                or np.min(v)<0 or np.min(v.sum(axis=1))<=0):raise ValueError("各项须非负，每个情景的合计须为正")
        totals.append(v.sum(axis=1))
    if d.get("same_total") and not np.allclose(*totals,rtol=1e-8,atol=1e-10):
        raise ValueError("两种拆分的总量不同，请核对数量与单位")
    tones=[["#36304c","#2b9e8c","#f5ce79","#ff9d41","#e96244"],["#217f92","#002637","#b6d9f8"]]
    peak=float(np.max(totals))
    top=max(peak*1.044,max(totals[j][k] for k in (0,-1) for j in [0,1])*1.38)
    ax.set_ylim(0,top)
    ax.set_xlim(-.534,len(groups)-.466)
    for j,part in enumerate(parts):
        vals=np.asarray(part["values"])
        xpos=np.arange(len(groups))+(j-.5)*.429
        base=np.zeros(len(groups));handles=[]
        for k,name in enumerate(part["layers"]):
            tone=tones[j][k%len(tones[j])]
            bar=ax.bar(xpos,vals[:,k],.397,bottom=base,fc=tone,ec="#383838",lw=.46,label=name)
            handles.append(bar[0])
            for x,b,height,t in zip(xpos,base,vals[:,k],totals[j]):
                if height>top*.067:
                    fg="white" if sum(c*w for c,w in zip(colors.to_rgb(tone),(.299,.587,.114)))<.53 else "#131313"
                    ax.text(x,b+height/2,f"{height/t:.0%}",ha="center",va="center",color=fg,fontsize=7.5)
            base+=vals[:,k]
        legend=ax.legend(handles,part["layers"],title=part["title"],title_fontsize=7.5,fontsize=6.9,
                  handletextpad=.45,handlelength=.95,columnspacing=1.06,labelspacing=.24,frameon=False,
                  bbox_to_anchor=(.018 if not j else .987,1.0),loc="upper left" if not j else "upper right",
                  ncol=3,borderaxespad=.0)
        if j==0:ax.add_artist(legend)
    ax.set_xticks(np.arange(len(groups)),groups,fontsize=8.1)
    ax.set_ylabel(d["ylabel"],fontsize=8.4)
    ax.yaxis.set_major_locator(MaxNLocator(6))
    ax.spines[["left","bottom"]].set(color="#555555",linewidth=.63)
    ax.tick_params(width=.52,length=3)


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
    if source:=d.get("sector_source"):d["sector_data"]=spec[source]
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


DRAW = {
    'mixShares': draw_mixShares,
    'products': draw_products,
}
EXAMPLE = sample_outputs
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
