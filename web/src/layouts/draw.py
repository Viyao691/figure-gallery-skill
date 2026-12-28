"""Rebuild editable vector figures from synthetic inputs. Python 3.10+, no packages."""
import argparse
import json
from pathlib import Path
import calendar
from statistics import linear_regression, mean
from math import atan2, cos, hypot, pi, radians, sin, tan
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
INK, GRAY, GRID = "#152f43", "#475f72", "#d8e3e8"
TEAL, AMBER, AZURE = "#007675", "#bc530f", "#235899"


def element(parent, tag, **attrs):
    values = {k.replace("_", "-"): str(round(v, 2) if isinstance(v, float) else v)
              for k, v in attrs.items() if v is not None}
    return ET.SubElement(parent, tag, values)


def label(g, x, y, text, size=18, anchor="middle", color=INK, bold=False, **attrs):
    element(g, "text", x=x, y=y, font_size=size, text_anchor=anchor, fill=color,
            font_weight="bold" if bold else None, **attrs).text = str(text)


def line(g, x1, y1, x2, y2, color=GRID, width=1.3, dash=None):
    element(g, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color,
            stroke_width=width, stroke_dasharray=dash)


def box(g, x, y, w, h, color, **attrs):
    element(g, "rect", x=x, y=y, width=w, height=h, fill=color, **attrs)


def dot(g, x, y, r=6, color=TEAL, stroke="white"):
    element(g, "circle", cx=x, cy=y, r=r, fill=color, stroke=stroke, stroke_width=1.6)


def path(g, points, color, width=3, fill="none", dash=None):
    element(g, "polyline", points=" ".join(f"{x:.2f},{y:.2f}" for x, y in points),
            fill=fill, stroke=color, stroke_width=width, stroke_linejoin="round",
            stroke_dasharray=dash)


def figure(title):
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="800", height="500",
                      viewBox="0 0 800 500", role="img")
    root.set("font-family", "Arial, Helvetica, sans-serif")
    element(root, "title").text = title
    element(root, "desc").text = "Illustrative example with synthetic data."
    box(root, 0, 0, 800, 500, "white")
    label(root, 38, 43, title, 28, "start", bold=True)
    return root


def axis(g, left, ticks, unit, vertical_grid=False):
    right = 755
    def x(value):
        return left + (right - left) * (value - ticks[0]) / (ticks[-1] - ticks[0])

    for t in ticks:
        if vertical_grid:
            line(g, x(t), 105, x(t), 414)
        line(g, x(t), 414, x(t), 421, GRAY)
        label(g, x(t), 445, t, color=GRAY)
    line(g, left, 414, right, 414, GRAY)
    label(g, (left + right) / 2, 480, unit, 20)
    return x


def ordinate(g, ticks, unit):
    def y(value):
        return 414 - (value - ticks[0]) * 305 / (ticks[-1] - ticks[0])

    for t in ticks:
        if t != ticks[0]:
            line(g, 96, y(t), 755, y(t))
        label(g, 80, y(t) + 6, t, anchor="end", color=GRAY)
    label(g, 34, 261, unit, 20, transform="rotate(-90 34 261)")
    return y

def canvas(title, caption):
    g = figure(title)
    label(g, 38, 79, caption, 18, "start", GRAY)
    return g


def arrow(g, a, b, color=GRAY, width=2):
    x,y = b
    t = atan2(y-a[1],x-a[0])
    line(g,*a,x-8*cos(t),y-8*sin(t),color,width)
    sides = [(x-12*cos(q),y-12*sin(q)) for q in (t-.44,t+.44)]
    path(g,[sides[0],b,sides[1]],"none",fill=color)


def node(g, x, y, name, detail="", width=160, color=TEAL):
    box(g,x-width/2,y-34,width,68,"white",stroke=color,stroke_width=2,rx=6)
    label(g,x,y-4 if detail else y+6,name,18,color=color,bold=True)
    if detail:
        label(g,x,y+20,detail,16,color=GRAY)


