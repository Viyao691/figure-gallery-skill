"""Rebuild editable vector figures from synthetic inputs. Python 3.10+, no packages."""
import argparse
import json
from pathlib import Path
from math import log10, sqrt
from statistics import linear_regression, quantiles, mean, NormalDist, stdev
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



def canvas(title, caption):
    g = figure(title)
    label(g, 38, 79, caption, 18, "start", GRAY)
    return g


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


def trace(g, x, y, values, color=TEAL, start=0, dash=None, width=3):
    path(g,[(x(i),y(v)) for i,v in enumerate(values,start)],color,width,dash=dash)


def trend_survival(d):
    g = figure("Time to first equipment failure")
    x,y = panel(g,75,150,667,255,range(0,25,4),range(0,101,20),"Service (months)","Survival (%)")
    line(g,554,68,554,84,INK,2)
    label(g,568,82,"Censored",17,"start")
    for i,((name,s),color) in enumerate(zip(d.items(),(TEAL,AMBER))):
        events,censored = s["failure"],s["censored"]
        risk = len(events)+len(censored)
        legend(g,75+221*i,76,f"{name} (n = {risk})",color)
        p = 100
        pts = [(x(0),y(p))]
        # At a tied time, count failures before removing censored records.
        for t in sorted(set(events+censored)):
            pts.append((x(t),y(p)))
            n = events.count(t)
            p *= 1-n/risk
            pts.append((x(t),y(p)))
            if t in censored:
                line(g,x(t),y(p)-7,x(t),y(p)+7,color,2)
            risk -= n+censored.count(t)
        path(g,pts,color,3.5)
    return g


def trend_composition(d):
    g = figure("Commuting by district")
    colors = [TEAL,"#8bc5cc",AZURE,"#da813c"]
    for i,(mode,color) in enumerate(zip(d["modes"],colors)):
        box(g,92+166*i,67,21,14,color)
        label(g,123+166*i,81,mode,17,"start")
    for k,(name,rows) in enumerate(d["zones"].items()):
        left = 77+237*k
        label(g,left+89,131,name,19,bold=True)
        for t in (0,25,50,75,100):
            line(g,left,405-2.5*t,left+180,405-2.5*t)
            if not k:
                label(g,left-6,411-2.5*t,f"{t}%",16,"end",GRAY)
        for j,(yr,counts) in enumerate(zip(d["years"],rows)):
            a,b = left+j*46+6,405
            for color,n in zip(colors,counts):
                h = 250*n/sum(counts)
                box(g,a,b-h,30,h,color)
                b -= h
            label(g,a+15,432,yr,15,color=GRAY)
    label(g,410,471,"Survey year",18)
    return g


def trend_allocation(d):
    g = canvas("Cumulative delivery by batch","Each jump marks a delivery. Both schedules share one quota.")
    x,y = panel(g,77,158,665,247,range(0,16,3),range(0,101,20),"Days from order","Quota delivered (%)")
    quota = sum(v for _,v in d["Original"])
    for i,((name,batches),color) in enumerate(zip(d.items(),(AZURE,AMBER))):
        legend(g,440+152*i,127,name,color)
        total = 0
        pts = [(x(0),y(0))]
        for day,size in batches:
            pts.append((x(day),y(total)))
            total += size/quota*100
            pts.append((x(day),y(total)))
        pts.append((x(15),y(total)))
        path(g,pts,color)
        for t,r in pts[2:-1:2]:
            dot(g,t,r,4.5,color)
    return g


def trend_event(d):
    g = canvas("Gate traffic around an open day","Change in visitor count compared with the same weekday a week earlier")
    for i,(gate,values) in enumerate(d.items()):
        x,y = panel(g,59+i*249,153,188,245,[-6,-3,0,3,6],[-10,0,10,20,30],"",gate)
        line(g,x(0),150,x(0),398,GRAY,1.5,"4 4")
        for t,v in enumerate(values,-6):
            box(g,x(t)-5,min(y(v),y(0)),10,abs(y(v)-y(0)),TEAL if v>=0 else AMBER)
        dot(g,x(0),y(values[6]),5,INK)
    label(g,400,466,"Days relative to the event",18)
    return g


