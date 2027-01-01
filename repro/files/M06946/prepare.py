"""将自行取得且获准使用的 Problem_C_Data_Wordle.xlsx 放在 inputs 目录，按 prepare.py 的筛选和聚合规则制表。
python prepare.py --root "./inputs" --out data.json"""
import numpy as np
import json, re, sys, math, zipfile, io, datetime as dt, csv
from pathlib import Path
from collections import Counter


def wordle(root,uid):
    import pandas as pd
    path=root/'Problem_C_Data_Wordle.xlsx'
    w=pd.read_excel(path,header=1,usecols='B:M').dropna(how='all').sort_values('Date')
    w.columns=['date','id','word','reports','hard','one','two','three','four','five','six','fail']
    assert len(w)==359 and w.date.nunique()==359
    info={'dates':w.date.dt.strftime('%Y-%m-%d').tolist(),'reports':w.reports.tolist()}
    if uid in ('M07097','M07083'):
        letters=w.word.str.strip().str.lower()
        words=letters[letters.str.fullmatch('[a-z]{5}')]
        counts=[[int(sum(s[i]==letter for s in words)) for i in range(5)] for letter in 'abcdefghijklmnopqrstuvwxyz']
        return dict(letters=list('abcdefghijklmnopqrstuvwxyz'),position_counts=counts,words_used=len(words),
                    excluded=w.id[~letters.index.isin(words.index)].tolist())
    if uid in ('M07115','M07034','M07033'):
        info['hard']=w.hard.tolist()
    if uid in ('M07116','M07133','M07033','M06946'):
        info.update(tries=w.iloc[:,5:].values.tolist(),names=['1 try','2','3','4','5','6','X'])
    if uid=='M07065':info['cuts']=['2022-02-02','2022-05-29']
    if uid=='M07049':info['split']='2022-05-16'
    if uid=='M07119':info['window']=[143,191]
    if uid=='M07121':info.update(window=21,detail=[[14,43],[201,254]])
    return info

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description="生成图号 M06946 的绘图输入")
    p.add_argument("--root",type=Path,default=Path("."),help="输入文件所在目录，模拟图不读取外部文件")
    p.add_argument("--out",type=Path,default=Path("data.json"))
    opt=p.parse_args()
    data={**{'_figure': 'M06946', '_demo': False, '_source': 'attachment', 'canvas_in': [7.18, 8.25]},**wordle(opt.root,'M06946')}
    with opt.out.open("x",encoding="utf-8") as stream:
        json.dump(data,stream,allow_nan=False,ensure_ascii=False,indent=2)
