"""M09378  比赛形式按赛季和周次变化的分格热图
2026C  2627711  Figure 4  ·  PDF 9
沿同一周次横读各季的淘汰安排。末周、无节目和多次淘汰分别编码。
赛季按时间从左到右，周次自上而下。浅灰表示正常，蓝色无淘汰，红色双淘汰，橙色为三人及以上，明黄表示末周，白格表示无节目。白色细缝间隔，图例置底。
以 results 明示的淘汰周计数。用最后一个有正评分的周作为末周，退出记录不等于淘汰。末周颜色优先，格内数字仍保留淘汰数。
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


ID = 'M09378'
SIZE = (10.6, 3.94)
FIELD = 'weeks.4.eliminated.2'
CHANGE = '+2'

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


def keybox(ax,items,**kwargs):
    handles=[patches.Patch(facecolor=c,label=t)for t,c in items]
    return ax.legend(handles=handles,**kwargs)


def vector_cells(ax,values,aspect='equal',**kwargs):
    """用以整数为中心的网格替代像素贴图，首行排在顶部。"""
    height,width=np.shape(values)
    xs=np.arange(width+1)-.5
    ys=np.arange(height+1)-.5
    cells=ax.pcolormesh(xs,ys,values,edgecolors='face',linewidth=.09,shading='flat',**kwargs)
    ax.set(xlim=(xs[0],xs[-1]),ylim=(ys[-1],ys[0]),aspect=aspect)
    return cells


def schedules(f,d):
    n=len(d['weeks'])
    active=arr([g['active'] for g in d['weeks']])
    out=arr([g['eliminated']for g in d['weeks']])
    code=np.where(active>0,np.minimum(out+1,4),0).astype(int)
    last=[]
    for i,row in enumerate(active):
        if not np.any(row>0):raise ValueError('空赛季')
        j=np.flatnonzero(row>0)[-1];code[i,j]=5;last.append(int(j+1))
    palette=['#ffffff','#9ad6f6','#e4e5e6','#f34850','#ffa252','#ffe300']
    a=axis(f,[.059,.222,.921,.639])
    vector_cells(a,code.T,aspect='auto',cmap=colors.ListedColormap(palette),vmin=-.5,vmax=5.5)
    for i,j in np.argwhere(active>0):
        a.text(i,j,str(int(out[i,j])),ha='center',va='center',fontsize=6.25,c='#48535a')
    a.set_xticks(range(n),d['seasons'],fontsize=7)
    a.set_yticks(range(active.shape[1]),np.arange(active.shape[1])+1,fontsize=7)
    a.xaxis.tick_top();a.tick_params(length=0);a.set_ylabel('Week')
    a.set_xticks(np.arange(n+1)-.5,minor=True);a.set_yticks(np.arange(active.shape[1]+1)-.5,minor=True)
    a.grid(which='minor',color='white',lw=.94);a.spines[:].set_visible(False);a.tick_params(which='minor',length=0)
    labels=['No show','No exit','One exit','Two exits','Three or more','Final week']
    keybox(a,list(zip(labels,palette)),ncol=6,bbox_to_anchor=(.5,-.107),loc='upper center',fontsize=7.7,columnspacing=1.5)
    f.text(.52,.948,f'Competition format across {n} seasons',ha='center',weight='bold',fontsize=11)
    return dict(active_weeks=(active>0).sum(),coded_exit_events=out.sum(),finals=last,weekly_counts=out)

plot = schedules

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