def trend_fit(d):
    g = canvas("Load cell calibration","Ordinary least squares fit and observed minus fitted values")
    a,b = d["load_kg"],d["reading_mv"]
    m,c = linear_regression(a,b)
    x,y = panel(g,69,152,288,252,range(0,11,2),range(0,31,5),"Load (kg)","Output (mV)")
    u,v = panel(g,459,152,288,252,range(0,11,2),[-2,-1,0,1,2],"Load (kg)","Residual (mV)")
    line(g,x(0),y(c),x(10),y(10*m+c),AZURE,3)
    line(g,u(0),v(0),u(10),v(0),INK,2,"5 5")
    for t,r in zip(a,b):
        dot(g,x(t),y(r),5.4,TEAL)
        e = r-(m*t+c)
        line(g,u(t),v(e),u(t),v(0),AMBER,1.5)
        dot(g,u(t),v(e),5.4,AMBER)
    return g


def trend_prediction(d):
    g = figure("Electricity demand on held-out days")
    legend(g,74,78,"Training data",INK)
    legend(g,277,78,"Median forecast",TEAL)
    box(g,499,70,28,16,"#bfe7e4")
    label(g,539,84,"90% prediction band",17,"start")
    x,y = panel(g,77,155,665,249,range(0,33,4),range(40,121,20),"Day","Load (MW)")
    start = len(d["history"])+1
    cut = x(start-.5)
    line(g,cut,149,cut,404,GRAY,2,"5 5")
    dot(g,cut+26,125,5.5,AMBER)
    label(g,cut+41,131,"Held-out observations",17,"start")
    trace(g,x,y,d["history"],INK,start=1)
    hi = [(x(i),y(a)) for i,a in enumerate(d["q95"],start)]
    lo = [(x(i),y(a)) for i,a in enumerate(d["q05"],start)]
    path(g,hi+lo[::-1],"none",fill="#bfe7e4")
    trace(g,x,y,d["median"],TEAL,start=start)
    for i,a in enumerate(d["holdout"],start):
        dot(g,x(i),y(a),5.4,AMBER)
    return g


def ramp(value, low, high):
    """Interpolate a light-to-dark color scale with a linear data domain."""
    f = min(1,max(0,(value-low)/(high-low)))
    shades = [(241,245,225),(80,178,166),(15,59,114)]
    i = int(f>.5)
    return "#" + "".join(f"{round(a+(2*f-i)*(b-a)):02x}" for a,b in zip(shades[i],shades[i+1]))


def key(g, left, top, low, high, unit):
    label(g,left-12,top+15,unit,17,"end")
    for i in range(100):
        box(g,left+i*2,top,2.2,16,ramp(i,0,99),shape_rendering="crispEdges")
    for i,v in enumerate([low,(low+high)/2,high]):
        label(g,left+100*i,top+36,f"{v:g}",15,color=GRAY)


def trend_profile(d):
    g = figure("Temperature through the water column")
    key(g,223,66,12,24,"Temperature (°C)")
    hours,depth,T = d["hours"],d["depth_m"],d["temperature_c"]
    sel = hours.index(d["selected_hour"])
    def y(z):
        return 161+28*z
    label(g,84,124,"Depth (m)",18,"start",bold=True)
    label(g,596,124,f"Profile at {hours[sel]:02d}:00",18,"start",bold=True)
    for z,row in zip(depth,T):
        label(g,69,y(z)+5,z,16,"end",GRAY)
        for j,temp in enumerate(row):
            box(g,83+j*35,y(z)-14,34,27,ramp(temp,12,24))
    for j,t in enumerate(hours):
        label(g,100+j*35,427,t,16,color=GRAY)
    box(g,83+sel*35,147,34,251,"none",stroke=AMBER,stroke_width=3)
    label(g,293,463,"Hour of day",18)
    def x(temp):
        return 567+15*(temp-12)
    for temp in range(12,25,3):
        line(g,x(temp),147,x(temp),398)
        label(g,x(temp),427,temp,16,color=GRAY)
    pts = [(x(r[sel]),y(z)) for z,r in zip(depth,T)]
    path(g,pts,AMBER,2)
    for a,b in pts:
        dot(g,a,b,6,AMBER)
    label(g,657,463,"Temperature (°C)",18)
    return g


