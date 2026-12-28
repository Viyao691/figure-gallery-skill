"""S74 · 甲虫机器人的抓取与控制
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13488934/figure/F1/

python S74.py --write-example demo.json
python S74.py --data demo.json --out result --format svg pdf png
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
ID = 'S74'
SEED = 1074
PALETTE = ['#FDD7B6', '#D59B86', '#683D03', '#966958']
SIZE = (11.48, 6.446)
PANELS = [
    ('a', 'deviceSketch', (0.006, 0.352, 0.656, 0.633)),
    ('b', 'deviceGrip', (0.699, 0.369, 0.292, 0.598)),
    ('c', 'stepIcons', (0.012, 0.024, 0.628, 0.285)),
    ('d', 'gestureBoard', (0.676, 0.031, 0.313, 0.277)),
]
MARKS = [[0.005, 0.994], [0.675, 0.994], [0.004, 0.337, 'D'], [0.657, 0.328, 'E']]
DESIGN = {'font': 7.92, 'letter': 10.773}


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def sample_gripStages(rng):
    doc = dict(a=dict(angles=[-71, 4, 42], headings=['Reference', 'Mechanism', 'Camera', 'Joint', 'Control'], parts=['Frame', 'Hinge', 'Pad', 'Cable']), b=dict(assets=media_slots(['Grip view', 'Open palm', 'Closed palm']), heading='Gesture modes'), c=dict(assets=media_slots(['Pose ' + k for k in 'ABCD']), turns=[0, -18, 15, 0], labels=['Forward', 'Right', 'Left', 'Grip']), d=dict(labels=['Gesture', 'User', 'Link', 'Controller', 'Sensor', 'Actuator', 'Feedback']))
    return doc


def demo_gripper(ax,x,y,r,deg,z=2.34):
    theta=np.deg2rad(deg)
    q=np.array([[np.cos(theta),np.sin(theta)],[-np.sin(theta),np.cos(theta)]])
    def pt(a,b):return np.array([a,b]) @ q*r+[x,y]
    for s in [-1,1]:
        for h in [-.521,0,.477]:
            wire(ax,[pt(0,h),pt(s*.756,h),pt(s*.894,h-.157)],"#333233",r*.113,0,z=z)
            light_orb(ax,*pt(s*.676,h),.064*r,"#e6aa45",z=z+.061)
        wire(ax,[pt(.24*s,.49),pt(.41*s,1.18),pt(.25*s,1.357)],"#8a6924",r*.128,0,z=z+.026)
    p=np.array([pt(a,b) for a,b in [(-.514,-.792),(.514,-.792),(.514,.742),(-.514,.742)]])
    shape_fill(ax,p,"#252832",INK,.662,z+.19)
    for k in range(4):wire(ax,[pt(-.414,-.577+k*.306),pt(.418,-.577+k*.306)],"#464948",r*.156,0,z=z+.241)
    light_orb(ax,*pt(0,.624),.143*r,"#233558",z=z+.32)


def demo_palm(ax,x,y,r,closed=False,z=2.236):
    plate_rect(ax,[x-r*.42,y,r*.837,r*.774],fc="#efc6aa",ec="#bc836a",r=.217*r,z=z)
    for j in range(4):
        a=x+(j-1.5)*.213*r
        b=y+r*.623;c=.357 if closed else .734
        wire(ax,[(a,b),(a+(j-1.5)*r*.045,b+r*c*(1-.137*abs(j-1)))],"#e5b696",r*.131,0,z=z+.052)
    wire(ax,[(x-.284*r,y+r*.224),(x-.717*r,y+.791*r)],"#e4b599",r*.176,0,z=z+.102)
    plate_rect(ax,[x-r*.38,y-.318*r,r*.751,r*.413],fc="#222429",ec=INK,r=r*.06,z=z+.162)


def draw_deviceSketch(ax,d,i):
    drawing_board(ax,396,215)
    for j,(x,y) in enumerate([(46,201),(191,202),(331,176),(216,66),(349,59)]):sheet_note(ax,x,y,d["headings"][j],8.964)
    demo_gripper(ax,52,139,32,0)
    demo_gripper(ax,193,133,49,d["angles"][0])
    plate_rect(ax,[296,98,87,69],fc="#e0e0df",ec="#bcbebf",r=-1,z=.861)
    demo_gripper(ax,340,128,21,d["angles"][1])
    demo_palm(ax,349,14,31,True)
    wire(ax,[(309,109),(291,76)],"#6283b3",1.028,8.6,bend=.386)
    wire(ax,[(380,68),(373,111)],"#6283b3",1.052,8.59,bend=.414)
    for j,tone in enumerate(["#548b3e","#dc912c","#911d37","#507ba7"]):
        a=69-j*14
        light_orb(ax,12,a,3.531,tone)
        sheet_note(ax,22,a,d["parts"][j],7.72,ha="left")
    wire(ax,[(106,85),(135,24),(205,48)],"#695441",3.894,0)
    wire(ax,[(111,89),(136,31),(206,55)],"#c4c3bf",3.221,0)
    tile_stack(ax,[222,17,69,36],["#94928a","#e1c33d"],.319,5)


def draw_deviceGrip(ax,d,i):
    drawing_board(ax,165,193)
    for j,box in enumerate([[1,109,163,83],[1,0,78,86],[86,0,78,86]]):
        if not artwork(ax,d,j,box):
            if j==0:
                wire(ax,[(24,142),(79,126),(150,131)],"#efc6ab",23.134,0,z=1.46)
                demo_gripper(ax,83,153,23,62)
            else:demo_palm(ax,40 if j==1 else 129,16,47,j==2)
        if j==1:panel_stamp(ax,1,100,"C",9.78)
    sheet_note(ax,84,97,d["heading"],8.689)


def draw_stepIcons(ax,d,i):
    drawing_board(ax,369,94)
    for j,ang in enumerate(d["turns"]):
        x=4+91*j
        if not artwork(ax,d,j,[x,1,86,76]):demo_gripper(ax,x+44,35,28.239,ang)
        sheet_note(ax,x+43,86,d["labels"][j],8.934)


def draw_gestureBoard(ax,d,i):
    drawing_board(ax,182,94)
    for j,(x,y,w) in enumerate([(2,68,45),(2,13,45),(61,69,45),(61,40,55),(132,69,47),(132,40,47),(61,13,55)]):
        plate_rect(ax,[x,y,w,19],d["labels"][j],"#dce6f0" if j!=5 else "#f9dc53",INK,7.321,lw=.627)
    for a,b in [[(47,77),(61,77)],[(84,69),(84,59)],[(116,50),(132,50)],[(155,69),(155,59)],[(91,40),(91,32)],[(61,22),(47,22)]]:
        wire(ax,[a,b],INK,.738,4.936)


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


DRAW = {
    'deviceGrip': draw_deviceGrip,
    'deviceSketch': draw_deviceSketch,
    'gestureBoard': draw_gestureBoard,
    'stepIcons': draw_stepIcons,
}
EXAMPLE = sample_gripStages
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
