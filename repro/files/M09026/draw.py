"""M09026  开路电压与曲线斜率按荷电状态分区
2026A  2612473  Figure 2  ·  PDF 12
第一幅用同一组演示电压拟合八次多项式，第二幅计算其关于单位荷电比例的导数。判断变化最陡的位置。
背景同步分为粉红、浅薄荷、粉红三段，按 20% 和 80% 切开。电压曲线蓝，指定点用黑圆和白底标签；导数红，填充至零线，黄色框箭头指出有效区间的最大斜率。
合成的电压序列仅用于版式测试。横轴显示百分数，求导以 0 至 1 的比例为单位。保留低于 4% 的未观测区为空白，不外推。
独立重绘。先运行 python prepare.py --root . --out data.json，再运行 python draw.py。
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


ID = 'M09026'
SIZE = (9.72, 4.91)
FIELD = 'degree'
CHANGE = '-3'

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


def soc(f,d):
    x=arr(d['soc']);y=arr(d['volts']);n=int(d['degree'])
    if not (len(y)==len(x)>n>0) or np.any(np.diff(x)<=0):raise ValueError('输入维度或拟合次数不合法')
    poly=np.polynomial.Polynomial.fit(x,y,n)
    t=np.linspace(x[0],x[-1],810);z=poly(t);s=poly.deriv()(t)
    rmse=(np.mean((poly(x)-y)**2)**.5)*1000
    f.text(.515,.948,'Open-circuit voltage and slope',ha='center',weight='bold',fontsize=12)
    for j,title in enumerate([f'(a)  Polynomial fit, degree {n}','(b)  Slope variation']):
        a=axis(f,[.088+j*.489,.172,.394,.633],'both')
        edges=[0,*d['windows'],1]
        for u,v,col in zip(edges,edges[1:],['#f7d1cd','#e1f4e9','#f7d1cd']):a.axvspan(100*u,100*v,fc=col,lw=0,zorder=0)
        a.set(xlim=(0,100),title=title,xlabel='State of charge (%)')
        if not j:
            a.plot(100*t,z,color='#288ec0',lw=2.4)
            a.set(ylabel='Open-circuit voltage (V)',ylim=(y.min()-.028,y.max()+.37*np.ptp(y)))
            for i,xv in enumerate(d['anchors']):
                point=poly(xv)
                a.scatter(100*xv,point,c='black',s=23,zorder=4)
                a.annotate(f'{point:.2f} V',(100*xv,point),xytext=(0,8 if i%2==0 else 23),textcoords='offset points',ha='center',fontsize=7,
                           bbox=dict(fc='white',ec='#50585c',lw=.55,boxstyle='round,pad=.25'))
            a.text(.025,.941,f'RMSE  {rmse:.2f} mV',transform=a.transAxes,fontsize=7.4,
                   bbox=dict(fc='#fffde5',ec='#eeb44d',lw=.65))
        else:
            a.plot(100*t,s,color='#c44534',lw=2)
            a.fill_between(100*t,s,0,color='#e77d6b',alpha=.36)
            a.axhline(0,color='#726358',lw=.8,ls='--')
            i=np.argmax(s);a.scatter(100*t[i],s[i],c='black',s=35,zorder=3)
            a.annotate(f'Max slope  {s[i]:.2f} V / SOC',(100*t[i],s[i]),xytext=(18,-24),textcoords='offset points',fontsize=8,
                       bbox=dict(fc='#fff09b',ec='#333330',lw=.65,boxstyle='round,pad=.3'),arrowprops=dict(arrowstyle='->',color=INK))
            a.set(ylabel='Slope (V per unit SOC)')
    return dict(rmse_mv=rmse,max_slope=s.max(),at_soc=t[s.argmax()],degree=n)

plot = soc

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
