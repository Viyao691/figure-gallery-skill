"""M03919  分位置呈现球员事件类型计数的热图
2020D  2008495  Figure 16  ·  PDF 14
分别查看守门、后卫、中场和前锋位置中每位球员的常见事件类型。以球员为行，事件子类为列。
四个矩阵底边对齐，行高和红色色标统一，不拉伸人少的组。每组保留八种最常见事件并直标次数，零值白底留空，列标签竖排。
来源为完整事件表的 EventSubType，以发起者编号的首字母分位置。列按各组事件频度排，不能跨组按列号比较。次数不等于每分钟发生率。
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


ID = 'M03919'
SIZE = (12.6, 5.4)
FIELD = 'groups.1.counts.1.3'
CHANGE = '+250'

def arr(value):
    x=np.asarray(value,dtype=float)
    if x.size<1 or not np.all(np.isfinite(x)):
        raise ValueError('数列不能为空，缺测需按该图说明显式处理')
    return x


def axis(fig,rect,grid=None,frame=True,**kwargs):
    ax=fig.add_axes(rect,**kwargs)
    if not frame and ax.name=='rectilinear':ax.spines[['top','right']].set_visible(False)
    if grid:ax.grid(True,axis=grid,color='#dde2e7',lw=.6,alpha=.8)
    return ax


def heat_labels(ax,M,im,fmt='.2f',pt=7,mask=None):
    for i,j in np.ndindex(M.shape):
        if mask is not None and mask[i,j]:continue
        v=M[i,j]
        if not np.isfinite(v):continue
        r,g,b,_=im.cmap(im.norm(v))
        ax.text(j,i,format(v,fmt),ha='center',va='center',color='white' if .2126*r+.7152*g+.0722*b<.51 else '#1f2733',fontsize=pt)


def vector_cells(ax,values,aspect='equal',**kwargs):
    """用以整数为中心的网格替代像素贴图，首行排在顶部。"""
    height,width=np.shape(values)
    xs=np.arange(width+1)-.5
    ys=np.arange(height+1)-.5
    cells=ax.pcolormesh(xs,ys,values,edgecolors='face',linewidth=.09,shading='flat',**kwargs)
    ax.set(xlim=(xs[0],xs[-1]),ylim=(ys[-1],ys[0]),aspect=aspect)
    return cells


def vector_key(fig,artist,**kwargs):
    """以矢量条带保存连续色标，便于放大或改色。"""
    cb=fig.colorbar(artist,**kwargs)
    if cb.solids is not None:
        cb.solids.set_rasterized(False)
        cb.solids.set_edgecolor('face')
        cb.solids.set_linewidth(.1)
    return cb


def position_events(f,d):
    groups=d['groups']
    maxrows=max(len(g['players'])for g in groups)
    vmax=max(arr(g['counts']).max()for g in groups)
    out={}
    for i,g in enumerate(groups):
        z=arr(g['counts']);nr,nc=z.shape
        a=axis(f,[.043+.224*i,.364,.188,.54*nr/maxrows])
        im=vector_cells(a,z,cmap='Reds',aspect='auto',vmin=0,vmax=vmax)
        heat_labels(a,z,im,'.0f',6.05,z==0)
        a.set_yticks(range(nr),g['players'],fontsize=6.7)
        a.set_xticks(range(nc),g['events'],rotation=90,fontsize=7.2)
        a.set_title(g['title'],fontsize=9)
        a.tick_params(length=0,pad=3);a.spines[:].set_visible(False)
        out[g['title']]=dict(n_players=nr,per_player=z.sum(1),per_type=z.sum(0))
    vector_key(f,im,cax=f.add_axes([.925,.364,.011,.54])).set_label('Event count')
    return out

plot = position_events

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
