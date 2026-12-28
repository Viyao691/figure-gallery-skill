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

# Supply aligned trading-day records of three precomputed indicators.
observations=data["observations"]
features=list(zip(*observations))
bins=data["bins"]
if not observations or len(data["axes"])!=3 or not 3<=bins<=40:
    raise ValueError("Provide three axis names, 3–40 bins and daily observations.")
if any(len(row)!=3 or not all(map(isfinite,row)) for row in observations):
    raise ValueError("A daily row must contain three finite observations.")
palette=[blue,teal,orange]
coords=[]
for col in features:
    lo,hi=min(col),max(col)
    if lo==hi:
        raise ValueError("Each indicator must vary.")
    coords.append([.05+.9*(x-lo)/(hi-lo) for x in col])

for i in range(3):
    x0,y0=151+i*263,108+i*128
    text(x0+120,91,data["axes"][i],18,palette[i],"middle",700)
    text(136,y0+61,data["axes"][i],17,palette[i],"end",700)
    for j in range(3):
        x0=151+j*263
        rect(x0,y0,240,108,"#f8fbfe",stroke=grid,stroke_width=1.3)
        if i==j:
            dist=[0]*bins
            for u in coords[i]:
                dist[int(u*bins)]+=1
            width=240/bins
            for k,freq in enumerate(dist):
                height=96*freq/max(dist)
                rect(x0+k*width+1,y0+108-height,width-2,height,palette[i],opacity=.86)
        else:
            line(x0+120,y0,x0+120,y0+108,grid)
            line(x0,y0+54,x0+240,y0+54,grid)
            for u,v in zip(coords[j],coords[i]):
                circle(x0+u*240,y0+108*(1-v),2.6,palette[i],opacity=.52)
        if i==2:
            for u,v in [(.05,min(features[j])),(.95,max(features[j]))]:
                text(x0+240*u,496,f"{v:.3g}",14,slate,"middle")
text(514,529,f"{len(observations)} trading days   /   Diagonal bars show frequency within each indicator",16,slate,"middle")

ElementTree(svg).write(BASE / "preview.svg", encoding="utf-8", xml_declaration=True)