def trend_coverage(d):
    values = list(zip(d["low"],d["high"],d["actual"]))
    hits = sum(a<=v<=b for a,b,v in values)
    g = canvas("Forecast interval coverage",f"{hits} of {len(values)} observations inside the 90% prediction intervals")
    x,y = panel(g,73,154,658,249,[0,2,4,6,8,10,12,14,16],range(0,31,5),"Test case","Travel time (min)")
    dot(g,467,123,6,TEAL)
    label(g,483,129,"Inside",17,"start")
    dot(g,614,123,6,"white",AMBER)
    label(g,630,129,"Outside",17,"start")
    for i,(a,b,v) in enumerate(values,1):
        t = x(i)
        inside = a<=v<=b
        color = TEAL if inside else AMBER
        line(g,t,y(a),t,y(b),color,3)
        for q in (a,b):
            line(g,t-6,y(q),t+6,y(q),color,2)
        dot(g,t,y(v),6,color if inside else "white","white" if inside else color)
    return g


def trend_irregular(d):
    g = canvas("Irregular inspection dates","Each marker represents one visit. Spacing follows elapsed time.")
    x,y = panel(g,75,150,667,257,range(0,61,10),range(16,29,2),"Days since deployment","Temperature (°C)")
    days,temps = d["days"],d["temp_c"]
    a,b = max(zip(days,days[1:]),key=lambda pair:pair[1]-pair[0])
    box(g,x(a),150,x(b)-x(a),257,"#f8ecdc",opacity=.85)
    label(g,(x(a)+x(b))/2,276,f"{b-a} days",18,color=AMBER,bold=True)
    label(g,(x(a)+x(b))/2,301,"between visits",17,color=AMBER)
    for t,v in zip(days,temps):
        line(g,x(t),y(16),x(t),y(v),"#83baba",2)
        dot(g,x(t),y(v),6)
    return g


def trend_probability(d):
    total = sum(d["total"])
    g = canvas("Rain forecast reliability",f"{total} days in ten equal probability bins. Dashed line indicates perfect calibration.")
    x,y = panel(g,76,154,274,250,range(0,101,20),range(0,101,20),"Mean forecast (%)","Days with rain (%)")
    u,v = panel(g,467,154,278,250,range(0,101,20),range(0,121,30),"Forecast bin (%)","Number of days")
    line(g,x(0),y(0),x(100),y(100),GRAY,2,"5 5")
    pts = [(x(100*p),y(100*r/n)) for p,r,n in zip(d["mean_prob"],d["rainy"],d["total"])]
    path(g,pts,TEAL)
    for i,((a,b),n) in enumerate(zip(pts,d["total"])):
        dot(g,a,b,6)
        box(g,u(10*i)+1,v(n),u(10)-u(0)-2,v(0)-v(n),AZURE)
    return g


def trend_pairs(d):
    g = canvas("Before and after training","Each dot pairs one trainee. The right panel compares deciles across all trainees.")
    ticks = range(0,51,10)
    for i,heading in enumerate(["Individual scores","Score deciles"]):
        x,y = panel(g,68+i*390,155,274,247,ticks,ticks,"Before (points)",heading+" · after (points)")
        line(g,x(0),y(0),x(50),y(50),GRAY,2,"5 5")
        a,b = d["before"],d["after"]
        if i:
            a,b = (quantiles(v,n=10,method="inclusive") for v in (a,b))
        pts = [(x(t),y(r)) for t,r in zip(a,b)]
        if i:
            path(g,pts,AMBER,2)
        for u,v in pts:
            dot(g,u,v,5.4,AMBER if i else TEAL)
    return g


def trend_normality(d):
    r = d["residuals"]
    mu,sd = mean(r),stdev(r)
    z = sorted((v-mu)/sd for v in r)
    g = canvas("Residual distribution",f"Standardized residuals from {len(z)} observations and a normal quantile comparison")
    ticks = [-4,-2,0,2,4]
    x,y = panel(g,65,150,274,249,ticks,range(0,33,8),"Standardized residual","Count")
    u,v = panel(g,455,150,275,249,ticks,ticks,"Normal quantile","Sample quantile")
    for k in range(-8,8):
        n = sum(k/2<=a<(k+1)/2 for a in z)
        box(g,x(k/2)+1,y(n),x(.5)-x(0)-2,y(0)-y(n),TEAL)
    line(g,u(-4),v(-4),u(4),v(4),GRAY,2,"5 5")
    for i,a in enumerate(z):
        b = NormalDist().inv_cdf((i+.5)/len(z))
        dot(g,u(b),v(a),3.4,AZURE,"none")
    return g


