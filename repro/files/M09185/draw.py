"""M09185  裁判和观众模型的 SHAP 贡献对照
2026C  2607060  Figure 9  ·  PDF 18
用年龄、赛季、首周评分离散度和评委人数解释首周均分和最终名次百分位，比较两种输出的特征贡献。
左右各四行。每个点横坐标为线性项贡献，按相同横坐标分箱后在纵向错开，低值蓝高值红。两窗共享行顺序且各有细零线、渐变色条和模型名。
原页用 XGBoost SHAP。本例重拟合两个含截距的线性模型，以 βⱼ(xⱼ−均值) 为可加贡献。右侧使用名次，不推断未观测的观众票数。核对贡献和加基准等于拟合值。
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


ID = 'M09185'
SIZE = (9.9, 4.74)
FIELD = 'age.42'
CHANGE = '+29'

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


def vector_key(fig,artist,**kwargs):
    """以矢量条带保存连续色标，便于放大或改色。"""
    cb=fig.colorbar(artist,**kwargs)
    if cb.solids is not None:
        cb.solids.set_rasterized(False)
        cb.solids.set_edgecolor('face')
        cb.solids.set_linewidth(.1)
    return cb


def bee(f,d):
    X=np.column_stack([arr(d[k]) for k in ['age','season','first_sd','first_judges']])
    names=['Age','Season','Score spread','Judges']
    C=X-X.mean(axis=0);out={}
    for j,(target,label)in enumerate([('first_mean','Week 1 mean'),('final_percentile','Final percentile')]):
        y=arr(d[target]);beta=np.linalg.lstsq(C,y-y.mean(),rcond=None)[0]
        impact=C*beta
        a=axis(f,[.133+.463*j,.172,.306,.672],'y',False)
        a.axvline(0,c='#677582',lw=.95)
        lim=abs(impact).max()*1.1
        cmap=colors.LinearSegmentedColormap.from_list('value',['#0184fe','#8345c8','#fd0058'])
        for row,v in enumerate(impact.T):
            z=(X[:,row]-X[:,row].min())/max(np.ptp(X[:,row]),1e-9)
            bins=np.round(v/lim*45)
            offsets=np.zeros(len(v))
            for k in np.unique(bins):
                idx=np.flatnonzero(bins==k)
                if len(idx)>1:offsets[idx]=np.linspace(-1,1,len(idx))*min(.32,.014*len(idx))
            dots=a.scatter(v,row+offsets,s=8,c=z,cmap=cmap,vmin=0,vmax=1,lw=0,alpha=.81)
        a.set_yticks(range(len(names)),names,fontsize=7.5)
        a.set(xlim=(-lim,lim),ylim=(3.55,-.61),title=label,xlabel='Linear contribution')
        cb=vector_key(f,dots,cax=f.add_axes([.446+.463*j,.184,.013,.652]))
        cb.set_ticks([0,1],labels=['Low','High']);cb.ax.tick_params(labelsize=7)
        out[target]=dict(coefficients=beta,mean_abs=np.abs(impact).mean(0),base=y.mean(),reconstruction_error=abs(impact.sum(1)-C@beta).max())
    return out

plot = bee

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
