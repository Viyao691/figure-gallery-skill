"""在 inputs 目录自备 2022_Problem_C_DATA.zip，或提供其中解出的 BCHAIN-MKPRU.csv 和 LBMA-GOLD.csv。
python prepare.py --root "./inputs" --out data.json"""
import numpy as np
import json, re, sys, math, zipfile, io, datetime as dt, csv
from pathlib import Path
from collections import Counter


def prices(root,uid):
    import pandas as pd
    def series(name):
        f=next(root.rglob(name),None)
        if f:
            raw=pd.read_csv(f)
        else:
            with zipfile.ZipFile(root/'2022_Problem_C_DATA.zip') as z:
                raw=pd.read_csv(io.BytesIO(z.read(next(s for s in z.namelist() if s.endswith(name)))))
        t=pd.to_datetime(raw.iloc[:,0],format='%m/%d/%y')
        valid=raw.iloc[:,1].notna()
        return {'dates':t[valid].dt.strftime('%Y-%m-%d').tolist(),'usd':raw.iloc[:,1][valid].tolist(),
                'missing':int((~valid).sum())}
    if uid in ('M06062','M06071'):return {**series('BCHAIN-MKPRU.csv'),'window':50}
    if uid in ('M06068','M06089'):return {**series('LBMA-GOLD.csv'),'window':10}
    return dict(btc=series('BCHAIN-MKPRU.csv'),gold=series('LBMA-GOLD.csv'),max_lag=30)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description="生成图号 M06071 的绘图输入")
    p.add_argument("--root",type=Path,default=Path("."),help="输入文件所在目录，模拟图不读取外部文件")
    p.add_argument("--out",type=Path,default=Path("data.json"))
    opt=p.parse_args()
    data={**{'_figure': 'M06071', '_demo': False, '_source': 'attachment', 'canvas_in': [8.56, 4.18]},**prices(opt.root,'M06071')}
    with opt.out.open("x",encoding="utf-8") as stream:
        json.dump(data,stream,allow_nan=False,ensure_ascii=False,indent=2)
