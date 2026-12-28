"""N163 · 击球瞬间与运动轨迹同步
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10338-5/figures/4

python N163.py --write-example demo.json
python N163.py --data demo.json --out result --format svg pdf png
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
ID = 'N163'
SEED = 163
PALETTE = ['#B68A78', '#C52A35', '#575877', '#E69F00']
SIZE = (8.734, 8.838)
PANELS = [
    ('a', 'fourRallies', (0.061, 0.418, 0.932, 0.572)),
    ('b', 'rallyTrace', (0.079, 0.255, 0.908, 0.128)),
    ('c', 'rallyTrace', (0.079, 0.084, 0.908, 0.128)),
]
MARKS = [[0.008, 0.994], [0.008, 0.406], [0.008, 0.231]]
DESIGN = {'font': 7.88, 'letter': 11.05}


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


def light_orb(ax,x,y,r,c,ry=None,edge=None,z=3,steps=5):
    if ry is None:ry=r
    for j in range(steps):
        q=j/steps
        ax.add_patch(patches.Ellipse((x-.229*r*q,y+.314*ry*q),2*r*(1-.813*q),2*ry*(1-.813*q),
                    ec=(edge if edge is not None else blend(c,INK,.31)) if j==0 else "none",lw=.354,fc=blend(c,PAPER,.835*q**1.74),
                    zorder=z+.012*j))


def metal_arm(ax,x,y,size,angles):
    """底座固定在 (x,y)，各节方向为画板中的绝对角。"""
    g="#87898c"
    plate_rect(ax,[x-.48*size,y,.96*size,.323*size],fc="#9b9a9d",ec=g,r=2.412,z=3.116)
    p=np.array([x,y+size*.21])
    for j,(theta,length) in enumerate(zip(angles,[1.15,1.06,.74,.44])):
        v=np.deg2rad(theta)
        u=np.array([np.cos(v),np.sin(v)]);n=u[::-1]*[1,-1]
        q=p+size*length*u;z=3.22+.1*j
        for k in range(8):
            a=.224*size*(1-.088*j);b=a*(1-k/8)
            shape_fill(ax,[p-b*n,p+b*n,q+b*.739*n,q-b*.739*n],blend(g,PAPER,.381+.075*k),z=z+k*.005)
        light_orb(ax,*p,.22*size,g,edge="#76747b",z=z+.056,steps=3)
        light_orb(ax,*p,.11*size,"#282a2c",z=z+.077,steps=2)
        p=q
    for s in (-1,1):
        wire(ax,[p+n*.171*s*size,p+.272*size*u+n*.171*s*size,p+.418*size*u+n*.072*s*size],"#494a4d",1.318,0,z=4)
    for j,(dx,dy,c) in enumerate([(1,0,"#1c88bd"),(0,1,"#c53b35"),(-.71,-.49,"#45ad85")]):
        wire(ax,[p,p+size*.688*np.array([dx,dy])],c,.776,6.514,z=4.117)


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


def match_scene(ax,box,k=0):
    x,y,w,h=box
    tinted_poly(ax,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],"#bc2632" if k<5 else "#9a9192","#342422",z=.761)
    for j in range(6):
        a=x+w*(j+.04)/6
        plate_rect(ax,[a,y+.562*h,.155*w,.412*h],fc=["#b88f76","#967b72","#b09089","#251f1d","#272323","#3b332f"][j],ec="#af9289",lw=.299,z=.82)
    for q in [.309,.568,.756]:wire(ax,[(x+q*w,y+h*.16),(x+q*w,y+h*.546)],"#342a27",w*.0171,0,z=1.152)
    v=np.array([[.261,.412],[.633,.228],[.877,.453],[.496,.617]])*[w,h]+[x,y]
    shape_fill(ax,v+[0,-.033*h],"#393645",z=1.274)
    shape_fill(ax,v,"#455c80",PAPER,.826,z=1.34)
    wire(ax,[(v[0]+v[3])/2,(v[1]+v[2])/2],PAPER,.348,0,z=1.498)
    u=(v[[0,3]]+v[[1,2]])/2
    shape_fill(ax,[*u,u[1]+[0,h*.081],u[0]+[0,h*.081]],"#211d26",PAPER,.314,z=1.642,alpha=.835)
    if k<5:
        a=x+w*(.115+.034*k)
        tiny_walker(ax,a,y+h*.06,h*(.304+.038*np.cos(k)),["#1e1f31","#1b4371","#4c3765","#222630","#2449a6"][k],1.68)
        light_orb(ax,a+w*.083,y+.31*h,w*.022,"#e1533e",ry=.054*h,z=2.41)
    else:
        metal_arm(ax,x+w*.816,y+.535*h,h*.158,[92,117,211,241])


def sample_rallyRecord(rng):
    times = [-42, 205, 398, 842]
    doc = dict(a=dict(assets=media_slots(['Frame ' + k for k in 'ABCD']), times=times, time_windows=[0, 51], paths=[]))
    for j in range(4):
        t = np.linspace(0.0, 1, 43)
        p = np.c_[0.161 + t * (0.453 + 0.086 * j), 0.783 - 0.342 * t - 0.124 * np.sin(2 * np.pi * t + j * 0.35) + rng.normal(0, 0.011, len(t))]
        doc['a']['paths'].append([dict(xy=p, color='#00c398', lw=0.773), dict(xy=p + [0.02, -0.053], color='#ffa202', lw=0.715)])
    for j, k in enumerate('bc'):
        x = np.linspace(-180, 900, 426)
        curves = []
        for n in range(3):
            for a in range(2):
                y = np.cos((x + 61 * n) * (1.11 + n * 0.46) * 0.0067 + a) * np.exp(-((x - 331.2) / 521.2) ** 2)
                y = y * (0.792 + np.sin(n + 1) * 0.22) * (-1 if n == 2 else 1)
                if j:
                    y += np.sin(x * 0.017 + a) * np.exp(-((x - 240) / 416) ** 2) * 0.586
                curves.append(dict(x=x, y=y, color=['#eb9b13', '#00a981'][a], name=(['Joint 1', 'Joint 3', 'Joint 5'] if not j else list('xyz'))[n], style=['-', '--', '-.'][n]))
        doc[k] = dict(curves=curves, geometry_from='a', events=['Contact', 'Response'], xlabel='Time (ms)', ylabel=['Joint speed', 'Racket speed'][j])
    return doc


def draw_fourRallies(ax,d,i):
    drawing_board(ax,548,336)
    for j in range(4):
        x=5+274*(j%2);y=4+170*(1-j//2);box=[x,y,256,154]
        if not artwork(ax,d,j,box):match_scene(ax,box,j)
        overlay_traces(ax,box,d["paths"][j])
        plate_rect(ax,[x-2,y-2,260,158],fc="none",ec=INK,lw=.741,z=4.77)
        plate_rect(ax,[x+9,y+122,21,21],"ABCD"[j],"#fffbe4",INK,8.64,r=-1,z=5.118)
        sheet_note(ax,x+34,y+132,f'{d["times"][j]:g} ms',7.741,PAPER,ha="left",z=5.213,bbox=dict(fc="#222225ac",ec="none",pad=1.15))


def draw_rallyTrace(ax,d,i):
    for s in d["curves"]:
        x,y=paired(s);ax.plot(x,y,c=s["color"],ls=s["style"],lw=.981)
    a,b=d["time_windows"]
    ax.axvspan(a,b,color="#f7aaad",alpha=.445,lw=0)
    for t,name in zip([a,b],d["events"]):
        ax.axvline(t,ls=":",lw=.781,color=INK)
        ax.text(t,.5,name,transform=ax.get_xaxis_transform(),rotation=90,fontsize=6.762,ha="right",va="center")
    handles=[Line2D([],[],lw=1.032,c=INK,ls=s["style"],label=s["name"]) for s in d["curves"][::2]]
    ax.legend(handles=handles,ncol=3,loc="upper right",bbox_to_anchor=(.824,1.03),fontsize=6.939,handletextpad=.37,columnspacing=1.293,borderpad=.118)
    if len(d["times"])!=4 or np.min(np.diff(d["times"]))<=0:raise ValueError("四帧按时序给出")
    for j,t in enumerate(d["times"]):
        ax.axvline(t,c="#68686b",lw=.617)
        ax.text(t,0,"ABCD"[j],fontsize=6.477,ha="center",va="center",bbox=dict(boxstyle="circle,pad=.206",fc="#fffbe4",ec=INK,lw=.589))
    ax.margins(x=0,y=.26)
    ax.xaxis.set_major_locator(MaxNLocator(16));ax.yaxis.set_major_locator(MaxNLocator(3))
    axis_names(ax,d,7.989)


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


def overlay_traces(ax,box,paths,line=1.11):
    """左上为原点的 [0,1] 版心坐标。图像更换后，标注点要随之更新。"""
    x,y,w,h=box
    for item in paths:
        p=np.asarray(item["xy"],float)
        if p.ndim!=2 or p.shape[1]!=2 or len(p)<2 or np.min(p)<0 or np.max(p)>1:raise ValueError("路径点需落在版心内")
        q=p*[w,-h]+[x,y+h];c=item.get("color",PAPER)
        wire(ax,q,c,item.get("lw",line),item.get("head",0),ls=item.get("style","-"),z=4.618)
        if item.get("label"):
            sheet_note(ax,*q[0],item["label"],item.get("size",7.21),c,ha=item.get("align","left"),va="bottom",z=5)


def tiny_walker(ax,x,y,r,c,z=4,bike=False):
    if bike:
        for k in [-1,1]:plate_rect(ax,[x+k*.41*r-r*.278,y-.25*r,r*.527,r*.57],fc="none",ec=INK,r=-1,lw=.723,z=z)
        wire(ax,np.array([[-.4,0],[0,0],[.24,.41],[-.13,.38],[-.4,0]])*r+[x,y],"#e9ba3c",1.52,0,z=z)
    for j in (-1,1):
        wire(ax,np.array([[0,.575],[j*.162,.304],[j*.18+.086,0]])*r+[x,y],"#4c6175",r*.141,0,z=z+.06)
        wire(ax,np.array([[0,.94],[j*.139,.776],[j*.219+.057,.53]])*r+[x,y],"#ebaf71",r*.091,0,z=z+.19)
    plate_rect(ax,[x-.142*r,y+.469*r,.288*r,.566*r],fc=c,ec="none",r=r*.147,z=z+.31)
    light_orb(ax,x,y+r*1.123,r*.162,"#dd946a",z=z+.45)
    ax.add_patch(patches.Wedge((x,y+r*1.124),r*.171,24,222,fc="#683b2c",ec="none",zorder=z+.52))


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
    if geo:=d.get("geometry_from"):
        for field in ("points","edges","borders","zones","routes","stage","topology","towns","trees","channels","times","time_windows"):
            if field in spec[geo]:d[field]=spec[geo][field]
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
    'fourRallies': draw_fourRallies,
    'rallyTrace': draw_rallyTrace,
}
EXAMPLE = sample_rallyRecord
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
