"""N277 · 溶剂化结构的二维信号与谱线
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-74015-x/figures/4

python N277.py --write-example demo.json
python N277.py --data demo.json --out result --format svg pdf png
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
ID = 'N277'
SEED = 277
PALETTE = ['#ff1414', '#1313ff', '#e70eff', '#0aa8ac', '#151515']
SIZE = (11.88, 9.34)
PANELS = [
    ('a', 'radialPeaks', (0.059, 0.747, 0.222, 0.212)),
    ('b', 'radialPeaks', (0.399, 0.747, 0.222, 0.212)),
    ('c', 'radialPeaks', (0.74, 0.747, 0.222, 0.212)),
    ('d', 'radialPeaks', (0.059, 0.419, 0.222, 0.212)),
    ('e', 'radialPeaks', (0.399, 0.419, 0.222, 0.212)),
    ('f', 'diffusionRate', (0.74, 0.419, 0.222, 0.212)),
    ('g', 'spectraGroup', (0.059, 0.094, 0.222, 0.207)),
    ('h', 'spectraGroup', (0.399, 0.094, 0.222, 0.207)),
    ('i', 'shiftLevels', (0.74, 0.094, 0.222, 0.207)),
]
MARKS = [[0.006, 0.993], [0.342, 0.993], [0.685, 0.993], [0.006, 0.667], [0.342, 0.667], [0.685, 0.667], [0.006, 0.331], [0.342, 0.331], [0.685, 0.331]]
DESIGN = {'letter': 14.4, 'font': 8.82}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def density(values, xs):
    y = np.asarray(values, float)
    spread = np.std(y)
    h = max(spread * len(y) ** (-.2), np.ptp(xs) / 100, 1e-9)
    counts, edges = np.histogram(y, bins=min(len(y), 250), density=False)
    centres = (edges[:-1] + edges[1:]) / 2
    return np.exp(-.5 * ((xs[:, None] - centres) / h) ** 2) @ counts / (len(y) * h * np.sqrt(2*np.pi))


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


def sample_coordination(rng):
    labels = ['1 m', '5 m', '15 m', '30 m', 'Mix']
    doc = {}
    for i, key in enumerate('abcde'):
        x = np.linspace(0.021, 0.987, 371)
        g = []
        density = np.array([6.1, 7.5]) + 0.12 * i
        for j in range(2):
            p = (0.215 if j == 0 else 0.243) + 0.002 * i
            peak = 21 + i if not j else 36 - 5 * i
            field = peak * np.exp(-((x - p) / (0.012 + j * 0.003)) ** 2) + np.exp(-((x - 0.414 - 0.07 * j) / 0.043) ** 2) * (1.32 + 2.36 * j) + np.maximum(0, (x - 0.32) * 6).clip(max=1)
            g.append(field)
        n = 539 + i * 137
        doc[key] = dict(x=x, g=g, density=density, sites=rng.random((n, 3)), groups=rng.choice(3, n, p=[0.5, 0.43 - 0.065 * i, 0.07 + 0.065 * i]), cutoff=0.342, title=labels[i], names=['A–B', 'A–C'], xlabel='Radius (nm)', ylabel='g(r)   (a.u.)', second='Coordination number')
    doc['f'] = dict(y=[4.6e-05, 1.21e-05, 5.86e-08, 2.73e-08, 7.54e-09], keys=labels, xlabel='Sample', ylabel='Diffusion coefficient (cm²/s)')
    for j, key in enumerate('gh'):
        x = np.linspace(0, 1, 264)
        waves = []
        for k in range(5):
            if j:
                ser = (1.5 - k * 0.147) * np.exp(-((x - 0.653 + k * 0.011) / 0.086) ** 2) + 0.17 * np.sin(12 * x)
            else:
                ser = (4 - k * 0.77) * np.exp(-((x - 0.217) / 0.113) ** 2) + (3.84 - k * 0.784) * np.exp(-((x - 0.429) / 0.116) ** 2) + 1.51 * np.exp(-((x - 0.571) / 0.341) ** 2)
            waves.append(ser + rng.normal(0, 0.018, len(ser)))
        doc[key] = dict(x=[150, 2370][j] + x * [371, 1750][j], curves=waves, offset=1.221 if j else 0.866, keys=labels[::-1], peaks=[0.231, 0.423] if not j else [0.651], notes=['Band A', 'Band B'] if not j else ['Peak shift'], xlabel='Raman shift (cm⁻¹)', ylabel='Intensity (a.u.)')
    doc['i'] = dict(values=[-0.74, -0.61, -0.56, -0.52, -0.41], keys=labels, ref=0, heading='Energy levels', xlabel='Sample')
    return doc


def draw_radialPeaks(ax,d,i):
    x=vector(d["x"])
    if x[0]<0 or min(np.diff(x))<=0:raise ValueError("半径应非负递增")
    b=ax.twinx();b.spines[:].set_visible(False)
    far=0
    for j,raw in enumerate(d["g"]):
        y=vector(raw)
        if np.min(y)<0 or d["density"][j]<0:raise ValueError("密度或径向输入不能为负")
        a=4*np.pi*d["density"][j]*x*x*y
        out=np.r_[0,np.cumsum(np.diff(x)*(a[1:]+a[:-1])*.5)]
        ax.plot(x,y,color=color(j),label=d["names"][j],lw=1.05)
        b.plot(x,out,":",lw=1.11,c=color(j))
        k=np.searchsorted(x,d["cutoff"])
        if k==len(x):raise ValueError("截止半径超界")
        far=max(far,max(out))
        ax.text(np.clip(x[k]+.007*x.max(),x[0],.78*x.max()),(.612-.197*j)*1.23*np.max(d["g"]),"%.2f"%out[k],color=color(j),fontsize=7.63,bbox=dict(fc=PAPER,ec="none",alpha=.8,pad=.12))
    b.tick_params(labelsize=7.59,pad=1.49);b.set_ylabel(d["second"],fontsize=8.37,labelpad=1.67)
    b.set_ylim(0,d.get("limit",far*1.063));b.yaxis.set_major_locator(MaxNLocator(4))
    ax.set(xlim=(0,x.max()),ylim=(0,1.23*np.max(d["g"])))
    ax.spines[:].set_visible(True);axis_names(ax,dict(d,title=""),8.88)
    ax.text(.035,.931,d["title"],fontsize=8.24,transform=ax.transAxes)
    ax.legend(loc="upper center",bbox_to_anchor=(.673,.992),fontsize=7.22,labelspacing=.143,borderaxespad=.116,handlelength=1.55)
    q=ax.inset_axes([.496,.204,.461,.514]);schematic(q)
    def project(arr):
        x,y,z=np.asarray(arr).T
        return np.c_[.049+.732*x+.163*y,.032+.691*z+.233*y]
    v=np.array([[j&1,(j>>1)&1,j>>2] for j in range(8)])
    for k in range(8):
        for h in [1,2,4]:
            if k&h:q.plot(*project(v[[k,k-h]]).T,c="#9a9a9a",ls=":",lw=.621)
    q.scatter(*project(d["sites"]).T,c=[["#747474","#ef1e2d","#15927c"][k] for k in d["groups"]],s=1.221,lw=0,alpha=.895)


def draw_diffusionRate(ax,d,i):
    v=vector(d["y"])
    if np.min(v)<=0:raise ValueError("对数纵轴请传正值")
    ax.semilogy(np.arange(len(v)),v,":o",color=color(0),ms=3.53,lw=1.31)
    ax.set_xticks(np.arange(len(v)),d["keys"]);ax.margins(.097,.17)
    ax.spines[:].set_visible(True);axis_names(ax,d,9.03)


def draw_spectraGroup(ax,d,i):
    x=vector(d["x"])
    for j,s in enumerate(d["curves"]):
        y=vector(s)+d["offset"]*(len(d["curves"])-1-j)
        ax.plot(x,y,c=color(j),lw=1.07,label=d["keys"][j])
    ax.spines[:].set_visible(True);ax.set_yticks([])
    ax.margins(.014,.246);axis_names(ax,d,9.44)
    for j,frac in enumerate(d["peaks"]):
        u=x[0]+(x[-1]-x[0])*frac
        ax.axvline(u,ymin=.061,ymax=.844,ls=":",lw=.704,color=INK)
        ax.text(frac,.883-.029*j,d["notes"][j],color=color(3 if i==6 and not j else 0 if i==6 else 4),transform=ax.transAxes,
                fontsize=7.47,ha="center")
    ax.legend(loc="upper right" if d["peaks"][0]<.51 else "upper left",fontsize=6.61,labelspacing=.041,handletextpad=.28,borderaxespad=.142)


def draw_shiftLevels(ax,d,i):
    y=vector(d["values"]);top=d["ref"]
    ax.set_xlim(-.55,len(y)-.45);ax.set_ylim(*tight_limits([top,*y],.236))
    gap=np.ptp([top,*y])
    ax.axhline(top,lw=1.152,color=color(0),ls=":")
    ax.text(.5,.941,d["heading"],ha="center",transform=ax.transAxes,fontsize=8.65)
    for j,v in enumerate(y):
        ax.add_patch(patches.Rectangle((j-.332,v-.036*gap),.665,.072*gap,
            ec=INK,lw=.639,fc=blend("#009be4",PAPER,.91-.82*j/(len(y)-1 or 1))))
    for k,t in [(0,2),(-1,1)]:
        u=k%len(y)
        ax.annotate("",(u,y[k]+.044*gap),xytext=(u,top),arrowprops=dict(arrowstyle="<->",color=color(t),lw=1.13))
        ax.text(u+.117 if not k else u-.111,(top+y[k])/2,"Δ %.2f"%(top-y[k]),ha="left" if k==0 else "right",fontsize=8.12,color=color(t))
    ax.set_xticks(range(len(y)),d["keys"]);ax.set_yticks([]);ax.set_xlabel(d["xlabel"],fontsize=9.12)
    ax.spines[:].set_visible(True)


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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


DRAW = {
    'diffusionRate': draw_diffusionRate,
    'radialPeaks': draw_radialPeaks,
    'shiftLevels': draw_shiftLevels,
    'spectraGroup': draw_spectraGroup,
}
EXAMPLE = sample_coordination
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