def trend_correlation(d):
    residuals = d["residuals"]
    n = len(residuals)
    mu = mean(residuals)
    z = [v-mu for v in residuals]
    energy = sum(v*v for v in z)
    acf = [sum(a*b for a,b in zip(z,z[k:]))/energy for k in range(17)]
    # Levinson-Durbin recursion on sample autocorrelations.
    coeffs,pacf = [],[]
    for k in range(1,len(acf)):
        num = acf[k]-sum(a*acf[k-j] for j,a in enumerate(coeffs,1))
        den = 1-sum(a*acf[j] for j,a in enumerate(coeffs,1))
        v = num/den
        coeffs = [a-v*b for a,b in zip(coeffs,coeffs[::-1])] + [v]
        pacf.append(v)
    g = canvas("Serial structure of residuals",f"Shading marks approximate pointwise 95% white noise limits (n = {n})")
    for i,(name,values) in enumerate([("Autocorrelation",acf[1:]),("Partial autocorrelation",pacf)]):
        x,y = panel(g,75+390*i,150,280,250,range(0,17,4),[-.5,-.25,0,.25,.5,.75,1],"Lag (days)",name)
        limit = 1.96/sqrt(n)
        box(g,x(0),y(limit),280,y(-limit)-y(limit),"#c7e7e6",opacity=.6)
        for j,v in enumerate(values,1):
            color = AMBER if abs(v)>limit else AZURE
            line(g,x(j),y(0),x(j),y(v),color,2.8)
            dot(g,x(j),y(v),4.4,color)
    return g


def trend_surface(d):
    def response(t,h):
        a,b = t-d["center_temp_c"],h-d["center_time_min"]
        return (d["optimum_pct"]-d["temperature_penalty"]*a*a
                -d["time_penalty"]*b*b-d["cross_term"]*a*b)
    g = figure("Yield across operating conditions")
    key(g,155,65,20,100,"Yield (%)")
    x,y = panel(g,68,156,285,249,[4,8,12,16,20],[25,35,45,55,65],"Time (min)","Temperature (°C)")
    u,v = panel(g,463,156,285,249,[4,8,12,16,20],[0,20,40,60,80,100],"Time (min)","Yield (%)")
    # Each cell samples the same function as the slices, at the cell center.
    for i in range(32):
        for j in range(40):
            a,b = 4+i/2,25+j
            val = response(b+.5,a+.25)
            box(g,x(a),y(b+1),285/32+.2,249/40+.2,ramp(val,20,100),shape_rendering="crispEdges")
    for i,(temp,c,dash) in enumerate(zip(d["slice_temp_c"],(TEAL,AMBER,AZURE),("5 3",None,"3 3"))):
        line(g,x(4),y(temp),x(20),y(temp),"white",2,dash)
        legend(g,412+i*120,78,f"{temp} °C",c,dash)
        pts = [(u(4+j/4),v(response(temp,4+j/4))) for j in range(65)]
        path(g,pts,c,dash=dash)
    return g


def windows(values, n):
    """Only full trailing windows are available at evaluation time."""
    for end in range(n,len(values)+1):
        yield values[end-n:end]


def trend_rolling(d):
    n = d["window"]
    g = canvas("Rolling forecast error",f"Root mean square error over the last {n} weekly predictions")
    x,y = panel(g,75,152,667,253,range(5,41,5),range(0,7),"Last week of window","RMSE (MWh)")
    for j,(name,series,color,dash) in enumerate([
            ("Baseline","baseline_error",AZURE,"7 4"),("Candidate","candidate_error",TEAL,None)]):
        scores = [sqrt(mean(v*v for v in group)) for group in windows(d[series],n)]
        legend(g,431+161*j,122,name,color,dash)
        trace(g,x,y,scores,color,start=n,dash=dash)
    return g


