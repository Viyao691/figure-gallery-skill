"""按 prepare.py 中的情景参数生成演示输入，涉及抽样时固定随机种子。
python prepare.py --root . --out data.json"""
import numpy as np
import json, re, sys, math, zipfile, io, datetime as dt, csv
from pathlib import Path
from collections import Counter


def scenarios(root,uid):
    rng=np.random.default_rng(int(uid[1:]))
    if uid=='M09193':
        x=rng.normal(0,1,(1100,10))
        opinions=.26*x+np.sqrt(1-.26**2)*rng.normal(0,1,x.shape)
        return dict(judge=x.round(4).tolist(),fan=opinions.round(4).tolist(),temperature=1.25)
    if uid=='M09195':
        return dict(weight=np.linspace(0,1,21).round(3).tolist(),tradeoff=2.15,choice=.7)
    if uid in ('M09157','M09145'):
        return dict(eliminated=(100*rng.beta(4.8,35,274)).round(4).tolist(),
                    remaining=(100*rng.beta(3.1,7.7,2504)).round(4).tolist(),bins=50)
    if uid=='M09023':
        return dict(cold=rng.lognormal(np.log(42),.38,10000).round(4).tolist(),
                    normal=np.maximum(1,rng.normal(745,55,10000)).round(4).tolist(),q=.05,bins=46)
    if uid=='M09026':
        x=np.linspace(.04,1,81)
        y=3.01+.225*(1-np.exp(-(x-.04)*19))+.153*x+.005*np.sin(6*np.pi*x)
        return dict(soc=x.round(6).tolist(),volts=y.round(6).tolist(),windows=[.2,.8],degree=8,
                    anchors=[.1,.2,.5,.8,.9])
    if uid=='M09116':
        return dict(years=np.linspace(10,100,121).tolist(),investment=np.linspace(0,30,81).tolist(),
                    rate=.0015,threshold=.78,levels=[.1,.3,.5,.7,.9])
    raise ValueError(uid)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description="生成图号 M09026 的绘图输入")
    p.add_argument("--root",type=Path,default=Path("."),help="输入文件所在目录，模拟图不读取外部文件")
    p.add_argument("--out",type=Path,default=Path("data.json"))
    opt=p.parse_args()
    data={**{'_figure': 'M09026', '_demo': True, '_source': 'simulation', 'canvas_in': [9.72, 4.91]},**scenarios(opt.root,'M09026')}
    with opt.out.open("x",encoding="utf-8") as stream:
        json.dump(data,stream,allow_nan=False,ensure_ascii=False,indent=2)
