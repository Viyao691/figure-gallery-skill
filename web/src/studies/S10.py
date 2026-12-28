"""S10 · 城市树木排放的来源与日周期
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13488892/figure/F1/

python S10.py --write-example demo.json
python S10.py --data demo.json --out result --format svg pdf png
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
ID = 'S10'
SEED = 1010
PALETTE = ['#00a285', '#e84932', '#855995', '#49bada', '#799c77', '#fd8583', '#7c8fb4', '#8c778f', '#225c8b', '#ed861a', '#b3bdbc', '#161611']
SIZE = (11.16, 7.48)
PANELS = [
    ('a', 'sliceCallouts', (0.034, 0.56, 0.257, 0.359)),
    ('b', 'sliceCallouts', (0.382, 0.56, 0.254, 0.359)),
    ('c', 'dailyParts', (0.779, 0.589, 0.196, 0.282)),
    ('d', 'sourcePie', (0.028, 0.046, 0.269, 0.351)),
    ('e', 'sourcePie', (0.373, 0.046, 0.273, 0.351)),
    ('f', 'sourceKey', (0.733, 0.093, 0.246, 0.225)),
]
MARKS = [[0.006, 0.934], [0.349, 0.934], [0.683, 0.934], [0.006, 0.416], [0.35, 0.416], []]
DESIGN = {'letter': 14, 'font': 9.51}


def color(i):
    return PALETTE[i % len(PALETTE)]


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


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


def plate_rect(ax,box,label="",fc=PAPER,ec=INK,fs=8.23,lw=.71,r=.0,tc=INK,bold=False,z=2,rotation=0,pattern="-"):
    x,y,w,h=box
    style=dict(fc=fc,ec=ec,lw=lw,zorder=z,ls=pattern)
    if r<0:a=patches.Ellipse((x+w/2,y+h/2),w,h,**style)
    elif r==0:a=patches.Rectangle((x,y),w,h,**style)
    else:a=patches.FancyBboxPatch((x,y),w,h,boxstyle=f"round,pad=0,rounding_size={r}",**style)
    ax.add_patch(a)
    if label:
        ax.text(x+.5*w,y+.5*h,label,fontsize=fs,color=tc,ha="center",va="center",rotation=rotation,
                weight="bold" if bold else "normal",zorder=z+.4,linespacing=1.16)
    return a


def sheet_note(ax,x,y,s,fs=8.41,c=INK,b=False,ha="center",va="center",rot=0,ital=False,z=4,**kw):
    return ax.text(x,y,s,fontsize=fs,color=c,ha=ha,va=va,rotation=rot,style="italic" if ital else "normal",
                  weight="bold" if b else "normal",zorder=z,**kw)


def sample_partsByTime(rng):
    keys = ['Methanol', 'Ethanol', 'N/S', 'Group X', 'Isoprene', 'Other', 'Group Y', 'Acetate', 'Formyl']
    top = [18, 32, 1, 13, 9, 5, 11, 5, 6]
    side = [0.4, 7, 1, 17, 49, 5, 10, 4, 6.6]
    values = ['Biogenic emissions', 'Vehicle-related', 'Products', 'Household sources']
    x = np.arange(25)
    data = []
    for j, label in enumerate(['A', 'B', 'C', 'D', 'E']):
        y = (0.97 + [8, 24, 16, 9, 3][j] * np.maximum(0, np.sin((x - 5) * np.pi / 20)) ** 2.11) * rng.uniform(0.72, 1.28, len(x))
        data.append(dict(y=y, label=label))

    def vec(s):
        return s
    return dict(a=dict(labels=keys, values=vec(top), title='Components of flux', order=[7, 6, 9, 5, 4, 10, 8, 11, 9], angle=93), b=dict(labels=keys, values=vec(side), title='Components of response', order=[7, 6, 10, 5, 4, 9, 8, 7, 10], angle=-90), c=dict(x=x, series=data, xlabel='Hour of day', ylabel='Flux (a.u.)', heading='Diurnal patterns'), d=dict(title='Sources of flux', values=vec([11, 24, 50, 15]), order=[0, 1, 3, 2]), e=dict(title='Sources of response', values=vec([52, 17, 21, 10]), order=[0, 1, 3, 2]), f=dict(keys=values))


def draw_sliceCallouts(ax,d,i):
    v=vector(d["values"])
    if (v<0).any() or not v.sum():raise ValueError("各分量非负，合计须大于零")
    wedges,_=ax.pie(v,colors=[color(j) for j in d["order"]],startangle=d["angle"],counterclock=False if i==0 else True,
              wedgeprops=dict(lw=.61,ec=PAPER))
    ax.set_xlim(-1.127,1.127);ax.set_ylim(-1.12,1.12)
    queue={1:[],-1:[]}
    for w,pct,name in zip(wedges,v/v.sum()*100,d["labels"]):
        r=np.deg2rad(.5*(w.theta1+w.theta2));x=np.cos(r);y=np.sin(r)
        msg=name+"\n"+("%.1f%%" if pct<1 else "%.0f%%")%pct
        if pct>=8.5:
            sheet_note(ax,x*.58,y*.58,msg,8.84,c=PAPER if sum(w.get_facecolor()[:3])<1.33 else INK)
        else:queue[1 if x>0 else -1].append([y,x,msg])
    for sign,items in queue.items():
        if not items:continue
        items.sort();heights=np.clip(np.array([a[0] for a in items])*1.21,-1.169,1.148)
        for j in range(1,len(items)):heights[j]=max(heights[j],heights[j-1]+.316)
        for j in range(len(items)-1,-1,-1):heights[j]=min(heights[j],1.15-(len(items)-j-1)*.316)
        for (y,x,n),h in zip(items,heights):
            u=sign*(1.041 if abs(h)<.879 else .61 if abs(h)<1.023 else .18)
            ax.annotate(n,(x*.878,y*.878),xytext=(u,h),ha="left" if sign==1 else "right",va="center",fontsize=7.68,
                        arrowprops=dict(arrowstyle="-",lw=.719,color=INK,shrinkA=.22,shrinkB=.14))
    ax.set_title(d["title"],fontsize=12.09,weight="bold",pad=18.67)


def draw_sourcePie(ax,d,i):
    v=vector(d["values"]);order=d["order"]
    ax.pie(v[order],colors=[color(j) for j in order],wedgeprops=dict(ec=PAPER,lw=.677),autopct="%.0f%%",
             pctdistance=.63,textprops=dict(fontsize=10.76))
    ax.set_title(d["title"],fontsize=12.21,pad=9.95,weight="bold")


def draw_sourceKey(ax,d,i):
    schematic(ax)
    plate_rect(ax,[.002,.028,.994,.966],lw=.619)
    for k,key in enumerate(d["keys"]):sheet_note(ax,.042,.846-.223*k,key,13.72,color(k),True,"left")


def draw_dailyParts(ax,d,i):
    for j,item in enumerate(d["series"]):
        ax.plot(d["x"],item["y"],lw=1.573 if j<3 else 1.225,c=[color(5),color(8),"#e4ab36","#5dc4c5",color(3)][j],label=item["label"])
    ax.legend(loc="lower center",ncols=3,frameon=True,fancybox=False,edgecolor=INK,bbox_to_anchor=(.5,1.021),fontsize=8.57,
            handletextpad=.46,labelspacing=.199,borderpad=.262,columnspacing=1.1)
    ax.set_title(d["heading"],pad=38.4,weight="bold",fontsize=11.98)
    ax.set_xticks(d["x"][::4]);ax.tick_params(top=True,right=True,direction="in")
    ax.spines[:].set_visible(True);axis_names(ax,d,10.31);ax.margins(.021,.087)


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


DRAW = {
    'dailyParts': draw_dailyParts,
    'sliceCallouts': draw_sliceCallouts,
    'sourceKey': draw_sourceKey,
    'sourcePie': draw_sourcePie,
}
EXAMPLE = sample_partsByTime
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
