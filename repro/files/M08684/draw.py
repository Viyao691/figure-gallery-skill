"""M08684  七国最近五届夏季奥运奖牌数的重叠面积图
2025C  2524070  Figure 1  ·  PDF 3
对七个代表队逐一读出五届实绩的升降，固定观察方向，避免高值层遮住低值层。
等距前后放置七条由零起算的半透明面积带，按峰值从低到高向后排；年份横向，队码沿纵深，奖牌数垂直。边缘折线与各层同色加深，斜视角保留前沿。
以金银铜合计，不对奖牌类别加权。前后位置只区分队伍，不表示另一项连续测量，运行后输出逐队数值供核读。
独立重绘。先运行 python prepare.py --root "./inputs" --out data.json，再运行 python draw.py。
"""
import os, math, copy, json, argparse, datetime as dt, sys, re
from collections import Counter
from pathlib import Path
from statistics import NormalDist
import numpy as np
import matplotlib as mpl
from matplotlib import colors, patches, ticker, dates as mdates
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.path import Path as MplPath
from matplotlib.backends.backend_agg import FigureCanvasAgg

INK = '#263343'
COLS = ['#336aa3','#da6d45','#158377','#745595','#c69f31','#397eaf','#c04c70','#6b9353','#43496a','#a46a41']
FONT = ['Arial','DejaVu Sans','Microsoft YaHei'] if sys.platform=='win32' else ['DejaVu Sans']
STYLE = {'font.family':FONT,'font.size':9,'axes.titlesize':10,'axes.titlepad':7,
         'axes.labelsize':9,'axes.edgecolor':'#4d5760','axes.linewidth':.65,
         'axes.labelcolor':INK,'text.color':INK,'xtick.color':INK,'ytick.color':INK,
         'xtick.labelsize':8,'ytick.labelsize':8,'xtick.major.size':3,'ytick.major.size':3,
         'xtick.major.width':.6,'ytick.major.width':.6,'legend.fontsize':8,'legend.frameon':False,
         'legend.borderaxespad':.35,'pdf.fonttype':42,'svg.fonttype':'none',
         'lines.solid_capstyle':'round','axes.axisbelow':True,'axes.unicode_minus':True}


ID = 'M08684'
SIZE = (8.35, 5.4)
FIELD = 'counts.1.2.0'
CHANGE = '+17'

def arr(value):
    x=np.asarray(value,dtype=float)
    if x.size<1 or not np.all(np.isfinite(x)):
        raise ValueError('数列不能为空，缺测需按该图说明显式处理')
    return x


def medal_cube(d):
    m=arr(d['counts'])
    if m.shape!=(len(d['codes']),len(d['years']),3) or np.any(m<0):raise ValueError('需要国家 × 届次 × 金银铜三列非负数据')
    return m


def layered(f,d):
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    v=medal_cube(d).sum(2)
    x=arr(d['years']);order=np.argsort(v.max(1))
    palette=['#498144','#97a651','#e4c72c','#f6b928','#e68546','#a16230','#67513d']
    a=f.add_axes([.02,.106,.94,.88],projection='3d',proj_type='ortho')
    for j,i in enumerate(order):
        c=palette[j%len(palette)]
        verts=[(x[0],j,0),*[(xx,j,zz) for xx,zz in zip(x,v[i])],(x[-1],j,0)]
        a.add_collection3d(Poly3DCollection([verts],facecolors=c,edgecolors=c,alpha=.5,lw=.86))
        a.plot(x,np.full(len(x),j),v[i],color=c,lw=1.45)
    a.set(xlim=(min(x),max(x)),ylim=(-.2,len(order)-.8),zlim=(0,1.07*v.max()))
    a.set_xticks(x);a.set_yticks(range(len(order)),np.asarray(d['codes'])[order])
    a.set_box_aspect((1.6,1.12,.85),zoom=.98)
    a.view_init(25,-71);a.tick_params(labelsize=7.6,pad=.6)
    a.set_zlabel('Medals',labelpad=2)
    for xaxis in (a.xaxis,a.yaxis,a.zaxis):xaxis.pane.fill=False
    return dict(order=np.asarray(d['codes'])[order],totals=v)

