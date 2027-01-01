"""M08525  各国金牌预测分布箱线图
2025C  2514362  Figure 6  ·  PDF 9
比较十四队近五届金牌数的中位数、极差和均值。按各队历史均值从高到低排列。
横向并列十四个不同颜色箱体，按紫到青到黄渐变。深色中位线与淡黄星号分开表示中位和均值，离群点为红方，队码斜排在下方。
原图为预测分布，本例是 2008 至 2024 的五届实值。每箱只有五个点，不外推未来分布。箱须取 1.5 倍四分位距以内的最远观测。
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


ID = 'M08525'
SIZE = (9.52, 4.63)
FIELD = 'counts.4.3.0'
CHANGE = '+21'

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


def medal_cube(d):
    m=arr(d['counts'])
    if m.shape!=(len(d['codes']),len(d['years']),3) or np.any(m<0):raise ValueError('需要国家 × 届次 × 金银铜三列非负数据')
    return m


def rug_boxes(ax,groups,colorset,widths=.67,means=False,whis=1.5):
    bp=ax.boxplot(groups,widths=widths,patch_artist=True,showmeans=means,whis=whis,
        meanprops=dict(marker='x',markeredgecolor='#34485e',markersize=5,markeredgewidth=1),
        medianprops=dict(color='#303d4e',lw=1),flierprops=dict(marker='o',markerfacecolor='none',markersize=3,markeredgewidth=.65))
    for i,c in enumerate(colorset):
        bp['boxes'][i].set(facecolor=c,edgecolor=colors.to_rgb(c),alpha=.76)
        bp['fliers'][i].set(markeredgecolor=c)
        for k in ('caps','whiskers'):
            for shape in bp[k][2*i:2*i+2]:shape.set(color='#566470',lw=.7)
    return bp


def gold_boxes(f,d):
    v=medal_cube(d)[:,:,0]
    idx=np.argsort(-v.mean(1),kind='stable')
    a=axis(f,[.087,.207,.89,.682],'y',False)
    a.set_facecolor('#f8f9fb')
    bp=rug_boxes(a,v[idx].tolist(),mpl.colormaps['viridis'](np.linspace(.03,.96,len(idx))),.67)
    for l in bp['fliers']:l.set(marker='s',markerfacecolor='#c2221e',markeredgecolor='#9a2527')
    a.scatter(range(1,len(idx)+1),v[idx].mean(1),marker='*',s=62,c='#ffec7b',edgecolors='#4e423a',lw=.55,zorder=4,label='Mean')
    a.set_xticks(range(1,len(idx)+1),np.asarray(d['codes'])[idx],rotation=47,ha='right')
    a.set(ylabel='Gold medals',title='Gold medals per edition   ·   2008–2024',ylim=(-1,v.max()*1.09))
    a.legend(loc='upper right')
    return dict(teams=np.asarray(d['codes'])[idx],quartiles=np.percentile(v[idx],[25,50,75],axis=1),mean=v[idx].mean(1))

plot = gold_boxes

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