def panel(g, left, top, w, h, xticks, yticks, xlabel, ylabel):
    """Return functions that project data onto a rectangular axis pair."""
    def x(v):
        return left+w*(v-xticks[0])/(xticks[-1]-xticks[0])
    def y(v):
        return top+h-h*(v-yticks[0])/(yticks[-1]-yticks[0])
    for t in xticks:
        label(g,x(t),top+h+25,t,16,color=GRAY)
    for t in yticks:
        line(g,left,y(t),left+w,y(t),GRAY if t==0 else GRID)
        label(g,left-10,y(t)+6,t,16,"end",GRAY)
    label(g,left+w/2,top+h+56,xlabel,18)
    label(g,left,top-24,ylabel,18,"start",bold=True)
    return x,y


def legend(g, x, y, name, color, dash=None):
    line(g,x,y,x+30,y,color,3.5,dash)
    label(g,x+39,y+6,name,17,"start")

def layout_calendar(d):
    dates = calendar.Calendar().monthdayscalendar(d["year"],d["month"])
    title = f"{calendar.month_name[d['month']]} {d['year']} rainfall"
    g = canvas(title, "Daily rainfall totals in millimeters")
    palette = ["#eef1f3","#cde6e4","#86c5c2","#318b92","#154768"]
    for j, day in enumerate(["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]):
        label(g,77+j*76,130,day,18,bold=True)
    h = 324/len(dates)
    for i,week in enumerate(dates):
        for j,day in enumerate(week):
            if not day:
                continue
            v = d["rain_mm"][day-1]
            k = sum(v>=b for b in (1,5,10,20))
            a,b = 41+j*76,146+i*h
            box(g,a,b,72,h-4,palette[k])
            label(g,a+10,b+22,day,17,"start",INK if k<3 else "white",True)
    label(g,611,169,"Rain (mm)",19,"start",bold=True)
    for i,value in enumerate(["0","1–4","5–9","10–19","≥20"]):
        box(g,611,191+43*i,31,27,palette[i])
        label(g,655,211+43*i,value,18,"start")
    return g


def layout_retention(d):
    g = canvas("How storage attenuates a flood peak", "Temporary storage delays release through a restricted outlet")
    box(g,107,238,214,147,"#b5dcee")
    path(g,[(101,174),(101,390),(327,390),(327,340)],INK,10)
    line(g,327,174,327,312,INK,10)
    for i in range(3):
        line(g,125,259+i*17,301,259+i*17,"#e7f9ff",2)
    arrow(g,(45,154),(174,154),AZURE,5)
    arrow(g,(253,326),(410,326),TEAL,5)
    label(g,54,131,"Inflow",18,"start",AZURE,True)
    label(g,386,294,"Outlet",18,color=TEAL,bold=True)
    label(g,203,355,"Storage",20,bold=True)
    label(g,494,145,"Peak flow (m³/s)",18,"start",bold=True)
    peak = max(d["hourly_inflow"])
    for i,(series,title,color) in enumerate([("hourly_inflow","Inflow",AZURE),("plan_a","Plan A",TEAL),("plan_b","Plan B",AMBER)]):
        y = 193+90*i
        v = max(d[series])
        label(g,494,y,title,18,"start",bold=True)
        if i:
            label(g,751,y,f"{1-v/peak:.1%} lower",17,"end",color)
        box(g,494,y+10,5*v,28,color)
        label(g,504+5*v,y+31,v,18,"start")
    return g


def layout_outflow(d):
    g = figure("Storm response")
    x = axis(g,96,range(0,19,3),"Hours from storm onset")
    y = ordinate(g,range(0,51,10),"Flow (m³/s)")
    for i,(key,title,color,dash) in enumerate([("hourly_inflow","Inflow",INK,"5 4"),("plan_a","Plan A",TEAL,None),("plan_b","Plan B",AMBER,"12 5")]):
        legend(g,104+i*199,75,title,color,dash)
        values = d[key]
        path(g,[(x(t),y(q)) for t,q in enumerate(values)],color,3.5,dash=dash)
        dot(g,x(values.index(max(values))),y(max(values)),6.5,color)
    return g


def layout_wear(d):
    g = canvas("Tread wear survey", "Measure across the tread from left to right with depth positive downward")
    label(g,65,152,"Sampling line",19,"start",bold=True)
    for j in [2,1,0]:
        a,b = 45+j*40,322-j*57
        box(g,a,b,240,57,"#d7e3e3",stroke=GRAY)
        path(g,[(a,b),(a+40,b-44),(a+280,b-44),(a+240,b),(a,b)],GRAY,1.5,"#eef6f6")
    arrow(g,(111,244),(343,244),AMBER,3)
    for j in range(10):
        dot(g,113+j*23,244,4,AMBER)
    x = lambda a: 458+2.92*a
    y = lambda v: 212+10*v
    label(g,456,152,"Depth (mm)",19,"start",bold=True)
    for v in [0,5,10,15]:
        label(g,444,y(v)+6,v,16,"end")
        line(g,x(0),y(v),x(100),y(v),GRAY if v==0 else GRID)
    depths = d["depth_mm"]
    pts = [(x(i*d["tread_cm"]/(len(depths)-1)),y(v)) for i,v in enumerate(depths)]
    path(g,pts,AMBER,3,"#ffebce")
    for a,b in pts:
        dot(g,a,b,4.2,AMBER)
    for t in [0,25,50,75,100]:
        label(g,x(t),397,t,16)
    label(g,600,436,"Position across tread (cm)",18)
    return g


def layout_schedule(d):
    g = canvas("Two schedules on a common clock", "Bars show working time from a shared project start")
    step = 48
    for day in range(13):
        a = 165+day*step
        line(g,a,140,a,430)
        label(g,a,127,day,16,color=GRAY)
    for i,task in enumerate(d["tasks"]):
        y = 174+i*72
        label(g,144,y+6,task,18,"end")
        for j,series in enumerate(["sequential","parallel"]):
            a,b = d[series][i]
            box(g,165+a*step,y-25+27*j,(b-a)*step,23,[AZURE,TEAL][j])
    label(g,168,470,"Days elapsed",18,"start")
    legend(g,360,464,"Sequential",AZURE)
    legend(g,555,464,"Parallel tasks",TEAL)
    return g


def layout_farm(d):
    g = canvas("Material flows in a crop field", "Arrows follow the direction of biomass and nutrient transfer")
    box(g,48,312,704,151,"#f8eee1",rx=6)
    line(g,48,312,752,312,"#98623e",2)
    for x in (96,132,168):
        line(g,x,312,x,182,TEAL,3.4)
        for j in range(4):
            y = 279-j*24
            s = [-1,1][j%2]
            element(g,"path",d=f"M{x},{y}q{23*s},0 {26*s},-27q{-25*s},4 {-26*s},27",fill=TEAL)
    for j in range(5):
        dot(g,348+21*j,201-7*sin(j),15,"#d99846","#895225")
    dot(g,436,195,3,INK,INK)
    for j in range(3):
        line(g,355+33*j,213,347+33*j,228,INK,2)
    element(g,"path",d="M585 193 Q617 209 655 186 Q656 158 683 163 Q700 169 691 191 L710 198 L691 200 Q656 247 585 193",fill=AZURE)
    dot(g,679,179,3,"white")
    for i,name in enumerate(d["nodes"][:3]):
        label(g,132+i*261,149,name,19,bold=True)
    for i in range(5):
        dot(g,560+i*34,394+8*sin(i*1.8),10,AMBER)
        dot(g,90+i*26,397+8*sin(i*1.8),7,TEAL)
    for x,name in zip([142,632],d["nodes"][3:]):
        label(g,x,448,name,18,bold=True)
    for a,b,(u,v),text in zip([(191,204),(462,204),(658,244),(515,393),(155,379)],
            [(320,204),(576,204),(658,363),(228,393),(155,321)],
            [(255,191),(518,191),(692,288),(370,377),(204,356)],d["links"],strict=True):
        arrow(g,a,b,GRAY,3)
        label(g,u,v,text,16)
    return g


def layout_pipeline(d):
    g = canvas("Model comparison workflow", "Two models share the same validation target and scoring rule")
    for a,b in [((167,244),(245,200)),((167,312),(245,356)),((361,198),(441,242)),((361,358),(441,314)),((575,278),(615,278))]:
        arrow(g,a,b)
    for i,(a,b) in enumerate([(112,278),(306,164),(306,392),(502,278),(690,278)]):
        node(g,a,b,d["steps"][i],d["detail"][i],146,[INK,AZURE,TEAL,INK,AMBER][i])
    return g


def layout_questions(d):
    g = canvas("Planning a vehicle fleet", "Subquestions lead to measurable targets")
    node(g,121,274,d["root"],width=159,color=INK)
    line(g,201,274,239,274,INK,2)
    line(g,239,156,239,392,INK,2)
    for i,(question,target,unit) in enumerate(d["branches"]):
        y = 156+i*118
        line(g,239,y,281,y,INK,2)
        node(g,386,y,question,width=210,color=AZURE)
        arrow(g,(492,y),(545,y))
        node(g,652,y,target,unit,205)
    return g


def layout_balance(d):
    g = canvas("Daily water balance", "All flows refer to the same reservoir and one day")
    unit = d["unit"]
    delta = d["inflow"] + d["rain"] - d["release"] - d["evaporation"]
    path(g,[(190,271),(254,393),(551,393),(618,271)],"#866046",6,"#c3e1ee")
    line(g,195,271,612,271,AZURE,3)
    label(g,401,316,"Storage change",20,bold=True)
    label(g,401,356,f"{delta:+} {unit}",24,color=AZURE,bold=True)
    for a,b,key,name,(x,y) in [((62,251),(219,251),"inflow","Inflow",(128,192)),
            ((293,177),(293,256),"rain","Rain",(293,124)),
            ((558,336),(752,336),"release","Release",(672,378)),
            ((503,254),(503,177),"evaporation","Evaporation",(503,124))]:
        color = AZURE if key in ("inflow","rain") else AMBER
        arrow(g,a,b,color,4)
        label(g,x,y,name,18,color=color,bold=True)
        label(g,x,y+26,f"{d[key]} {unit}",17)
    return g

def layout_shade(d):
    depth = d["depth_m"]
    angle = d["angle_deg"]
    def length(t):
        return depth*tan(radians(t))

    g = canvas("Overhang geometry", f"Direct sunlight normal to the facade with a {depth:.1f} m overhang")
    base, tip = 83, 83+145*depth
    h = length(angle)*145
    box(g,60,165,23,270,"#93a6ad")
    box(g,60,151,tip-60,14,GRAY)
    path(g,[(base,165),(tip,165),(base,165+h)],"none",fill="#c6e1ec")
    arrow(g,(tip+61,165-61*tan(radians(angle))),(base,165+h),AMBER,3)
    label(g,160,134,f"{depth:.1f} m")
    label(g,143,200,f"{angle}°",18)
    line(g,99,165+h,156,165+h,GRAY,1.6)
    label(g,167,172+h,f"{length(angle):.2f} m shade",17,"start")
    label(g,88,465,"Wall",18)
    x,y = panel(g,407,167,343,231,range(0,61,15),range(0,4),"Sun altitude (°)","Shadow length (m)")
    path(g,[(x(t),y(length(t))) for t in range(61)],AZURE,3)
    line(g,x(angle),y(0),x(angle),y(length(angle)),GRAY,1.5,"5 4")
    dot(g,x(angle),y(length(angle)),7,AMBER)
    return g


def layout_flippers(d):
    g = figure("Flipper length distributions")
    x = axis(g,96,range(160,221,10),"Flipper length (mm)")
    y = ordinate(g,range(0,11,2),"Count")
    for i,(key,color) in enumerate([("sample_a",AZURE),("sample_b",AMBER)]):
        values = d[key]
        legend(g,122+i*302,75,f"Group {'AB'[i]}  (n = {len(values)})",color)
        for start in range(160,220,10):
            count = sum(start <= v < start+10 for v in values)
            box(g,x(start)+6+50*i,y(count),47,y(0)-y(count),color)
    return g


def layout_outcomes(d):
    n = sum(d["counts"])
    g = canvas("Follow-up outcomes", f"All {n} participants are accounted for")
    box(g,145,178,16,2*n,INK)
    label(g,137,269,"Enrolled",18,"end",bold=True)
    label(g,137,296,n,20,"end")
    a,b = 178,133
    for count,name,color in zip(d["counts"],d["labels"],[TEAL,AZURE,AMBER],strict=True):
        h = count*2
        outline = f"M161 {a} C378 {a} 368 {b} 560 {b} V{b+h} C368 {b+h} 378 {a+h} 161 {a+h} Z"
        element(g,"path",d=outline,fill=color,fill_opacity=.53)
        box(g,560,b,16,h,color)
        label(g,594,b+count-4,name,18,"start",bold=True)
        label(g,594,b+count+20,f"{count}  ({count/n:.0%})",17,"start",GRAY)
        a,b = a+h,b+h+53
    return g


def layout_swimlane(d):
    g = canvas("Review and revision", "Columns show workflow order and rows identify the responsible team")
    colors = [TEAL,AZURE,AMBER]
    for i,name in enumerate(d["roles"]):
        y = 184+i*106
        box(g,29,y-49,738,98,["#edf5f4","#eef3f8","#fcf5ed"][i])
        label(g,46,y+6,name,18,"start",colors[i],True)
    previous = None
    for j,(role,name) in enumerate(d["events"]):
        x,y = 215+122*j,184+106*role
        label(g,x,121,f"Step {j+1}",17,color=GRAY)
        if previous:
            u,v = previous
            line(g,u,v,u,y,GRAY,2)
            arrow(g,(u,y),(x-55,y))
        previous = x,y
    for j,(role,name) in enumerate(d["events"]):
        node(g,215+122*j,184+106*role,name,width=108,color=colors[role])
    return g


def graph(g, positions, groups, edges):
    for start,end in edges:
        x,y = positions[start]
        a,b = positions[end]
        k = 25/hypot(x-a,y-b)
        u,v = k*(a-x),k*(b-y)
        arrow(g,(x+u,y+v),(a-u,b-v),GRAY,2.2)
    for i,group in enumerate(groups):
        for name in group:
            a,b = positions[name]
            dot(g,a,b,23,[AZURE,TEAL,AMBER][i])
            label(g,a,b+7,name,20,color="white",bold=True)
    return g


def order_graph(d, optimize):
    caption = "Ordered by mean predecessor rank" if optimize else "Input order within each stage"
    g = canvas("Layered dependency graph", caption)
    pos = {}
    for j,group in enumerate(d["levels"]):
        if j and optimize:
            def score(name):
                ranks = [pos[source][1] for source,target in d["edges"] if target == name]
                return sum(ranks)/len(ranks)
            group = sorted(group,key=score)
        for i,name in enumerate(group):
            pos[name] = (116+280*j,170+i*85)
        label(g,116+280*j,122,f"Stage {j+1}",17,color=GRAY)
    return graph(g,pos,d["levels"],d["edges"])


def layout_layer_before(d):
    return order_graph(d,False)


def layout_layer_after(d):
    return order_graph(d,True)


def cluster_graph(d,separate):
    caption = "Two clusters with their original links" if separate else "Alternating cluster membership around a single ring"
    g = canvas("Directed exchanges", caption)
    groups = d["groups"]
    pos = {}
    if separate:
        for i,names in enumerate(groups):
            for j,name in enumerate(names):
                t = 2*pi*(j-1)/5 if i==0 else pi-2*pi*j/5
                pos[name] = (202+387*i+133*cos(t),285+142*sin(t))
    else:
        for i,name in enumerate("".join(a+b for a,b in zip(*groups))):
            t = i*pi/5
            pos[name] = (400+298*cos(t),282+180*sin(t))
    return graph(g,pos,groups,d["edges"])


def layout_cluster_before(d):
    return cluster_graph(d,False)


def layout_cluster_after(d):
    return cluster_graph(d,True)


def layout_paired(d):
    g = canvas("Paired change in yield", "After treatment minus before treatment in percentage points")
    x = lambda t: 331+t*23
    for t in [-8,-4,0,4,8]:
        line(g,x(t),140,x(t),416,INK if t==0 else GRID,1.5,"5 4" if t==0 else None)
        label(g,x(t),443,t,color=GRAY)
    label(g,331,476,"Difference (pp)",18)
    label(g,588,125,"Mean",18,bold=True)
    label(g,694,125,"95% CI",18,bold=True)
    for i,(group,m,lo,hi) in enumerate(d["rows"]):
        y = 167+55*i
        label(g,108,y+7,group,19,"end")
        line(g,x(lo),y,x(hi),y,TEAL,4)
        dot(g,x(m),y,8,INK)
        label(g,588,y+6,f"{m:.1f}",18,bold=True)
        label(g,694,y+6,f"[{lo:.1f}, {hi:.1f}]",18)
    return g


def layout_boundary(d):
    g = figure("Capacity scenarios")
    first = d["first_year"]
    x = axis(g,96,range(first,first+17,2),"Year")
    y = ordinate(g,range(0,121,20),"Installed capacity (MW)")
    pts = [(x(first+j),y(v)) for j,v in enumerate(d["observations"])]
    a = pts[-1][0]
    line(g,a,109,a,414,GRAY,1.7,"4 4")
    legend(g,93,76,"Observed",INK)
    for i,((title,vals),color,dash) in enumerate(zip(d["paths"].items(),[TEAL,AZURE,AMBER],[None,"9 5","3 4"])):
        legend(g,263+170*i,76,title,color,dash)
        future = [(x(first+len(pts)+j),y(v)) for j,v in enumerate(vals)]
        path(g,[pts[-1],*future],color,3.5,dash=dash)
    path(g,pts,INK,3.5)
    for p in pts:
        dot(g,*p,5,INK)
    return g


def layout_holdout(d):
    g = canvas("Independent holdout branch", "Model selection uses development records only")
    n = d["training"]+d["validation"]
    line(g,116,198,116,373,GRAY,2)
    arrow(g,(116,373),(226,373),AMBER,3)
    arrow(g,(180,198),(226,198))
    arrow(g,(413,198),(500,198))
    line(g,578,198,681,198,TEAL,2)
    arrow(g,(681,198),(681,337),TEAL,2)
    arrow(g,(413,373),(597,373),AMBER,3)
    node(g,113,198,"All cases",f"n = {n+d['test']}",133,INK)
    node(g,320,198,"Development",f"{d['training']} fit + {d['validation']} tune",186)
    node(g,320,373,"Held out",f"n = {d['test']}",186,AMBER)
    node(g,578,198,"Freeze model",width=152)
    node(g,681,373,"Test once",width=163,color=INK)
    return g



def layout_layer_order(d):
    g = canvas("Reordering a single layer","Only the target order changes. The source ranks and edges stay fixed.")
    left,right = d["levels"]
    edges = d["edges"]

    def rank(target):
        incoming = [left.index(a) for a,b in edges if b==target]
        return mean(incoming)

    for i,targets in enumerate([right,sorted(right,key=rank)]):
        x = 78+390*i
        label(g,x+124,129,["Input order","Mean source rank"][i],19,bold=True)
        pos = {name:(x+j*250,178+k*75) for j,group in enumerate((left,targets))
               for k,name in enumerate(group)}
        graph(g,pos,[left,targets],edges)
        # Endpoints that switch vertical order form a crossing pair.
        crossings = sum((pos[a][1]-pos[c][1])*(pos[b][1]-pos[e][1])<0
                        for j,(a,b) in enumerate(edges) for c,e in edges[:j])
        label(g,x+124,464,f"Crossing pairs = {crossings}",18,color=INK if not i else TEAL,bold=True)
    line(g,398,117,398,463)
    return g


def layout_word_difficulty(d):
    g = canvas("Daily word difficulty forecast","Predict mean attempts from a rarity score, then compare with a constant baseline")
    rows = sorted(zip(d["dates"],d["rarity"],d["attempts"]))
    fit = [row for row in rows if row[0]<d["validation_start"]]
    val = [row for row in rows if d["validation_start"]<=row[0]<d["test_start"]]
    test = [row for row in rows if row[0]>=d["test_start"]]
    _,scores,observed = zip(*fit)
    candidates = [linear_regression(scores,observed),(0,mean(observed))]
    names = ["Rarity fit","Mean baseline"]

    def mae(model,sample):
        slope,intercept = model
        return mean(abs(y-(slope*x+intercept)) for _,x,y in sample)

    errors = [mae(model,val) for model in candidates]
    choice = errors.index(min(errors))
    final = mae(candidates[choice],test)

    for j,(title,sample,color) in enumerate([
            ("Fit",fit,AZURE),("Validate",val,TEAL),("Test once",test,AMBER)]):
        x = 146+j*252
        box(g,x-108,106,216,55,color,rx=4)
        label(g,x,128,title,18,color="white",bold=True)
        span = f"{sample[0][0][5:]} to {sample[-1][0][5:]}"
        label(g,x,151,span,16,color="white")

    for i,(name,error) in enumerate(zip(names,errors)):
        y = 220+94*i
        node(g,146,y,name,["Linear regression","Training average"][i],200,AZURE)
        arrow(g,(248,y),(296,y),GRAY,2.5)
        node(g,398,y,"Validation MAE",f"{error:.2f} attempts",200,TEAL)
        line(g,498,y,535,y,TEAL,2)
    line(g,535,220,535,423,TEAL,2)
    arrow(g,(535,423),(501,423),TEAL,2)
    node(g,398,423,"Freeze winner",names[choice],200,INK)
    label(g,146,419,"Select by lowest",18,color=TEAL)
    label(g,146,443,"validation error",18,color=TEAL)
    arrow(g,(650,163),(650,277),AMBER,2.5)
    line(g,398,457,398,476,INK,2)
    line(g,398,476,650,476,INK,2)
    arrow(g,(650,476),(650,351),INK,2)
    node(g,650,314,"Holdout MAE",f"{final:.2f} attempts",200,AMBER)
    return g


DRAW = {f.__name__.replace("_", "-"): f for f in (
    layout_calendar, layout_retention, layout_outflow, layout_wear,
    layout_schedule, layout_farm, layout_pipeline, layout_questions,
    layout_balance, layout_shade, layout_flippers, layout_outcomes,
    layout_swimlane, layout_layer_before, layout_layer_after, layout_cluster_before,
    layout_cluster_after, layout_paired, layout_boundary, layout_holdout,
    layout_layer_order, layout_word_difficulty
)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE / "figures")
    parser.add_argument("--only", choices=DRAW)
    options = parser.parse_args()
    data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
    options.out.mkdir(parents=True, exist_ok=True)
    for name, draw in DRAW.items():
        if options.only and name != options.only:
            continue
        svg = draw(data[name])
        ET.indent(svg)
        ET.ElementTree(svg).write(options.out / f"{name}.svg", encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
