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

# Replace the travel times for each (alpha, beta, gamma) scenario.
# Each time series must use the same automated vehicle shares.
ratios,series = data["automated_share_pct"],data["scenarios"]
if not series or len(series)>5 or len(ratios)<2 or not 0<=min(ratios):
    raise ValueError("Supply two or more shares and one to five scenarios.")
if max(ratios)>100 or any(x>=y for x,y in zip(ratios,ratios[1:])):
    raise ValueError("Shares must be strictly increasing percentages in [0,100].")
values=[t for row in series for t in row["time"]]
if any(len(row["time"])!=len(ratios) or len(row["parameters"])!=3 for row in series):
    raise ValueError("Missing parameter or unmatched time series.")
if min(values)<0 or not all(map(isfinite,values)):
    raise ValueError("Travel times must be finite and nonnegative.")

def axis_step(span):
    order=10**floor(log10(max(span,1e-6)/6))
    return next(base*order for base in [1,2,2.5,5,10] if base*order>=span/6)

step=axis_step(max(values)-min(values))
lo,hi=floor(min(values)/step)*step,ceil(max(values)/step)*step
if hi==lo:
    hi=lo+1
    step=.25
def xx(x): return 83+542*(x-ratios[0])/(ratios[-1]-ratios[0])
def yy(y): return 449-328*(y-lo)/(hi-lo)

text(83,91,"Mean travel time (s)",17,slate)
for j in range(1+round((hi-lo)/step)):
    value=lo+step*j
    line(83,yy(value),625,yy(value))
    text(69,yy(value)+6,f"{value:g}",16,slate,"end")
for k in range(0,len(ratios),ceil(len(ratios)/11)):
    x=xx(ratios[k])
    line(x,449,x,455,slate)
    text(x,477,f"{ratios[k]:g}",15,slate,"middle")
line(83,449,625,449,slate)
text(354,517,"Automated vehicles (%)",17,ink,"middle")
text(686,110,"Parameters",17,ink,weight=700)
text(922,110,"Change",17,ink,"end",700)
text(686,138,"α, β, γ",16,slate)
text(922,138,"Last − first",16,slate,"end")
palette=[blue,teal,orange,"#8145af","#be4f7d"]
for i,(row,c) in enumerate(zip(series,palette)):
    times=row["time"]
    pts=[(xx(x),yy(y)) for x,y in zip(ratios,times)]
    path("M"+" L".join(f"{x:.3f} {y:.3f}" for x,y in pts),c,3,stroke_linejoin="round")
    for x,y in pts:
        circle(x,y,5.5,c,stroke="white",stroke_width=1.7)
    y=187+62*i
    line(687,y,717,y,c,3)
    circle(702,y,5,c)
    text(731,y+6,", ".join(map(str,row["parameters"])),18)
    text(922,y+6,f"{times[-1]-times[0]:+.1f} s",18,c,"end",700)
    line(686,y+31,922,y+31)

ElementTree(svg).write(BASE / "preview.svg", encoding="utf-8", xml_declaration=True)
