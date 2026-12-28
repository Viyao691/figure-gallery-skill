"""Independent plotting demonstration using synthetic observations.
Edit data.json, keep its units and dimensions consistent, then run python draw.py.
Set "_demo" to false only after replacing the complete demonstration dataset.
"""
import json
from pathlib import Path
from math import *
from xml.etree.ElementTree import Element, SubElement, ElementTree

BASE = Path(__file__).resolve().parent
data = json.loads((BASE / "data.json").read_text(encoding="utf-8-sig"))
ink, slate, grid = "#162e4c", "#536b85", "#dce6f0"
blue, orange, teal = "#226aca", "#d96030", "#118981"
svg = Element("svg", xmlns="http://www.w3.org/2000/svg", width="960", height="540",
              viewBox="0 0 960 540", **{"font-family": "Arial, sans-serif"})
SubElement(svg, "title").text = data["title"]


def num(value):
    return str(round(value, 3)) if isinstance(value, float) else str(value)


def shape(tag, **attrs):
    return SubElement(svg, tag, {k.replace("_", "-"): num(v) for k, v in attrs.items()})


def rect(x, y, w, h, color, **options):
    return shape("rect", x=x, y=y, width=w, height=h, fill=color, **options)


def circle(x, y, r, color, **options):
    return shape("circle", cx=x, cy=y, r=r, fill=color, **options)


def path(d, color="none", width=1, fill="none", **options):
    return shape("path", d=d, fill=fill, stroke=color, stroke_width=width, **options)


def line(x1, y1, x2, y2, color=grid, width=1, **options):
    return shape("line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color, stroke_width=width, **options)


def text(x, y, content, size=17, color=ink, align="start", weight=400, **options):
    shape("text", x=x, y=y, fill=color, font_size=size, text_anchor=align,
          font_weight=weight, **options).text = str(content)


rect(0, 0, 960, 540, "white")
text(26, 41, data["title"], 29, weight=700)
if data.get("_demo", True):
    text(934, 38, "SIMULATED DATA", 14, slate, "end", 600)
line(26, 60, 934, 60)

# Input matrices share a dimension. Rows of the first denote sources;
# columns of the second denote end uses. Each district conserves volume.
supply = data["supply_by_district"]
usage = data["district_by_use"]
labels = [data["supplies"], data["districts"], data["uses"]]
for rows, (a,b) in zip((supply,usage),zip(labels,labels[1:])):
    if len(rows)!=len(a) or any(len(row)!=len(b) for row in rows):
        raise ValueError("A matrix dimension disagrees with its label list.")
    if any(not isfinite(x) or x<0 for row in rows for x in row):
        raise ValueError("Volumes must be finite and nonnegative.")
districts = list(map(sum,zip(*supply)))
if any(not isclose(t,sum(row),rel_tol=1e-9) for t,row in zip(districts,usage)):
    raise ValueError("Each district's total supply must equal total use.")
totals = [list(map(sum,supply)), districts, list(map(sum,zip(*usage)))]
total = sum(districts)
if total<=0 or any(t<=0 for col in totals for t in col):
    raise ValueError("Remove empty nodes before plotting.")
colors = ["#2272c1","#138f89","#e68a42","#7654ac","#ac5268"]
if len(districts)>len(colors):
    raise ValueError("Add one color per district.")

def numlabel(q):
    return f"{q:,.4g}"

text(27, 90, f"All flows in {data['unit']}   /   Total {numlabel(total)}",17,slate)
text(933, 90, "Ribbon width shows volume", 17, slate, "end")
xs = (167,472,777)
node_w, gap = 16, 36
scale = (322 - gap*(max(map(len,totals))-1))/total
tops = []
for column,(x,volumes) in enumerate(zip(xs,totals)):
    text(x+8,143,["Supply","District","End use"][column],18,slate,"middle",600)
    height = total*scale + gap*(len(volumes)-1)
    y = 332-height/2
    tops.append([])
    for v in volumes:
        tops[-1].append(y)
        y += v*scale+gap

for column,matrix in enumerate((supply,usage)):
    x1,x2 = xs[column]+node_w, xs[column+1]
    left,right = tops[column].copy(),tops[column+1].copy()
    cx=(x1+x2)/2
    for i,row in enumerate(matrix):
        for j,volume in enumerate(row):
            if volume==0:
                continue
            a,b,h=left[i],right[j],volume*scale
            ribbon=(f"M{x1} {a} C{cx} {a} {cx} {b} {x2} {b} "
                    f"V{b+h} C{cx} {b+h} {cx} {a+h} {x1} {a+h} Z")
            strip = path(ribbon, fill=colors[j if column==0 else i], opacity=.58)
            s,t=labels[column][i],labels[column+1][j]
            SubElement(strip, "title").text=f"{s} → {t}   {numlabel(volume)} {data['unit']}"
            left[i]+=h
            right[j]+=h

for col,x in enumerate(xs):
    for j,(y,v,title) in enumerate(zip(tops[col],totals[col],labels[col])):
        height=v*scale
        rect(x,y,node_w,height,colors[j] if col==1 else "#254867")
        mid=y+height/2
        if col==1:
            text(x+node_w+14,mid+6,f"{title}   {numlabel(v)}",17,ink,"start",700,
                 stroke="white",stroke_width=5,paint_order="stroke",stroke_linejoin="round")
        else:
            anchor = "end" if col==0 else "start"
            tx = x-14 if col==0 else x+node_w+14
            text(tx,mid-3,title,18,ink,anchor,600)
            text(tx,mid+20,numlabel(v),17,slate,anchor)

ElementTree(svg).write(BASE / "preview.svg", encoding="utf-8", xml_declaration=True)
