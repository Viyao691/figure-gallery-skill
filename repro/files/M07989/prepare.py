"""将自行取得且获准使用的 Problem_D_Great_Lakes.xlsx 放在 inputs 目录，按 prepare.py 的筛选和聚合规则制表。
python prepare.py --root "./inputs" --out data.json"""
import numpy as np
import json, re, sys, math, zipfile, io, datetime as dt, csv
from pathlib import Path
from collections import Counter


def lakes(root,uid):
    import pandas as pd
    x=pd.ExcelFile(root/'Problem_D_Great_Lakes.xlsx')
    def read_sheet(sheet):
        tab=x.parse(sheet,header=None)
        sub=tab[pd.to_numeric(tab.iloc[:,0],errors='coerce').between(1900,2030)]
        if len(sub)==0:raise ValueError(sheet)
        a=sub.iloc[:,1:13].apply(pd.to_numeric,errors='coerce')
        return pd.Series(a.to_numpy().ravel(),index=[int(y)*100+i for y in sub.iloc[:,0] for i in range(1,13)])
    data=pd.concat([read_sheet(n).rename(n) for n in x.sheet_names],axis=1).sort_index()
    if uid=='M07989':
        level=data.loc[201701:201712,'Lake Ontario']
        return dict(months=level.index.tolist(),level=level.tolist())
    if uid=='M07950':
        t=data.dropna()
        return dict(names=['Superior','St. Mary’s','Michigan–Huron','St. Clair R.','St. Clair L.','Detroit','Erie','Niagara','Ontario','Ottawa','St. Lawrence'],
                    months=t.index.tolist(),matrix=t.values.tolist())
    m=data.iloc[:,[0,1,2]].dropna()
    return dict(months=m.index.tolist(),upstream=m.iloc[:,0].tolist(),flow=m.iloc[:,1].tolist(),downstream=m.iloc[:,2].tolist())

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description="生成图号 M07989 的绘图输入")
    p.add_argument("--root",type=Path,default=Path("."),help="输入文件所在目录，模拟图不读取外部文件")
    p.add_argument("--out",type=Path,default=Path("data.json"))
    opt=p.parse_args()
    data={**{'_figure': 'M07989', '_demo': False, '_source': 'attachment', 'canvas_in': [8.76, 4.36]},**lakes(opt.root,'M07989')}
    with opt.out.open("x",encoding="utf-8") as stream:
        json.dump(data,stream,allow_nan=False,ensure_ascii=False,indent=2)
