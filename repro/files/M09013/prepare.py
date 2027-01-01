"""在 inputs 目录自备 M09013.json。以 JSON 对象保存，数组按同一下标对齐。names、low、high 分别为 6 项名称、低参数续航秒数、高参数续航秒数。baseline 为参考秒数，baseline_note 为非空文字，说明基线依据与不确定性。
python prepare.py --root "./inputs" --out data.json"""
import numpy as np
import json, re, sys, math, zipfile, io, datetime as dt, csv
from pathlib import Path
from collections import Counter


def caption(root, uid):
    """Read aligned arrays from an independently supplied figure-label JSON."""
    path = root / (uid + ".json")
    source = json.loads(path.read_text(encoding="utf-8-sig"))
    keys = ('low', 'high')
    count = 6
    if not isinstance(source, dict):
        raise ValueError("请提供 JSON 对象")
    def numeric(x):
        return type(x) in (int, float) and math.isfinite(x)
    names = source.get("names")
    if not isinstance(names, list) or len(names) != count or not all(isinstance(x, str) and x.strip() for x in names):
        raise ValueError(f"names 应为 {count} 项非空名称")
    if len(set(s.strip() for s in names)) != count:
        raise ValueError("请区分同名项目")
    result = {"names": names}
    for key in keys:
        v = source.get(key)
        if not isinstance(v, list) or len(v) != count or not all(numeric(x) for x in v):
            raise ValueError(f"{key} 应为 {count} 项有限数值，与 names 严格对齐")
        if key in ("low", "high", "halfwidth") and min(v) < 0:
            raise ValueError(f"{key} 不允许负值")
        result[key] = v
    b, note = source.get("baseline"), source.get("baseline_note")
    if not numeric(b) or b < 0 or not isinstance(note, str) or not note.strip():
        raise ValueError("请提供非负参考秒数 baseline 和文字依据 baseline_note")
    result.update(baseline=b, baseline_note=note)
    return result

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description="生成图号 M09013 的绘图输入")
    p.add_argument("--root",type=Path,default=Path("."),help="输入文件所在目录，模拟图不读取外部文件")
    p.add_argument("--out",type=Path,default=Path("data.json"))
    opt=p.parse_args()
    data={**{'_figure': 'M09013', '_demo': False, '_source': 'label', 'canvas_in': [8.65, 5.03]},**caption(opt.root,'M09013')}
    with opt.out.open("x",encoding="utf-8") as stream:
        json.dump(data,stream,allow_nan=False,ensure_ascii=False,indent=2)
