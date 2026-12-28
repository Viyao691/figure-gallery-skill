"""N307 · 动作采集与触觉回传
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-63644-3/figures/1

python N307.py --write-example demo.json
python N307.py --data demo.json --out result --format svg pdf png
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
ID = 'N307'
SEED = 307
PALETTE = ['#B9A697', '#E4D6CA', '#897467', '#355B54']
SIZE = (10.563, 10.667)
PANELS = [
    ('a', 'hapticScenes', (0.006, 0.691, 0.986, 0.303)),
    ('b', 'hapticDevice', (0.006, 0.404, 0.98, 0.261)),
    ('c', 'hapticSequence', (0.061, 0.073, 0.573, 0.23)),
    ('d', 'hapticAgreement', (0.709, 0.108, 0.276, 0.208)),
]
MARKS = [[], [], [0.006, 0.371, 'e'], [0.668, 0.371, 'f']]
DESIGN = {'letter': 11.56, 'font': 7.831}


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


def demo_room(ax,box,tone,z=1):
    x,y,w,h=box
    tinted_poly(ax,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],blend(tone,INK,.476),blend(tone,PAPER,.244),horiz=True,z=z)
    shape_fill(ax,[(x,y),(x+w,y),(x+w,y+.158*h),(x,y+.177*h)],blend("#d5cbb5",tone,.176),z=z+.09)
    wire(ax,[(x,y+.168*h),(x+w,y+.168*h)],"#292c31",1.268,0,z=z+.151)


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


def tile_stack(ax,box,tones,side=.4,wire_grid=5,edge="#adaca8",lw=.35):
    x,y,w,h=box;dx=w*side*.6;dy=h*side*.48;w=w-dx;h=h-dy
    z=h/len(tones)
    for j,tone in enumerate(tones):
        v=y+j*z
        plate_rect(ax,[x,v,w,z],fc=tone,ec=edge,lw=lw)
        ax.add_patch(patches.Polygon([(x+w,v),(x+w+dx,v+dy),(x+w+dx,v+z+dy),(x+w,v+z)],
                   fc=blend(tone,INK,.116),ec=edge,lw=lw,zorder=2))
    v=y+h
    ax.add_patch(patches.Polygon([(x,v),(x+dx,v+dy),(x+w+dx,v+dy),(x+w,v)],
               fc=blend(tones[-1],PAPER,.146),ec=edge,lw=lw,zorder=2))
    for k in range(1,wire_grid):
        u=k/float(wire_grid)
        wire(ax,[(x+u*w,y),(x+u*w,v),(x+u*w+dx,v+dy)],edge,lw*.711,0)
        wire(ax,[(x+u*dx,v+u*dy),(x+w+u*dx,v+u*dy),(x+w+u*dx,y+u*dy)],edge,lw*.711,0)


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


def panel_stamp(ax,x,y,s,fs=10,c=INK,back=None,va="top",z=6):
    args=dict(bbox=dict(fc=back,ec="none",pad=1.83)) if back else {}
    sheet_note(ax,x,y,s,fs,c,True,ha="left",va=va,z=z,**args)


def wearing_figure(ax,x,y,r,c,phase,z=2):
    """侧向行走人物，返回髋、膝、踝和腕的画板位置。"""
    hip=np.array([x,y+.436*r]);neck=hip+[.035*r,.31*r]
    key=[hip]
    for k,sign in enumerate([-1,1]):
        foot=hip+r*np.array([sign*.238*phase,-.414])
        knee=hip+r*np.array([sign*.097*phase+.074,-.196])
        elbow=neck+r*np.array([-sign*.084*phase,-.167])
        wrist=elbow+r*np.array([.071-sign*.113*phase,-.119])
        shade=blend(c,INK,.211 if not k else .04)
        for v,w,tone in [([hip,knee],.095,shade),([knee,foot],.067,shade),([foot,foot+[.086*r,-.013*r]],.041,INK),
                         ([neck,elbow,wrist],.054,"#c79978" if c!="#b4b4b4" else shade)]:
            wire(ax,v,tone,r*w,0,z=z+.161*k)
        if k:key.extend([knee,foot,wrist])
    wire(ax,[hip,neck],c,.14*r,0,z=z+.107)
    light_orb(ax,*(neck+[.023*r,.101*r]),.071*r,"#ce9c79" if c!="#b4b4b4" else "#aaa",z=z+.214)
    ax.add_patch(patches.Wedge(neck+[.023*r,.108*r],.075*r,6,199,fc="#343233" if c!="#b4b4b4" else "#9e9e9e",ec="none",zorder=z+.26))
    return np.asarray(key)


def sample_hapticSensors(rng):
    t = np.linspace(0, 28, 401)
    base = np.interp(t, [0, 3, 4, 7, 8, 11, 12, 16, 17, 20, 21, 24, 25, 28], [0, 0, 29, 29, 59, 59, 86, 86, 59, 59, 31, 31, 0, 0])
    values = base + rng.normal(0, 0.97, len(t))
    actual = base + rng.normal(0, 0.57, len(t))
    doc = dict(a=dict(assets=media_slots(['Action', 'Reaction', 'Patch close-up'], 'contain'), phase=0.915, headings=['Motion', 'Feedback', 'Recognition', 'Wearable', 'Actuator']), b=dict(layer_names=['Film', 'Coil', 'Cover', 'Contact', 'Support'], shifts=[0, 1, 2, 3, 4], headings=['Sensing', 'Wireless', 'Computer', 'Interface'], blocks=[['Accelerometer', 'Sensor', 'Power'], ['Radio', 'CPU', 'I/O'], ['Classifier', 'Feedback', 'Queue'], ['Display', 'Signal', 'Storage']]), c=dict(t=t, predicted=values, actual=actual, keys=['Output', 'Measured'], ylabel='Angle (°)', xlabel='Time (s)', moments=[1, 5, 14, 19, 26], assets=media_slots(['Pose ' + str(j + 1) for j in range(5)])), d=dict(compare_from='c', xlabel='Mean (°)', ylabel='Difference (°)', k=1.96))
    return doc


def draw_hapticScenes(ax,d,i):
    drawing_board(ax,590,178)
    h=d["headings"]
    for j,(x,y,w,v) in enumerate([[7,6,149,162],[255,3,145,165],[415,25,173,133]]):
        if not artwork(ax,d,j,[x,y,w,v],1.63):
            if j<2:
                plate_rect(ax,[x+56 if not j else x+1,101,88,53],fc="#dddddb",ec="#9d9b9a",lw=2.241,z=.724)
                wearing_figure(ax,x+47 if not j else x+85,y+11,143,"#464449" if not j else "#847273",d["phase"]*(-1 if j else 1))
                a=x+79 if not j else x+61
                for r in [6,11,16]:
                    ax.add_patch(patches.Arc((a,114),2*r,2*r,theta1=0,theta2=281,lw=1.14,ec="#be4753",zorder=3.113))
            else:
                demo_room(ax,[x,y,w,v],"#2d3846")
                wire(ax,[(x+26,58),(x+146,106)],"#e3d6cd",49,0,z=1.82)
                tile_stack(ax,[x+55,62,65,52],["#a0a7ac","#c7d0d6","#8d9499"],.52,5,lw=.374)
                light_orb(ax,x+81,97,13,"#374049",ry=7)
    panel_stamp(ax,1,176,"a",10.779);panel_stamp(ax,411,176,"b",10.779)
    for q,x in enumerate([102,291]):sheet_note(ax,x,169,h[q],8.843)
    wire(ax,[(165,151),(237,151)],"#a3b6d0",4.68,12.92)
    sheet_note(ax,201,135,h[2],8.111)
    plate_rect(ax,[162,9,96,85],fc="#f2ece4",ec="#cfc1ab",r=-1)
    tile_stack(ax,[182,33,53,31],["#dba28e","#c1c9c9","#eff1f1"],.48,3)
    sheet_note(ax,211,73,h[4],8.497)
    sheet_note(ax,116,51,h[3],7.86)
    wire(ax,[(100,55),(71,74)],INK,.674,5.47)


def draw_hapticDevice(ax,d,i):
    drawing_board(ax,590,153)
    panel_stamp(ax,1,152,"c",10.689);panel_stamp(ax,200,152,"d",10.689)
    for j,(tag,s) in enumerate(zip(d["layer_names"],d["shifts"])):
        x=12+7*j;y=8+s*17.41
        p=np.array([[x,y+25],[x+73,y],[x+120,y+19],[x+51,y+41]])
        shape_fill(ax,p,["#888b90","#e7964b","#e0e0dd","#cfd1cc","#ecece8"][j],"#949694",.529,z=1.017+j*.34,alpha=.774)
        sheet_note(ax,183,y+32,tag,7.47,ha="right")
        wire(ax,[(153,y+31),(x+78,y+26)],INK,.574,4.344)
    for j in range(4):
        x=205+j*96
        plate_rect(ax,[x,7,82,127],fc=["#f3eded","#fafafa","#edf0e9","#eff1f4"][j],ec="#adb0b1",lw=.528,z=.846)
        sheet_note(ax,x+41,123,d["headings"][j],8.061)
        for k,title in enumerate(d["blocks"][j]):
            y=85-k*33
            plate_rect(ax,[x+6,y,70,21],title,ec="#6b6d6e",tc="#414854",lw=.628,fs=7.509)
            if j<3:wire(ax,[(x+76,y+11),(x+102,y+11)],"#985359" if k==0 else "#497cb1",.786,5.128)
            if k<2:wire(ax,[(x+41,y),(x+41,y-12)],INK,.616,4.314)


def draw_hapticSequence(ax,d,i):
    t=vector(d["t"]);a=vector(d["actual"]);b=vector(d["predicted"])
    if len(t)!=len(a) or len(t)!=len(b) or np.min(np.diff(t))<=0:raise ValueError("测量和预测要按同一时间轴对齐")
    ax.plot(t,b,c=INK,lw=1.149,label=d["keys"][0])
    ax.plot(t,a,c="#d65d53",lw=.785,label=d["keys"][1])
    ax.set_xlim(t[0],t[-1]);ax.margins(y=.156);ax.legend(loc="upper right",fontsize=7.73,ncol=2)
    axis_names(ax,d,8.511);ax.spines[:].set_visible(True)
    moments=vector(d["moments"])
    for j,tm in enumerate(moments):
        x=(tm-t[0])/(t[-1]-t[0])
        q=ax.inset_axes([np.clip(x-.053,.001,.892),1.065,.106,.31]);drawing_board(q,70,57)
        if not artwork(q,d,j,[0,0,70,57]):
            demo_room(q,[0,0,70,57],"#5d5c62")
            ang=np.deg2rad(np.interp(tm,t,a))
            wire(q,[(7,11),(29,14),(29+33*np.cos(ang),14+33*np.sin(ang))],"#deb9a0",8.376,0)
            light_orb(q,29,14,4.422,"#149977")


def draw_hapticAgreement(ax,d,i):
    a=vector(d["measured"],"观测",2);b=vector(d["predictions"],"估计",2)
    if len(a)!=len(b):raise ValueError("请提供配对读数")
    avg=(a+b)/2;diff=b-a
    mu=np.mean(diff);w=d["k"]*np.std(diff,ddof=1)
    ax.scatter(avg,diff,fc="none",ec="#cf4d4e",s=6.873,lw=.448,alpha=.757)
    for j,val in enumerate((mu-w,mu,mu+w)):
        ax.axhline(val,c="#447cb9",ls="-" if j==1 else "--",lw=1.045)
        ax.annotate(f"{val:+.2f}",(.969,val),xycoords=("axes fraction","data"),xytext=(0,2.692),textcoords="offset points",ha="right",
            va="bottom",fontsize=7.942,bbox=dict(fc="#ffffffbc",ec="none",pad=.647))
    axis_names(ax,d,8.528);ax.spines[:].set_visible(True)
    ax.margins(y=.151)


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
    if source:=d.get("compare_from"):
        d.update(measured=spec[source]["actual"],predictions=spec[source]["predicted"])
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
    'hapticAgreement': draw_hapticAgreement,
    'hapticDevice': draw_hapticDevice,
    'hapticScenes': draw_hapticScenes,
    'hapticSequence': draw_hapticSequence,
}
EXAMPLE = sample_hapticSensors
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
