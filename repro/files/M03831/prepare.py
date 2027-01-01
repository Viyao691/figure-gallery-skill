"""将自行取得且获准使用的 Problem_C_Data.zip 放在 inputs 目录，按 prepare.py 的筛选和聚合规则制表。
python prepare.py --root "./inputs" --out data.json"""
import numpy as np
import json, re, sys, math, zipfile, io, datetime as dt, csv
from pathlib import Path
from collections import Counter


def reviews(root,uid):
    import pandas as pd
    out=[]
    with zipfile.ZipFile(root/'Problem_C_Data.zip') as z:
        for product in ['hair_dryer','microwave','pacifier']:
            data=z.read(next(p for p in z.namelist() if p.endswith(product+'.tsv')))
            df=pd.read_csv(io.BytesIO(data),sep='\t',quoting=csv.QUOTE_NONE,encoding='utf-8',encoding_errors='replace',
                           usecols=['star_rating','review_date','helpful_votes'])
            if uid=='M03857':
                month=pd.to_datetime(df.review_date,errors='raise').dt.to_period('M')
                counts=pd.crosstab(month,df.star_rating).reindex(index=pd.period_range(month.min(),month.max(),freq='M'),columns=range(1,6)).fillna(0)
                out.append(dict(name=product,start=str(month.min()),counts=counts.astype(int).values.tolist()))
            else:
                out.append(dict(name=product,counts=df.star_rating.value_counts().reindex(range(1,6),fill_value=0).tolist(),
                                votes=df.groupby('star_rating').helpful_votes.sum().reindex(range(1,6),fill_value=0).tolist()))
    return dict(products=out)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description="生成图号 M03831 的绘图输入")
    p.add_argument("--root",type=Path,default=Path("."),help="输入文件所在目录，模拟图不读取外部文件")
    p.add_argument("--out",type=Path,default=Path("data.json"))
    opt=p.parse_args()
    data={**{'_figure': 'M03831', '_demo': False, '_source': 'attachment', 'canvas_in': [11.15, 3.58]},**reviews(opt.root,'M03831')}
    with opt.out.open("x",encoding="utf-8") as stream:
        json.dump(data,stream,allow_nan=False,ensure_ascii=False,indent=2)