def trend_decomposition(d):
    g = canvas("What changes the operating budget?","Orange steps add to cost. Teal steps reduce it.")
    running = d["budget"]
    total = running+sum(d["changes"].values())
    rows = [("Plan A",running),*d["changes"].items(),("Plan B",total)]
    def y(v):
        return 403-2.62*v
    label(g,74,125,"Annual cost (thousand USD)",18,"start",bold=True)
    for amount in range(0,101,20):
        line(g,73,y(amount),750,y(amount))
        label(g,61,y(amount)+6,amount,16,"end",GRAY)
    for i,(name,amount) in enumerate(rows):
        x = 90+i*96
        final = i==len(rows)-1
        if i==0 or final:
            a,b = 0,amount
            color = AZURE
            value = str(amount)
        else:
            a,b = running,running+amount
            running = b
            color = TEAL if amount<0 else AMBER
            value = f"{amount:+}"
        box(g,x,y(max(a,b)),62,abs(y(a)-y(b)),color)
        label(g,x+31,y(max(a,b))-10,value,18,color=color,bold=True)
        label(g,x+31,434,name,16)
        if not final:
            line(g,x+62,y(b),x+96,y(b),GRAY,1.5,"4 3")
    return g


def trend_scenarios(d):
    g = figure("Demand paths with a common history")
    legend(g,70,78,"Observed",INK)
    legend(g,286,78,"Reference",GRAY,"5 4")
    legend(g,511,78,"Scenario",TEAL)
    for j,(name,values) in enumerate(d["alternatives"].items()):
        x,y = panel(g,60+246*j,158,192,243,[0,4,8,12,16],range(0,31,5),"Quarter",name)
        cut = len(d["history"])-1
        line(g,x(cut),158,x(cut),401,GRAY,1.5,"3 3")
        trace(g,x,y,d["reference"],GRAY,start=cut,dash="5 4",width=2)
        trace(g,x,y,values,TEAL,start=cut)
        trace(g,x,y,d["history"],INK)
        dot(g,x(cut),y(d["history"][-1]),5,INK)
    label(g,401,485,"Demand in thousands of units per quarter",16,color=GRAY)
    return g


def trend_average(d):
    g = figure("Smoothing daily ridership")
    x,y = panel(g,77,154,668,253,range(0,43,7),range(20,61,10),"Day","Passengers (thousands)")
    legend(g,82,78,"Daily",GRAY)
    trace(g,x,y,d["readings"],GRAY,1,width=1.6)
    for i,(n,color,dash) in enumerate(zip(d["windows"],(TEAL,AMBER),("7 4",None))):
        smoothed = [mean(w) for w in windows(d["readings"],n)]
        trace(g,x,y,smoothed,color,start=n,dash=dash,width=3.4)
        legend(g,282+244*i,78,f"{n}-day mean",color,dash)
    return g


def trend_convergence(d):
    g = figure("Iterations to a common tolerance")
    def x(i):
        return 98+i*25.6
    def y(residual):
        return 146-log10(residual)*43.5
    for i in range(0,26,5):
        label(g,x(i),434,i,16,color=GRAY)
    label(g,416,469,"Iteration",18)
    label(g,97,119,"Relative residual (log scale)",18,"start",bold=True)
    for k in range(7):
        v = 10**-k
        line(g,x(0),y(v),x(25),y(v))
        label(g,83,y(v)+6,1 if not k else f"1e−{k}",16,"end",GRAY)
    tol = d["threshold"]
    line(g,x(0),y(tol),x(25),y(tol),GRAY,2,"4 4")
    legend(g,574,76,"Tolerance",GRAY,"4 4")
    for i,((name,values),color) in enumerate(zip(d["residual"].items(),(TEAL,AMBER))):
        first = next((j for j,v in enumerate(values) if v<=tol),None)
        legend(g,90+242*i,76,name,color)
        trace(g,x,y,values,color)
        if first is not None:
            a,b = x(first),y(values[first])
            dot(g,a,b,6.5,color)
            label(g,a-15,b+15,first,18,"end",color,True)
    return g


DRAW = {f.__name__.replace("_", "-"): f for f in (
    trend_survival, trend_composition, trend_allocation, trend_event,
    trend_fit, trend_prediction, trend_profile, trend_coverage,
    trend_irregular, trend_probability, trend_pairs, trend_normality,
    trend_correlation, trend_surface, trend_rolling, trend_decomposition,
    trend_scenarios, trend_average, trend_convergence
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
