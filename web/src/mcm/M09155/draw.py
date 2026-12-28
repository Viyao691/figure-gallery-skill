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

# Each row contains scores from a season, earliest first.
# Reflect each Gaussian kernel at both ends of the 0–10 scoring scale.
series=data["seasons"]
bw=data["bandwidth"]
if not 1<=len(series)<=34 or not 0<bw<=2:
    raise ValueError("Supply 1–34 seasons and a bandwidth in (0, 2].")
if any(not row or min(row)<0 or max(row)>10 for row in series):
    raise ValueError("Each season needs observations in [0, 10].")
low=max(0,floor(min(min(row) for row in series)-2*bw))
high=10
xs=[low+i*(high-low)/175 for i in range(176)]
def density(row,x):
    sample=(s for obs in row for s in (obs,-obs,20-obs))
    return sum(exp(-.5*((x-s)/bw)**2) for s in sample)/(len(row)*bw*sqrt(2*pi))
z=[[density(row,x) for x in xs] for row in series]
peak=max(map(max,z))
means=[sum(row)/len(row) for row in series]
x0,x1=40,680
m0,m1=752,923
mean_lo=floor(min(means)*2)*.5-.5
mean_hi=ceil(max(means)*2)*.5+.5
def mx(x):
    return m0+(x-mean_lo)/(mean_hi-mean_lo)*(m1-m0)

step=355/max(1,len(series)-1)
amplitude=min(24,step*1.8)
text(40,90,f"Score density   /   bandwidth {bw:g}",17,slate)
text(748,90,"Season average",17,slate)
for k in range(low,high+1):
    x=x0+(x1-x0)*(k-low)/(high-low)
    line(x,110,x,484,grid)
    text(x,507,k,15,slate,"middle")
for j in range(3):
    value=mean_lo+(mean_hi-mean_lo)*j/2
    line(mx(value),110,mx(value),484,grid)
    text(mx(value),507,f"{value:g}",15,slate,"middle")
for j in reversed(range(len(z))):
    row=z[j]
    t=j/(len(z)-1) if len(z)>1 else .5
    y=475-j*step
    rgb=(tuple(round(a+(b-a)*t*2) for a,b in zip((41,87,151),(56,149,193))) if t<=.5 else
         tuple(round(a+(b-a)*(t-.5)*2) for a,b in zip((56,149,193),(127,55,162))))
    fill='#'+''.join(f"{c:02x}" for c in rgb)
    line(x0,y,x1,y,"#dde6ee",.7)
    shape_data=" ".join(f"L{x0+i*(x1-x0)/(len(row)-1):.2f} {y-amplitude*v/peak:.2f}" for i,v in enumerate(row))
    path(f"M{x0} {y} "+shape_data+f" L{x1} {y}Z","white",.95,fill)
    if j:
        line(mx(means[j-1]),y+step,mx(means[j]),y,"#afbfce",1.8)
    circle(mx(means[j]),y,4.4,fill,stroke="white",stroke_width=.9)
    if j%5==0 or j==len(z)-1 and j%5>1:
        text(716,y+4,f"S{j+1}",13,ink,"middle",600)
text(360,531,"Judge score",16,ink,"middle")

ElementTree(svg).write(BASE / "preview.svg", encoding="utf-8", xml_declaration=True)
