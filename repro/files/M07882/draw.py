"""M07882  比赛进程散点、分段标记与边缘分布
2024C  2409404  Figure 5  ·  PDF 9
在真实比赛秒数上比较双方最近 21 分的领先幅度。每个点按这一分的得主选择一套颜色。
绿、蓝两套顺序色映射同一数值域，右侧并排放两根等高色条。盘界用橙虚线，零差用红虚线，点不连线，留出决胜段的极值。
纵坐标为滚动的甲方得分减乙方得分，不是原队估计的潜在动量。逐分横轴用 elapsed_time，零线代表最近窗口打平。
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


ID = 'M07882'
SIZE = (9.32, 4.43)
FIELD = 'window'
CHANGE = '+8'

def axis(fig,rect,grid=None,frame=True,**kwargs):
    ax=fig.add_axes(rect,**kwargs)
    if not frame and ax.name=='rectilinear':ax.spines[['top','right']].set_visible(False)
    if grid:ax.grid(True,axis=grid,color='#dde2e7',lw=.6,alpha=.8)
    return ax


def arr(value):
    x=np.asarray(value,dtype=float)
    if x.size<1 or not np.all(np.isfinite(x)):
        raise ValueError('数列不能为空，缺测需按该图说明显式处理')
    return x


def match_rows(d):
    elapsed=arr(d['elapsed']);win=arr(d['winner']);sets=arr(d['sets'])
    if len(elapsed)!=len(win) or len(sets)!=len(win) or np.any(np.diff(elapsed)<0) or not np.isin(win,[1,2]).all():
        raise ValueError('逐分记录顺序或胜方编码有误')
    return elapsed,win,sets


def rolling(y,n):
    n=int(n)
    c=np.insert(np.cumsum(arr(y)),0,0.)
    idx=np.arange(len(y))+1
    return (c[idx]-c[np.maximum(0,idx-n)])/np.minimum(idx,n)


def vector_key(fig,artist,**kwargs):
    """以矢量条带保存连续色标，便于放大或改色。"""
    cb=fig.colorbar(artist,**kwargs)
    if cb.solids is not None:
        cb.solids.set_rasterized(False)
        cb.solids.set_edgecolor('face')
        cb.solids.set_linewidth(.1)
    return cb


def elapsed_points(f,d):
    t,w,s=match_rows(d)
    n=d['window'];seq=np.where(w==1,1,-1);end=np.arange(len(seq))+1
    y=rolling(seq,n)*np.minimum(n,end)
    a=axis(f,[.09,.162,.66,.76],'both')
    for j in np.flatnonzero(np.diff(s)):a.axvline((t[j]+t[j+1])/2,c='#f3aa38',lw=1.1,ls='--')
    a.axhline(0,c='#cf3632',lw=1,ls='--')
    v=max(abs(y))+1
    for i,c in enumerate(('Greens','Blues')):
        mask=w==i+1
        cmap=colors.LinearSegmentedColormap.from_list(c,mpl.colormaps[c](np.linspace(.27,1,128)))
        sc=a.scatter(t[mask],y[mask],s=16,c=y[mask],cmap=cmap,vmin=-v,vmax=v,edgecolor='none',zorder=5)
        cb=vector_key(f,sc,cax=f.add_axes([.78+.111*i,.184,.017,.709]))
        cb.set_label(['Alcaraz','Djokovic'][i])
    a.set(xlabel='Elapsed time (seconds)',ylabel='Net points for player 1',ylim=(-v,v),xlim=(-140,t.max()+150))
    return dict(seconds=t.max(),max_lead=y.max(),min_lead=y.min(),last=y[-1],n=len(w))

plot = elapsed_points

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
