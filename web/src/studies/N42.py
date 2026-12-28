"""N42 · 分层预报评分与校准诊断
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-024-08252-9/figures/3

python N42.py --write-example demo.json
python N42.py --data demo.json --out result --format svg pdf png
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
ID = 'N42'
SEED = 42
PALETTE = ['#D7D7FF', '#0000FF', '#9595FF', '#5656FF']
SIZE = (10.14, 9.11)
PANELS = [
    ('a', 'heatAndCost', (0.075, 0.082, 0.891, 0.892)),
]
MARKS = [[]]
DESIGN = {'font': 7.72}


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


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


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


def noise_field(rng,lon,lat,scale):
    a,b=np.deg2rad(np.meshgrid(lon,lat))
    z=np.zeros_like(a)
    for k in range(12):
        z+=np.sin(a*rng.integers(1,11)*scale+rng.uniform(-3,3))*np.cos(b*rng.integers(1,12)*scale+rng.uniform(-3,3))
    return z/(np.std(z)+1.e-12)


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


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


def sample_skillMap(rng):
    n = 20
    labels = {'N42': ['Surface', 'Temperature', 'Wind U', 'Geopotential', 'Wind V', 'Humidity'], 'N211': ['CO', 'NO', 'NO₂', 'SO₂', 'O₃'], 'N214': ['U', 'V', 'T', 'Q', 'Z']}[ID]
    grids = []
    t = np.linspace(0, 1, n)
    for j, title in enumerate(labels):
        m = 4 if ID == 'N42' and (not j) else 12
        a = rng.normal(0, 0.028, (m, n)) - 0.142 - 0.44 * np.exp(-t * 4.19) * (1.68 if not j else 0.744)
        if j:
            a += np.linspace(0.5, -0.14, m)[:, None] * np.exp(-t * 7)
        if ID == 'N214':
            a[:, 0] += 0.58
        if ID == 'N211':
            a += 0.19 * np.cos(np.arange(m)[:, None] * 0.63 + j)
            a[:, 0] += 0.91 * (np.sin(np.arange(m) * 0.4 + j) > 0.04)
        if ID == 'N42' and j:
            a += 0.45 * np.cos(t * 1.33) * np.exp(-t * 7.77) * np.linspace(0.6, -0.55, m)[:, None]
        grids.append(dict(field=a, title=title, aggregate=np.mean(a, axis=0)))
    if ID == 'N42':
        runs = [1 + (0.52 * rng.random() - 0.33) * np.exp(-t * 4) + rng.normal(0, 0.016, n) for j in range(5)]
        costs = []
        for k in range(2):
            x = np.geomspace(0.001, 0.99, 121)
            costs.append(dict(x=x, values=[np.maximum(0, 0.934 - 0.216 * (j // 2) - 0.057 * (j % 2) - 1.076 * x ** (0.19 + 0.1 * k)) for j in range(6)], title=['Temperature', 'Wind speed'][k]))
        return dict(a=dict(grids=grids, x=t * 10, lines=runs, titles=['Z500', 'T850', 'MSL', 'U10', 'V10'], costs=costs))
    world = ID == 'N211'
    lon = np.linspace(-180, 180, 78) if world else np.linspace(100, 138, 62)
    lat = np.linspace(-68, 82, 39) if world else np.linspace(4, 32, 47)
    cases = []
    for j in range(2 if world else 4):
        a, b = np.meshgrid(lon, lat)
        if world:
            v = 0.31 + 0.206 * noise_field(rng, lon, lat, 1.86)
            for u, w, s, h in [(117, 33, 17, 6.6), (78, 23, 12, 4.4), (12, 48, 23, 2.06), (-84, 38, 17, 2.94), (93, 55, 28, 1.76), (64, 7, 51, 1.09)]:
                v += h * np.exp(-((a - u + 4 * j) ** 2 + 2 * (b - w) ** 2) / (s * s)) * (1 + 0.14 * noise_field(rng, lon, lat, 1.92))
        else:
            u = a - 124 + j * 2.26
            w = b - 18 - j * 0.97
            r = np.hypot(u, w)
            v = 11 + 7 * np.cos(np.arctan2(w, u) * 2 + r * 0.23) + 20 * np.exp(-((r - 2.69) / 2.83) ** 2)
        cases.append([v + noise_field(rng, lon, lat, 1.12 if world else 3.41) * (0.184 if world else 0.84) for k in range(3 if world else 2)])
    raw = np.transpose(cases, (1, 0, 2, 3))
    if world:
        return dict(a=dict(cases=raw, lon=lon, lat=lat, grids=grids, labels=['Model A', 'Model B', 'Observations'], times=['Date 1', 'Date 2'], comparison=rng.normal(-0.16, 0.137, 51), x=t * 5))
    x = np.arange(1, 11)
    return dict(a=dict(cases=raw, lon=lon, lat=lat, grids=grids, labels=['Model A', 'Model B'], x=x, times=['00 UTC', '06 UTC', '12 UTC', '18 UTC'], trend=[1.81 + 1.11 * t + 0.062 * j + rng.normal(0, 0.018, n) for j in range(2)], peak=[17 + (0.64 + j * 0.27) * x + 3 * np.sin(x * 0.868) + rng.normal(0, 0.74, len(x)) for j in range(6)]))


def forecast_tile(ax,g,tick=True,labels=True,limit=.85):
    a=np.asarray(g["field"])
    cm=colors.LinearSegmentedColormap.from_list("difference",["#1614bc","#aba9d4","#f5f4fb","#ff7f7a","#be1414"])
    art=ax.pcolormesh(a,vmin=-limit,vmax=limit,cmap=cm)
    ax.set_title(g["title"],fontsize=6.83,pad=2.1)
    ax.set_yticks(np.linspace(.5,len(a)-.5,4) if labels else [],np.linspace(1,len(a),4,dtype=int) if labels else [])
    x=np.unique(np.linspace(0,a.shape[1]-1,4,dtype=int))
    ax.set_xticks(x+.5 if tick else [],x+1 if tick else [])
    ax.tick_params(labelsize=5.78,pad=1.12,length=1.15)
    ax.spines[:].set_linewidth(.38);ax.invert_yaxis()
    return art


def draw_heatAndCost(ax,d,i):
    schematic(ax)
    for j,g in enumerate(d["grids"]):
        q=ax.inset_axes([.044+.467*(j%2),.862-.172*(j//2),.412,.128])
        art=forecast_tile(q,g,j>=4)
        if j>=4:q.set_xlabel("Lead time (steps)",fontsize=7.24,labelpad=1.62)
        if not j:q.set_yticks(np.arange(4)+.5,["Temp","MSLP","U10","V10"])
    inset_bar(ax,art,[.954,.52,.018,.474],6.86,"vertical").ax.invert_yaxis()
    for j,y in enumerate(d["lines"]):
        q=subpanel(ax,[.023+j*.195,.316,.159,.104],6.06)
        q.plot(d["x"],y,lw=.95,c="#0c18ec");q.axhline(1,c=INK,lw=.71,ls=":")
        q.set_xlabel("Time (d)",fontsize=6.76,labelpad=1.41);q.set_ylim(.51,1.37)
        q.set_title(d["titles"][j],fontsize=7.34,pad=1.27)
        if not j:q.set_ylabel("Ratio",fontsize=7.37,labelpad=1.31)
    for j,m in enumerate(d["costs"]):
        q=subpanel(ax,[.046+.479*j,.032,.399,.179],6.94)
        for k,v in enumerate(m["values"]):
            q.semilogx(m["x"],v,lw=.99,c=[color(1),INK][k%2],ls=["-","--",":"][k//2],label=f"{k+1} days" if k%2==0 else None)
        q.set_title(m["title"],fontsize=7.55,pad=2.78)
        q.set_xlabel("Cost / loss ratio",fontsize=7.28,labelpad=1.41)
        q.set_ylabel("Value",fontsize=7.28);q.legend(fontsize=6.81,loc="upper right")
    ax.legend([Line2D([],[],c=c,lw=1.36) for c in [INK,color(1)]],["Baseline","Candidate"],
             ncols=2,loc="upper center",bbox_to_anchor=(.51,-.03),fontsize=7.24)
    for x,y,c in [(0,.997,"a"),(0,.442,"b"),(0,.214,"g"),(.483,.214,"h")]:ax.text(x,y,c,weight="bold",fontsize=9.93)


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'heatAndCost': draw_heatAndCost,
}
EXAMPLE = sample_skillMap
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
