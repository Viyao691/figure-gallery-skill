"""N142 · 光学计算任务的性能比较
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09430-z/figures/4

python N142.py --write-example demo.json
python N142.py --data demo.json --out result --format svg pdf png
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
ID = 'N142'
SEED = 142
PALETTE = ['#49C5B1', '#2CA02C', '#DBF3EF', '#D62728']
SIZE = (11.879, 10.203)
PANELS = [
    ('a', 'scanComparisons', (0.009, 0.516, 0.439, 0.465)),
    ('b', 'contactNetwork', (0.487, 0.785, 0.499, 0.195)),
    ('c', 'networkScore', (0.537, 0.538, 0.448, 0.213)),
    ('d', 'opticalSpeed', (0.075, 0.282, 0.351, 0.143)),
    ('e', 'phaseTraces', (0.075, 0.092, 0.351, 0.132)),
    ('f', 'relativeTime', (0.543, 0.276, 0.439, 0.167)),
    ('g', 'rawTimings', (0.543, 0.121, 0.439, 0.129)),
]
MARKS = [[0.005, 0.991], [0.469, 0.991], [], [0.009, 0.477, 'c'], [0.009, 0.241, 'd'], [0.467, 0.472, 'e'], []]
DESIGN = {'font': 7.88, 'letter': 11.215}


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


def sample_opticalStats(rng):
    images = media_slots(['Target', 'Rate I', 'Rate II', 'Rate III'], 'contain')
    t = np.linspace(0, 1, 75)
    a = dict(assets=images, profiles=rng.uniform(0, 1, (3, 41)), labels=['Target', 'Recovered', 'Input', 'Reference'], seed=int(rng.integers(29000)))
    n = 42
    pos = np.c_[rng.uniform(0.052, 0.651, n), rng.uniform(0.11, 0.89, n)]
    pos[:12] = np.c_[0.208 + 0.148 * np.cos(np.arange(12) * np.pi / 6), 0.479 + 0.381 * np.sin(np.arange(12) * np.pi / 6)]
    edges = [(i, 12) for i in range(12)] + [(j, k) for j in range(12, n) for k in np.argsort(np.linalg.norm(pos[j] - pos, axis=1))[1:3]]
    b = dict(points=pos, edges=edges, group=rng.integers(0, 2, n), labels=['Node', 'Selected', 'Matched', 'Unmatched'])
    x = np.linspace(0, 10, 287)
    c = dict(x=x, y=22 + 17 * (1 - np.exp(-0.56 * x)) + rng.normal(0, 0.82, len(x)), rates=rng.uniform(0.806, 1, 10), xlabel='Update steps', ylabel='Matched count')
    d = dict(families=[], xlabel='Problem size', ylabel='Samples')
    for j in range(2):
        a1 = np.arange(1, 56)
        d['families'].append(dict(x=a1 + 55 * j, y=10 ** (0.15 + 2.4 * (a1 / 55.0) + rng.normal(0, 0.087, len(a1)))))
    e = dict(x=t * 30, y=[np.tanh((t - 0.245) * 9) * np.sign(rng.normal()) * (0.814 + 0.314 * rng.random()) + rng.normal(0, 0.072, len(t)) for j in range(11)], xlabel='Time', ylabel='Output (V)')
    u = np.arange(10)
    ts = 10 ** np.array([0.5, 0.38, 0.97, 2, 1.35, 3, 3.23, 3.7, 4.1, 4.62])
    ratio = 10 ** rng.uniform(-1.8, 2.8, 10)
    labels = ['T' + str(j + 1) for j in u]
    return dict(a=a, b=b, c=c, d=d, e=e, f=dict(time=ts, other=ts * ratio, labels=labels, ylabel='Time ratio'), g=dict(timing_source='f', xlabel='Example', ylabel='Time (s)'))


def draw_scanComparisons(ax,d,i):
    drawing_board(ax,244,227)
    for j,box in enumerate([[9,121,93,94],[8,4,74,84],[87,4,74,84],[166,4,74,84]]):
        if not artwork(ax,d,j,box):mock_texture(ax,box,d["seed"]+j,mode="cut",detail=39 if not j else 58)
        sheet_note(ax,box[0]+box[2]/2,box[1]+box[3]+6,d["labels"][j],7.426)
    for j,row in enumerate(d["profiles"]):
        y=201-39*j
        for k,v in enumerate(row):plate_rect(ax,[120+k*2.89,y,2.985,11],fc=str(v),ec="none")
        plate_rect(ax,[119,y,121,11],fc="none",ec="#e99f27" if j!=1 else "#34bdba",lw=.762,z=2.693)
        sheet_note(ax,178,y+16,d["labels"][j+1],7.516)
    plate_rect(ax,[8,167,96,4],fc="none",ec="#e2a648",z=3.13)


def draw_contactNetwork(ax,d,i):
    schematic(ax);v=np.asarray(d["points"])
    ax.set(xlim=(0,1),ylim=(0,1))
    for k,edge in enumerate(d["edges"]):
        wire(ax,v[list(edge)],"#4f9f53" if k%5 else "#bf3838",.658,0,z=2.13)
    ax.scatter(*v.T,s=34,fc=np.where(np.array(d["group"]), "#dcae4f","#a6a6a8"),ec=INK,lw=.62,zorder=3)
    for j,s in enumerate(d["labels"]):
        y=.79-.189*j;c=["#a6a6a8","#dcae4f","#4f9f53","#bf3838"][j]
        if j<2:ax.scatter(.733,y,s=46,fc=c,ec=INK,lw=.576)
        else:wire(ax,[(.702,y),(.762,y)],c,1.164,0)
        sheet_note(ax,.778,y,s,7.639,ha="left")


def draw_networkScore(ax,d,i):
    x,y=paired(d)
    ax.step(x,y,c="#469e89",lw=.777)
    rates=vector(d["rates"]);w=(x[-1]-x[0])/len(rates)
    for j,v in enumerate(rates):
        a=x[0]+w*(j+.5)
        ax.bar(a,v*11,w*.962,color="#58bfa8",lw=0)
        ax.text(a,12.431,f"{v:.0%}",ha="center",fontsize=6.257)
    ax.axhline(max(y),c="#666667",lw=.792,ls="--")
    ax.axhspan(max(y)-1.864,max(y),fc="#e2e3e5",alpha=.612)
    ax.spines[:].set_visible(True);ax.margins(x=0);axis_names(ax,d,8.278)


def draw_opticalSpeed(ax,d,i):
    for g in d["families"]:
        x,y=paired(g);ax.fill_between(x,y*.68,y*1.43,color="#58c9b5",alpha=.472)
        ax.plot(x,y,c="#20977b",lw=.951)
    ax.axvline(d["families"][0]["x"][-1],ls="--",lw=.785,c=INK)
    ax.set_yscale("log");ax.spines[:].set_visible(True);axis_names(ax,d,8.396)


def draw_phaseTraces(ax,d,i):
    for y in d["y"]:ax.plot(d["x"],y,c="#59c5ac",lw=.891,alpha=.841)
    ax.axvspan(23,30,fc="#9dd9cc",alpha=.326)
    ax.margins(x=0);ax.spines[:].set_visible(True);axis_names(ax,d,8.279)


def draw_relativeTime(ax,d,i):
    a,b=vector(d["time"]),vector(d["other"])
    if min(a.min(),b.min())<=0:raise ValueError("对数时间比要求正数")
    ax.bar(np.arange(len(a)),b/a-1,.55,bottom=1,color=np.where(b/a<1,"#ce3229","#329937"),ec=INK,lw=.764)
    ax.set_yscale("log");ax.set_ylim(min(.37,min(b/a)*.38),max(2,max(b/a)*2))
    ax.set_xticks([]);ax.set_ylabel(d["ylabel"]);ax.spines[:].set_visible(True)


def draw_rawTimings(ax,d,i):
    y=vector(d["time"]);x=np.arange(len(y))
    ax.plot(x,y,"o--",c="#ca3128",ms=4.279,lw=.922)
    ax.set_yscale("log");ax.set_xticks(x,d["labels"],rotation=43,ha="right")
    ax.spines[:].set_visible(True);axis_names(ax,d,8.194)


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


def wire(ax,pts,c=INK,lw=.851,head=6.53,ls="-",z=3,bend=0,alpha=1):
    v=np.asarray(pts,float)
    if len(v)>2 or not head:
        ax.plot(*(v[:-1] if head else v).T,color=c,lw=lw,ls=ls,zorder=z,alpha=alpha)
    if head:
        ax.add_patch(patches.FancyArrowPatch(v[-2],v[-1],connectionstyle=f"arc3,rad={bend}",arrowstyle="-|>",
                    mutation_scale=head,shrinkA=.0,shrinkB=.413,color=c,lw=lw,zorder=z,ls=ls,alpha=alpha))


def sheet_note(ax,x,y,s,fs=8.41,c=INK,b=False,ha="center",va="center",rot=0,ital=False,z=4,**kw):
    return ax.text(x,y,s,fontsize=fs,color=c,ha=ha,va=va,rotation=rot,style="italic" if ital else "normal",
                  weight="bold" if b else "normal",zorder=z,**kw)


def drawing_board(ax,w,h):
    """制图坐标以左下为原点。矢量图元共享等比例坐标，字号另用点指定。"""
    schematic(ax)
    ax.set(xlim=(0,w),ylim=(0,h))
    ax.set_aspect("equal",adjustable="box")


def mock_texture(ax,box,seed,palette=None,z=1.423,mode="grain",detail=57):
    """与任何原始影像无关的合成纹理。正式模式在调用此函数前必须读取素材。"""
    rng=np.random.default_rng(seed)
    x,y,w,h=box;nx=detail;ny=max(9,round(detail*h/w))
    a,b=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny))
    v=rng.normal(0,.396,(ny,nx))
    if mode=="grain":v+=.23*np.cos(29*a+12*b)
    if mode=="stripe":v+=.423*np.cos(72*b+np.sin(34*a))
    if mode=="frame":v+=.527*np.cos(6.421*b+7.24*np.sin(a*2.115))+.37*np.sin(9*a+4*b)
    if mode=="spot":
        v*=.235
        for _ in range(36):
            u,r=rng.random(2)
            v+=rng.uniform(.21,1.34)*np.exp(-((a-u)**2+(b-r)**2)*rng.uniform(100,1200))
        v-=.665
    if mode=="cut":
        v*=.28
        for u,r,dx,dy,tone in [(.5,.5,.394,.466,.736),(.5,.5,.37,.427,-.382),(.29,.44,.086,.231,.292),(.688,.433,.087,.22,.258),
                                   (.55,.67,.18,.077,-.295),(.5,.64,.029,.26,.417)]:
            v+=np.where(((a-u)/dx)**2+((b-r)/dy)**2<1,tone,0)
        v-=.961
    cmap=colors.LinearSegmentedColormap.from_list("sample",palette or ["#0d0e12","#8b8b8c","#f7f7f7"])
    ax.pcolormesh(np.linspace(x,x+w,nx+1),np.linspace(y,y+h,ny+1),v,vmin=-.986,vmax=.987,cmap=cmap,zorder=z)


def asset_slot(name,required=True,fit="contain"):
    """路径和来源记录随 JSON 走。演示图只提供矢量图层示例。"""
    return dict(role=name,image="",source="",required=required,fit=fit)


def local_asset(asset,root):
    """从输入表同目录或其子目录读取位图，不跟随指向外部的链接。"""
    value=asset.get("image","")
    if not isinstance(value,str) or not value.strip():
        raise ValueError("请提供当前项目素材 "+str(asset.get("role","")))
    p=Path(value)
    base=Path(root).resolve()
    if p.is_absolute() or p.drive or ".." in p.parts or ":" in value:
        raise ValueError("请把素材放在输入 JSON 旁，用相对路径引用")
    path=(base/p).resolve()
    if not path.is_relative_to(base) or path.suffix.lower() not in {".png",".jpg",".jpeg",".tif",".tiff",".bmp"}:
        raise ValueError("请使用本地 PNG、JPEG、BMP 或 TIFF 文件")
    arr=imread(path)
    if arr.ndim not in (2,3) or min(arr.shape[:2])<1:raise ValueError("无法读取图片像素 "+value)
    return arr


def place_asset(ax,d,asset,box,mask=None,z=2.6):
    """实拍图等比例显示，可选择保留完整图幅或裁至版心。返回每像素宽度和实际位置。"""
    if not asset.get("image"):
        if asset.get("required",True) and not d.get("_demo"):
            raise ValueError("正式出图需提供本题素材 "+str(asset.get("role","")))
        return None
    if not d.get("_demo") and not str(asset.get("source") or "").strip():
        raise ValueError("请在 source 记录素材的取得方式或来源 "+str(asset.get("role","")))
    arr=local_asset(asset,d.get("_root","."))
    ph,pw=arr.shape[:2];x,y,w,h=box
    if asset.get("fit","contain") not in ("contain","cover"):raise ValueError("fit 请用 contain 或 cover")
    a=(max if asset.get("fit")=="cover" else min)(w/pw,h/ph)
    x0=x+(w-a*pw)/2;y0=y+(h-a*ph)/2
    p=ax.imshow(arr,extent=(x0,x0+pw*a,y0,y0+ph*a),origin="upper",interpolation="none",
                cmap="gray",aspect=ax.get_aspect(),zorder=z)
    if mask is None:mask=patches.Rectangle((x,y),w,h,transform=ax.transData)
    p.set_clip_path(mask)
    if asset.get("scale_pixels") is not None:
        length=float(asset["scale_pixels"])*a
        if not 0<length<=.87*min(w,pw*a) or not asset.get("scale_label"):
            raise ValueError("请核对标尺像素宽度、原图尺寸与实际标注")
        x1=max(x,x0)+.057*min(w,pw*a);y1=max(y,y0)+.067*min(h,ph*a)
        c=asset.get("scale_color",PAPER)
        wire(ax,[(x1,y1),(x1+length,y1)],c,2.162,0,z=z+.044)
        sheet_note(ax,x1,y1+.036*min(h,ph*a),asset["scale_label"],asset.get("scale_font",7.02),c,
                   ha="left",va="bottom",z=z+.075)
    return dict(scale=a,extent=(x0,y0,pw*a,ph*a),pixels=[pw,ph])


def artwork(ax,d,k,box,z=2.6,r=0):
    """必需的影像格。正式出图不绘制示教底图，仅允许载入自有素材。"""
    asset=dict(d["assets"][k],required=True)
    mask=None
    if r:mask=plate_rect(ax,box,fc="none",ec="none",r=r,z=z-.01)
    return place_asset(ax,d,asset,box,mask,z)


def media_slots(names,fit="cover"):
    return [asset_slot(name,True,fit) for name in names]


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
    if source:=d.get("timing_source"):
        d.update(time=spec[source]["time"],labels=spec[source]["labels"])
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


def paired(s):
    x=vector(s['x'],'横坐标')
    y=vector(s['y'],'纵坐标')
    if len(x)!=len(y):
        raise ValueError('横坐标和纵坐标长度不同')
    return x,y


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


DRAW = {
    'contactNetwork': draw_contactNetwork,
    'networkScore': draw_networkScore,
    'opticalSpeed': draw_opticalSpeed,
    'phaseTraces': draw_phaseTraces,
    'rawTimings': draw_rawTimings,
    'relativeTime': draw_relativeTime,
    'scanComparisons': draw_scanComparisons,
}
EXAMPLE = sample_opticalStats
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