plot = layered

def modified(data):
    """做一次可以还原的输入改动。只写新图，不会覆盖 data.json。"""
    out=copy.deepcopy(data)
    path=FIELD.split('.')
    dst=out
    for part in path[:-1]:
        dst=dst[int(part) if part.isdigit() else part]
    last=int(path[-1]) if path[-1].isdigit() else path[-1]
    before=dst[last]
    if CHANGE=='sign':
        matrix=np.array(before,dtype=float)
        matrix[0,:]*=-1
        matrix[:,0]*=-1
        dst[last]=matrix.tolist()
    elif CHANGE=='reverse':dst[last]=before[::-1]
    elif CHANGE=='swap':dst[last]=2 if before==1 else 1
    elif CHANGE=='invert':dst[last]=1-before
    elif CHANGE.startswith('='):dst[last]=float(CHANGE[1:])
    elif CHANGE.startswith('*'):dst[last]=before*float(CHANGE[1:])
    elif CHANGE.startswith(('+','-')):dst[last]=before+json.loads(CHANGE.lstrip('+'))
    else:raise ValueError('未知的试改方式')
    if dst[last]==before:raise ValueError('请另选一个能改变示例的值')
    out['_trial']=True
    return out

def render(data):
    if data.get('_figure')!=ID:raise ValueError('输入与图号不匹配')
    if type(data.get('_demo')) is not bool:raise ValueError('请保留 _demo 布尔标记')
    json.dumps(data,allow_nan=False)
    size=data.get('canvas_in',SIZE)
    if len(size)!=2 or not all(1<=n<=32 for n in size):raise ValueError('请以英寸给出合理画幅')
    with mpl.rc_context(STYLE):
        fig=Figure(figsize=size,facecolor='white')
        result=plot(fig,data)
        for j,ax in enumerate(fig.axes):
            ax.set_gid(ID+'-view-'+str(j+1))
        if data.get('_trial'):mark='INPUT TEST'
        elif data['_demo']:mark='SIMULATED DATA'
        elif data.get('_source')=='attachment':mark='CONTEST DATA'
        elif data.get('_source')=='label':mark='FIGURE LABELS'
        else:mark=''
        if mark:
            fig.text(.99,.012,f'{ID}   /   {mark}',ha='right',va='bottom',fontsize=6.4,color='#647385')
        return fig,result

def main():
    cmd=argparse.ArgumentParser(description=__doc__.splitlines()[0])
    cmd.add_argument('--data',type=Path,default=Path(__file__).resolve().with_name('data.json'))
    cmd.add_argument('--out',type=Path,default=Path('figures'))
    cmd.add_argument('--format',nargs='+',choices=('svg','pdf','png'),default=['svg','pdf','png'])
    cmd.add_argument('--probe',action='store_true',help='只试改一个字段，另存图和输入')
    cmd.add_argument('--dpi',default=300,type=int)
    a=cmd.parse_args()
    if not 48<=a.dpi<=1200:cmd.error('dpi 应在 48 至 1200 之间')
    if not a.data.is_file():cmd.error('请先按 prepare.py 开头的说明生成输入，或用 --data 指定已准备的文件')
    data=json.loads(a.data.read_text(encoding='utf-8-sig'))
    if a.probe:data=modified(data)
    name=ID+('_probe' if a.probe else '_demo' if data.get('_demo') else '')
    with mpl.rc_context({**STYLE,'svg.hashsalt':ID}):
        fig,metrics=render(data)
        a.out.mkdir(parents=True,exist_ok=True)
        for ext in a.format:
            p=a.out/(name+'.'+ext)
            meta=({"Date":None,"Creator":None} if ext=="svg" else
                  {"CreationDate":None,"ModDate":None,"Creator":None,"Producer":None} if ext=="pdf" else {"Software":None})
            fig.savefig(p,metadata=meta,dpi=a.dpi)
            print(p)
        (a.out/(name+'_values.json')).write_text(json.dumps(metrics,ensure_ascii=False,allow_nan=False,
            indent=2,default=lambda x:x.tolist()),encoding='utf8')
        if a.probe:(a.out/(name+'_input.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')

if __name__=='__main__':
    main()
