"""N53 · 退化轨迹与预测一致性矩阵
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-66819-0/figures/3

python N53.py --write-example demo.json
python N53.py --data demo.json --out result --format svg pdf png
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
ID = 'N53'
SEED = 53
PALETTE = ['#8A93DB', '#69609D', '#ECA42A', '#59C784']
SIZE = (8.66, 10.87)
PANELS = [
    ('a', 'lifeTest', (0.096, 0.064, 0.816, 0.905)),
]
MARKS = [[]]
DESIGN = {'font': 7.58}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


def sample_degradation(rng):
    x = np.arange(0, 864, 4)
    t = x / max(x)
    traces = []
    for k in range(6):
        v = 1 - 0.046 * t - 0.21 * t ** (5 + k * 0.43) + 0.087 * np.exp(-((t - 0.861) / 0.145) ** 2) * (k / 6)
        traces.append(v + rng.normal(0, 0.0026, len(x)))
    return dict(a=dict(x=x, traces=traces, ref=1 - 0.043 * t - 0.18 * t ** 5, levels=np.arange(5, 31, 5), unit='State of health', xlabel='Cycle'))


def draw_lifeTest(ax,d,i):
    schematic(ax);x=vector(d["x"]);v=np.asarray(d["traces"]);truth=vector(d["ref"]);p=vector(d["levels"])
    if v.shape!=(6,len(x)) or len(p)!=6 or len(x)!=len(truth):raise ValueError("本图需要六组同周期的预测和一条共同基准")
    if np.any(np.diff(x)<=0):raise ValueError("周期需要严格递增")
    cm=colors.LinearSegmentedColormap.from_list("age",["#3b0052","#423984","#248c8c","#5fc764","#efe842"])
    norm=colors.Normalize(p.min(),p.max())
    from matplotlib.cm import ScalarMappable
    for j in range(4):
        q=subpanel(ax,[.082+j%2*.518,.812-.26*(j//2),.302,.179],7.05,True)
        if j<2:
            for k,line in enumerate(v):
                if not j:y=line
                else:
                    window=int(d.get("window",17))
                    if window<3 or window%2!=1 or window>=len(x):raise ValueError("平滑窗口需要大于二、为奇数且小于序列长度")
                    weights=np.hanning(window)
                    smooth=np.convolve(np.pad(line-truth,window//2,mode="reflect"),weights/weights.sum(),"valid")
                    y=np.gradient(smooth,x)*1000
                q.plot(x,y,c=cm(norm(p[k])),lw=1.068)
            q.plot(x,truth if not j else np.zeros_like(x),c="#ffa620",ls="--",lw=1.46,label="Reference")
            q.legend(fontsize=6.95,loc="lower left" if not j else "upper left")
            q.set_ylabel(d["unit"] if not j else "Smoothed slope (× 1000)",fontsize=7.96)
            q.set_xlabel(d["xlabel"],fontsize=7.97,labelpad=1.68)
        elif j==2:
            err=np.mean(abs(v-truth),axis=1)
            q.bar(p,err,width=.516*np.min(np.diff(np.sort(p))),fc=color(0),ec="none")
            a=q.inset_axes([0,0,1,1]);a.patch.set_visible(False);a.spines[:].set_visible(False);a.set_xticks([])
            a.set_xlim(q.get_xlim());a.yaxis.tick_right();a.yaxis.set_label_position("right")
            a.scatter(p,np.max(abs(v-truth),axis=1),s=9.3,c="#e4312b");a.tick_params(colors="#ce241b",labelsize=6.04,pad=1.22,length=1.43)
            a.set_ylabel("Peak error",color="#ce241b",labelpad=1.51,fontsize=7.23)
            q.set_ylabel("MAE",fontsize=8.08);q.set_xlabel("Level",fontsize=7.78,labelpad=1.08)
        else:
            q.barh(p,np.mean(v-truth,axis=1),color=cm(norm(p)),height=np.min(abs(np.diff(p)))*.85)
            q.axvline(0,lw=.73,c=INK,ls="--");q.set_xlabel("Mean signed error",fontsize=7.49)
            q.set_yticks(p)
        if j!=2:
            bar=inset_bar(q,ScalarMappable(norm,cm),[1.066,.007,.033,.984],6.39,"vertical",p)
            bar.ax.set_ylabel("Level",fontsize=7.18,labelpad=1.22)
        q.text(.5,-.35,"("+chr(97+j)+")",ha="center",transform=q.transAxes,fontsize=8.52)
    for j,line in enumerate(v):
        q=subpanel(ax,[.018+j%3*.356,.277-.255*(j//3),.226,.164],6.26,True,3)
        lim=tight_limits(np.r_[truth,line])
        art=q.scatter(truth,line,c=x,cmap=cm,s=5.26,lw=0)
        q.plot(lim,lim,ls="--",lw=1.09,c="#e9a63a")
        q.set_xlim(lim);q.set_ylim(lim)
        q.set_ylabel("Estimate",fontsize=7.38,labelpad=1.1);q.set_xlabel("Observation",fontsize=7.71,labelpad=1.26)
        q.text(.51,-.359,"("+chr(101+j)+")",ha="center",transform=q.transAxes,fontsize=8.79)
        inset_bar(q,art,[1.064,.006,.039,.983],5.87,"vertical")


DRAW = {
    'lifeTest': draw_lifeTest,
}
EXAMPLE = sample_degradation
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
