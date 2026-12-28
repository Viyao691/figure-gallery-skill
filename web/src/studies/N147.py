"""N147 · 归巢仿真的路线与误差
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10461-3/figures/2

python N147.py --write-example demo.json
python N147.py --data demo.json --out result --format svg pdf png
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
ID = 'N147'
SEED = 147
PALETTE = ['#F7BFBF', '#698756', '#2A9D8F', '#9AB8E4']
SIZE = (9.606, 9.78)
PANELS = [
    ('a', 'homeCircle', (0.073, 0.632, 0.395, 0.35)),
    ('b', 'pathError', (0.073, 0.308, 0.395, 0.245)),
    ('c', 'parkView', (0.536, 0.817, 0.454, 0.178)),
    ('d', 'successArea', (0.566, 0.476, 0.407, 0.282)),
    ('e', 'headingGrid', (0.574, 0.074, 0.391, 0.314)),
    ('f', 'navHistogram', (0.061, 0.075, 0.173, 0.171)),
    ('g', 'navHistogram', (0.299, 0.075, 0.17, 0.171)),
]
MARKS = [[0.008, 0.995], [0.008, 0.581], [0.513, 0.999], [0.512, 0.796], [0.515, 0.423], [0.007, 0.28], []]
DESIGN = {'font': 7.555, 'letter': 11.33}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def scale(diverging=False, dark=False):
    stops = [INK, color(1), color(0), "#ffd677", PAPER] if dark else (
        [color(0), "#f6f7f6", color(1)] if diverging else ["#f6f8f9", blend(color(0)), color(0), blend(color(0), INK, .65)])
    return colors.LinearSegmentedColormap.from_list("local", stops)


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


def shape_fill(ax,v,fc,ec="none",lw=.58,z=2,alpha=1,ls="-"):
    a=patches.Polygon(v,closed=True,fc=fc,ec=ec,lw=lw,zorder=z,alpha=alpha,linestyle=ls,joinstyle="round")
    ax.add_patch(a)
    return a


def ruffle_disc(ax,x,y,r,c,n=9,amp=.113,ratio=1,ec=None,z=1.2):
    t=np.linspace(0,2*np.pi,141)
    f=r*(1+amp*(np.cos(n*t+.7)+.61*np.cos(5*t)))
    v=np.c_[f*np.cos(t),ratio*f*np.sin(t)]
    for j in range(6):
        q=j*.14
        shape_fill(ax,v*(1-q)+[x,y],blend(c,PAPER,.874*q),ec if ec is not None and not j else "none",.48,z+.036*j)


def sample_returnErrors(rng):
    alpha = rng.uniform(0, 2 * np.pi, 1362)
    r = rng.normal(165, 3.231, len(alpha))
    ring = np.c_[r * np.cos(alpha), r * np.sin(alpha)]
    noise = rng.normal(0, 12, (833, 2))
    legs = [[0, 0], [-15, 43], [19, 34], [33, 71], [-7, 82], [7, 114], [47, 101], [43, 152]]
    doc = dict(a=dict(outer=ring, inner=noise, legs=legs, radius=40), c=dict(assets=media_slots(['Test field panorama']), seed=int(rng.integers(37000))))
    xx = np.linspace(0, 1, 14)
    curves = []
    for j in range(4):
        t = np.linspace(0.01, 0.15, 31)
        y = [11.231, 9.587, 5.77, 0.133][j] * (t / 0.15) ** 1.731
        curves.append(dict(x=t, y=y * 1, name=['99.5%', '99.0%', '95.0%', 'Control'][j]))
    doc['b'] = dict(series=curves, xlabel='Error scale (1/m)', ylabel='Area covered (%)')
    fam = []
    for j, shade in enumerate(['#dc595b', '#62c453', '#598edf']):
        levels = []
        x = np.linspace(0.5 if j == 0 else 1, 2.5, 7)
        for k in range(10):
            z = np.clip(1 - ((x - x[0]) / (2.5 - x[0])) ** rng.uniform(0.61, 1.64) * rng.uniform(*[(1.1, 2.4), (0.62, 1.62), (0.0, 0.54)][j]), 0, 1) * 100
            levels.append(z)
        fam.append(dict(x=x, trials=levels, color=shade, label=['Local', 'Compass', 'Global'][j]))
    doc['d'] = dict(families=fam, xlabel='Radius factor', ylabel='Success rate (%)')
    t = np.linspace(-20, 20, 27)
    u, v = np.meshgrid(t, t)
    paths = []
    for a in np.linspace(0.01, 6.21, 16):
        f = np.linspace(0, 1, 85)
        angle = a + np.cos(4.74 * f + a * 3.7) * 0.172
        paths.append(np.c_[f * 20 * np.cos(angle), f * 20 * np.sin(angle)])
    doc['e'] = dict(grid=t, dx=-u * 0.04 + rng.normal(0, 0.156, u.shape), dy=-v * 0.04 + rng.normal(0, 0.156, u.shape), paths=paths, landmarks=rng.uniform(-19, 19, (14, 2)))
    for j, k in enumerate('fg'):
        vals = rng.normal(-0.397, 0.869, 488) if not j else rng.exponential(14.31, 478)
        doc[k] = dict(values=vals, xlabel=['Distance error (m)', 'Absolute angle error (°)'][j], ylabel='Frequency' if not j else '', color=['#f7bbb9', '#c2c8a4'][j])
    return doc


def draw_homeCircle(ax,d,i):
    for pts,c in [(d["outer"],"#139e8e"),(d["inner"],"#f58209")]:ax.scatter(*np.array(pts).T,s=2.958,lw=0,c=c)
    p=np.array(d["legs"])
    ax.plot(*p.T,lw=1.031,c="#158979")
    ax.plot(*p[[0,-1]].T,lw=1.117,c="#e97615")
    ax.scatter(*p[0],marker="*",s=56,c=INK,zorder=3)
    ax.add_patch(patches.Circle(p[0],d["radius"],fc="none",ec=INK,lw=.843,ls="--"))
    ax.invert_yaxis();ax.set_aspect("equal",adjustable="box")
    ax.set_xlabel("x (m)");ax.set_ylabel("y (m)")


def draw_pathError(ax,d,i):
    palette=["#5538b6","#5239b2","#4f34ad","#bc9c27"]
    for j,s in enumerate(d["series"]):
        x,y=paired(s);c=palette[j]
        ax.plot(x,y,c=c,lw=[.724,1.047,1.387,1.312][j],ls="--" if j==3 else "-")
        ax.annotate(s["name"],(x[-1],y[-1]),xytext=(6,0),textcoords="offset points",va="center",fontsize=7.661,c=c)
    ax.set_xlim(0,.202)
    axis_names(ax,d,8.8)


def park_panorama(ax,box,seed):
    x,y,w,h=box
    rng=np.random.default_rng(seed)
    tinted_poly(ax,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],"#809553","#8bc3f4",z=.57)
    shape_fill(ax,[(x,y),(x+w,y),(x+w,y+h*.522),(x,y+h*.473)],"#708b44",z=.784)
    for j in range(18):
        a=x+rng.uniform(.013,.987)*w;b=y+rng.uniform(.15,.563)*h
        r=(h-(b-y))*rng.uniform(.045,.113)
        wire(ax,[(a,b),(a+r*.8,b-.47*r)],"#344730",r*.781,0,z=.91,alpha=.55)
        wire(ax,[(a,b),(a,b+r*3.689)],"#474339",r*.396,0,z=1.11)
        ruffle_disc(ax,a,b+r*4.192,r*1.775,rng.choice(["#264721","#3d6227","#284125"]),ratio=1.579,z=1.43)
    xx=rng.uniform(x,x+w,780);yy=rng.uniform(y,y+h*.442,780)
    ax.scatter(xx,yy,c=rng.choice(["#e8ea83","#122c12"],780),s=1.1,lw=0,alpha=.41)


def draw_parkView(ax,d,i):
    drawing_board(ax,262,99)
    if not artwork(ax,d,0,[0,0,262,99]):park_panorama(ax,[0,0,262,99],d["seed"])


def draw_successArea(ax,d,i):
    for layer in d["families"]:
        x=vector(layer["x"]);y=np.array(layer["trials"]);c=layer["color"]
        if y.ndim!=2 or y.shape[1]!=len(x) or y.min()<0 or y.max()>100:raise ValueError("成功率按试验行、半径列登记，单位为 %")
        ax.fill_between(x,*np.quantile(y,[.15,.85],axis=0),color=c,alpha=.228)
        ax.plot(x,y.T,c=c,lw=.431,alpha=.684)
        ax.plot(x,np.median(y,axis=0),c=c,lw=1.186,ls="-.",label=layer["label"])
    ax.axvline(1,ls="--",lw=.891,c=INK)
    ax.legend(loc="lower left",fontsize=7.006)
    ax.set(xlim=(.46,2.531),ylim=(-1,102))
    axis_names(ax,d,8.65)


def draw_headingGrid(ax,d,i):
    x=vector(d["grid"]);a,b=np.array(d["dx"]),np.array(d["dy"])
    ax.quiver(x,x,a,b,color="#667dec",alpha=.769,angles="xy",scale_units="xy",scale=.987,width=.00241)
    for p in d["paths"]:ax.plot(*np.array(p).T,c="#246725",lw=1.137)
    ax.scatter(*np.array(d["landmarks"]).T,c="#8ede83",s=218,lw=0,alpha=.397,zorder=1.5)
    ax.scatter(0,0,marker="*",c=INK,s=56,zorder=4)
    ax.set(xlim=(x[0],x[-1]),ylim=(x[-1],x[0]),xlabel="x (m)",ylabel="y (m)")
    ax.set_aspect("equal",adjustable="box")


def draw_navHistogram(ax,d,i):
    ax.hist(vector(d["values"]),bins=43,color=d["color"],ec="none")
    ax.xaxis.set_major_locator(MaxNLocator(4));axis_names(ax,d,7.459)


def tinted_poly(ax,v,c1,c2,horiz=False,edge="none",lw=.46,z=1.04,steps=61):
    """以矢量色带沿坐标方向填充自定义轮廓，保留可编辑的外缘。"""
    from matplotlib.collections import PolyCollection
    p=np.array(v);mask=shape_fill(ax,p,c1,edge,lw,z)
    low=p.min(axis=0);high=p.max(axis=0);scale=high-low
    xx=np.linspace(.0,1.,steps+1)
    out=np.array([[[0,s],[1,s],[1,t+.013],[0,t+.013]] for s,t in zip(xx,xx[1:])])
    if horiz:out=out[:,:,::-1]
    f=PolyCollection(out*scale+low,fc=[blend(c1,c2,t) for t in xx[:-1]],ec="none",lw=0,zorder=z+.011)
    f.set_clip_path(mask);ax.add_collection(f)
    if edge!="none":shape_fill(ax,p,"none",edge,lw,z+.02)
    return mask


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
    'headingGrid': draw_headingGrid,
    'homeCircle': draw_homeCircle,
    'navHistogram': draw_navHistogram,
    'parkView': draw_parkView,
    'pathError': draw_pathError,
    'successArea': draw_successArea,
}
EXAMPLE = sample_returnErrors
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
