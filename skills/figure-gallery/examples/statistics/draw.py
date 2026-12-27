"""Rebuild the statistics examples from synthetic inputs with Python 3.10+."""

import argparse
import json
import math
import statistics as stats
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INK, DIM, GRID = "#163149", "#486075", "#dae4ea"
TEAL, BLUE, ORANGE, LILAC = "#00766e", "#365cac", "#be530f", "#8a4f8f"
MINT, GOLD, WHITE = "#91d6ca", "#f2b760", "#ffffff"
COLORS = [TEAL, BLUE, ORANGE, LILAC]
PROBS = [0, .2, .4, .6, .8, 1]


def fmt(x):
    return f"{x:.3f}".rstrip("0").rstrip(".") if isinstance(x, float) else str(x)


def scale(a, b, start, end):
    return lambda x: start + (end - start) * (x - a) / (b - a)


def mix(a, b, t):
    return "#" + "".join(
        f"{round((1-t)*int(a[i:i+2],16) + t*int(b[i:i+2],16)):02x}" for i in (1, 3, 5)
    )


def bins(values, low, high, n):
    counts = [0] * n
    for value in values:
        if low <= value <= high:
            counts[min(n - 1, int((value-low) * n / (high-low)))] += 1
    return counts


class Plot:
    def __init__(self, title, detail):
        self.root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                               viewBox="0 0 800 500", width="800", height="500", role="img")
        ET.SubElement(self.root, "title").text = title
        ET.SubElement(self.root, "desc").text = detail + " Synthetic example data."
        self.box(0, 0, 800, 500, WHITE)
        self.box(34, 24, 6, 44, TEAL)
        self.text(53, 41, title, 24, "start", INK, 700)
        self.text(53, 67, detail, 15, "start", DIM)

    def node(self, tag, **attrs):
        return ET.SubElement(self.root, tag, {k.replace("_", "-"): fmt(v) for k, v in attrs.items()})

    def text(self, x, y, label, size=14, align="middle", color=INK, weight=400):
        self.node("text", x=x, y=y, text_anchor=align, fill=color, font_size=size,
                  font_weight=weight, font_family="Arial, Helvetica, sans-serif").text = str(label)

    def line(self, x, y, xx, yy, color=GRID, width=1, dash="none"):
        self.node("line", x1=x, y1=y, x2=xx, y2=yy, stroke=color,
                  stroke_width=width, stroke_dasharray=dash)

    def box(self, x, y, w, h, color):
        self.node("rect", x=x, y=y, width=w, height=h, fill=color)

    def dot(self, x, y, r=4, color=TEAL, opacity=1):
        self.node("circle", cx=x, cy=y, r=r, fill=color, fill_opacity=opacity)

    def path(self, points, color=TEAL, width=2.5, fill="none", opacity=1):
        self.node("polyline" if fill == "none" else "polygon",
                  points=" ".join(f"{fmt(x)},{fmt(y)}" for x, y in points),
                  stroke=color, stroke_width=width, stroke_linejoin="round",
                  fill=fill, fill_opacity=opacity)

    def sector(self, x, y, inner, outer, start, end, color):
        def at(r, fraction):
            t = math.tau * fraction
            return f"{fmt(x + r * math.sin(t))},{fmt(y - r * math.cos(t))}"
        big = int(end - start > .5)
        d = f"M {at(outer,start)} A {outer} {outer} 0 {big} 1 {at(outer,end)}"
        d += f" L {at(inner,end)}"
        if inner:
            d += f" A {inner} {inner} 0 {big} 0 {at(inner,start)}"
        self.node("path", d=d+" Z", fill=color, stroke=WHITE, stroke_width=2)

    def interval(self, x1, x2, y, color=BLUE):
        self.line(x1, y, x2, y, color, 2.2)
        for x in (x1, x2):
            self.line(x, y-5, x, y+5, color, 2.2)

    def legend(self, labels, colors=COLORS, x=70, y=104, gap=145):
        for i, (label, color) in enumerate(zip(labels, colors)):
            self.dot(x+i*gap, y-5, 6, color)
            self.text(x+i*gap+13, y, label, 14, "start", DIM)

    def xaxis(self, left, right, top, bottom, ticks, title="", log=False, grid=True):
        tr = math.log if log else lambda v: v
        linear = scale(tr(ticks[0]), tr(ticks[-1]), left, right)

        def X(x):
            return linear(tr(x))

        for value in ticks:
            if grid:
                self.line(X(value), top, X(value), bottom)
            self.text(X(value), bottom+21, fmt(value), 13, color=DIM)
        self.line(left, bottom, right, bottom, DIM)
        if title:
            self.text((left+right)/2, bottom+47, title, 15, weight=600)
        return X

    def yaxis(self, left, right, top, bottom, ticks, title=""):
        Y = scale(ticks[0], ticks[-1], bottom, top)
        for value in ticks:
            self.line(left, Y(value), right, Y(value))
            self.text(left-11, Y(value)+5, fmt(value), 13, "end", DIM)
        if title:
            self.text(left, top-15, title, 15, "start", INK, 600)
        return Y

    def axes(self, xticks, yticks, xtitle, ytitle, rect=(82, 138, 747, 425)):
        left, top, right, bottom = rect
        Y = self.yaxis(left, right, top, bottom, yticks, ytitle)
        X = self.xaxis(left, right, top, bottom, xticks, xtitle, grid=False)
        return X, Y


def compare(d):
    p = Plot("Station activity and ride duration", "Monthly trips and estimated mean duration with 95% confidence intervals.")
    X = p.xaxis(128, 389, 126, 420, range(0, 101, 25), "Trips (thousands)")
    U = p.xaxis(469, 744, 126, 420, range(5, 31, 5), "Mean ride time (min)")
    for i, (label, count, mean, lo, hi) in enumerate(d):
        y = 153 + i*58
        p.text(113, y+5, label, 16, "end")
        p.box(X(0), y-12, X(count)-X(0), 24, TEAL)
        p.text(X(count)-7, y+5, count, 14, "end", WHITE, 600)
        p.interval(U(lo), U(hi), y)
        p.dot(U(mean), y, 7, BLUE)
    return p


def composition(d):
    p = Plot("How people reach the campus", "Each row represents all trips in that month. Labels show mode shares.")
    p.legend(["Walk", "Bicycle", "Rail", "Car"], x=144)
    X = p.xaxis(142, 750, 133, 423, range(0, 101, 20), "Share of trips (%)")
    for i, (month, *values) in enumerate(d):
        y = 168+72*i
        p.text(122, y+6, month, 16, "end")
        start = 0
        for value, color in zip(values, COLORS):
            pct = 100 * value / sum(values)
            p.box(X(start), y-21, X(pct)-X(0), 42, color)
            p.text(X(start+pct/2), y+5, f"{pct:.0f}%", 13, color=WHITE, weight=600)
            start += pct
    return p


def conditional(d):
    p = Plot("Delivery windows by service level", "One dot represents one of 100 orders in the selected service level.")
    p.legend(["On time", "Early", "Late"], x=182, gap=178)
    for i, (name, *counts) in enumerate(d):
        if sum(counts) != 100:
            raise ValueError("Each service must include 100 orders")
        x = 146+254*i
        p.text(x, 161, name, 18, weight=700)
        colors = [color for color, n in zip(COLORS, counts) for _ in range(n)]
        for j, color in enumerate(colors):
            p.dot(x-90+20*(j%10), 194+20*(j//10), 7, color)
        p.text(x, 429, f"{counts[0]}% on time", 19, color=TEAL, weight=700)
    return p


def heat_cell(p, x, y, w, h, label, value, color):
    p.box(x+1, y+1, w-2, h-2, mix("#eff5f7", color, value))
    p.text(x+w/2, y+h/2+6, label, 17, color=WHITE if value >= .68 else INK, weight=600)


def confusion(d):
    labels, counts = d["labels"], d["counts"]
    accuracy = sum(row[i] for i, row in enumerate(counts)) / sum(map(sum, counts))
    p = Plot("Travel mode classification", f"Counts by true and predicted class. Overall accuracy: {accuracy:.1%}.")
    p.text(143, 144, "Actual", 16, "end", DIM, 600)
    p.text(376, 108, "Predicted", 16, color=DIM, weight=600)
    p.text(682, 144, "Recall", 16, color=DIM, weight=600)
    for i, row in enumerate(counts):
        y = 160+89*i
        p.text(236+140*i, 144, labels[i], 16, weight=600)
        p.text(143, y+50, labels[i], 16, "end")
        p.text(682, y+50, f"{row[i]/sum(row):.1%}", 19, color=TEAL, weight=700)
        for j, value in enumerate(row):
            heat_cell(p, 166+140*j, y, 140, 89, value, value/max(map(max, counts)), TEAL)
    return p


def correlation(d):
    p = Plot("Weather and crop yield", "Pearson correlation across growing plots. Blue is positive and orange is negative.")
    cols = list(zip(*d["rows"]))
    for i, label in enumerate(d["labels"]):
        p.text(218+111*i, 115, label, 16, weight=600)
        p.text(145, 167+66*i, label, 16, "end")
        for j, col in enumerate(cols):
            r = stats.correlation(cols[i], col)
            heat_cell(p, 162+111*j, 129+66*i, 111, 66, f"{r:.2f}", min(1, abs(r)), BLUE if r>=0 else ORANGE)
    return p


def diagnostics(d):
    p = Plot("Checking a linear model", "The left panel tests for residual structure. The right compares residuals to normal quantiles.")
    x, y = zip(*d)
    a, b = stats.linear_regression(x, y)
    fitted = [a*v+b for v in x]
    resid = [v-f for v, f in zip(y, fitted)]
    X, Y = p.axes(range(0, 61, 10), range(-6, 7, 2), "Fitted value", "Residual", (66, 140, 368, 417))
    U, V = p.axes(range(-3, 4), range(-3, 4), "Normal quantile", "Residual / sample SD", (454, 140, 748, 417))
    p.line(X(0), Y(0), X(60), Y(0), DIM, 1.5, "6 4")
    p.line(U(-3), V(-3), U(3), V(3), DIM, 1.5, "6 4")
    for f, r in zip(fitted, resid):
        p.dot(X(f), Y(r), 4, TEAL, .8)
    sd = stats.stdev(resid)
    for i, r in enumerate(sorted(resid)):
        quantile = stats.NormalDist().inv_cdf((i+.5)/len(d))
        p.dot(U(quantile), V(r/sd), 4, BLUE, .75)
    return p


def diverging(d):
    p = Plot("Passenger views of city transit", "The zero line bisects neutral responses. Each row totals 100%.")
    colors = [ORANGE, GOLD, "#cdd9e2", MINT, TEAL]
    p.legend(["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"], colors, 52, 108, 149)
    X = p.xaxis(140, 752, 137, 415, [-80, -40, 0, 40, 80, 100], "Response share (%)")
    for i, (name, *values) in enumerate(d):
        y = 163+55*i
        p.text(124, y+5, name, 15, "end")
        start = -sum(values[:2]) - values[2]/2
        for value, color in zip(values, colors):
            p.box(X(start), y-16, X(value)-X(0), 32, color)
            if value >= 8 and color != colors[2]:
                p.text(X(start+value/2), y+5, value, 13, color=WHITE if color in [ORANGE, TEAL] else INK)
            start += value
    p.line(X(0), 136, X(0), 415, INK, 1.3)
    return p


def longtail(d):
    p = Plot("Transfer times and unusually slow files", "Boxes show the middle 50%. Whiskers extend to the last observations within 1.5 IQR.")
    p.legend(["Individual run", "Median", "Outlier"], [TEAL, BLUE, ORANGE], 162, gap=180)
    X = p.xaxis(125, 741, 131, 420, range(0, 61, 10), "Transfer time (s)")
    for i, (label, values) in enumerate(d):
        y = 166+i*98
        q1, med, q3 = stats.quantiles(values, method="inclusive")
        gap = 1.5*(q3-q1)
        inside = [v for v in values if q1-gap <= v <= q3+gap]
        p.text(109, y+6, label, 16, "end")
        p.interval(X(min(inside)), X(max(inside)), y, DIM)
        p.box(X(q1), y-15, X(q3)-X(q1), 30, MINT)
        p.line(X(med), y-15, X(med), y+15, BLUE, 4)
        for j, v in enumerate(values):
            p.dot(X(v), y+25+5*(j%4), 3.2, TEAL if v in inside else ORANGE, .76)
    return p


def frequency(d):
    p = Plot("Number of transfers on a trip", f"Each bar counts journeys with exactly that many transfers. Sample size: {sum(d)}.")
    Y = p.yaxis(83, 749, 135, 416, range(0, 61, 15), "Trips")
    for i, n in enumerate(d):
        x = 124+83*i
        color = TEAL if n == max(d) else BLUE
        p.box(x-26, Y(n), 52, Y(0)-Y(n), color)
        p.text(x, Y(n)-10, n, 16, color=color, weight=600)
        p.text(x, 440, i, 15, color=DIM)
    p.text(414, 473, "Transfers per trip", 15, weight=600)
    return p


def factorial(d):
    p = Plot("Greenhouse yield by treatment", "Each cell shows harvest mass in kg per plot. Darker cells indicate higher yields.")
    p.text(151, 116, "Water (L/day)", 15, "end", DIM, 600)
    p.text(442, 116, "Temperature (°C)", 15, color=DIM, weight=600)
    for j, t in enumerate(d["temperature"]):
        p.text(226+j*108, 150, t, 15)
    for i, (amount, row) in enumerate(zip(d["water"], d["yield"])):
        p.text(133, 207+70*i, amount, 15, "end")
        for j, value in enumerate(row):
            heat_cell(p, 172+j*108, 166+i*70, 108, 70, value, value / max(map(max, d["yield"])), TEAL)
    return p


def paired(d):
    p = Plot("Cycle counts before and after redesign", "The bars show daily counts. Each line connects the same site across the two surveys.")
    p.legend(["Before", "After"], x=81, gap=101)
    Y = p.yaxis(74, 385, 139, 420, range(0, 81, 20))
    p.text(498, 105, "Change by site", 16, "start", INK, 600)
    for i, (name, a, b) in enumerate(d):
        x, y = 113+77*i, 169+i*73
        p.box(x-23, Y(a), 21, Y(0)-Y(a), TEAL)
        p.box(x+2, Y(b), 21, Y(0)-Y(b), BLUE)
        p.text(x, 445, name)
        p.text(488, y+5, name, 14, "end")
        p.text(704, y+5, f"{b-a:+d}", 15, "start", INK, 600)
        y1, y2 = y+(b-a)*.75, y-(b-a)*.75
        p.line(529, y1, 665, y2, DIM, 2)
        for u, v, n, c in [(529, y1, a, TEAL), (665, y2, b, BLUE)]:
            p.dot(u, v, 14, c)
            p.text(u, v+5, n, 14, color=WHITE, weight=600)
    return p


def forest(d):
    p = Plot("Risk of a repeat visit", "Intervals show 95% confidence limits. A risk ratio of 1 indicates equal risk.")
    X = p.xaxis(172, 556, 133, 418, [.25, .5, 1, 2], "Risk ratio (log scale)", log=True)
    p.text(52, 111, "Region", 16, "start", INK, 600)
    p.text(673, 111, "Estimate [95% CI]", 16, weight=600)
    p.line(X(1), 133, X(1), 418, DIM, 2, "5 4")
    for i, (label, value, lo, hi) in enumerate(d):
        y = 157+i*57
        summary = i == len(d)-1
        weight = 700 if summary else 400
        p.text(52, y+5, label, 15, "start", INK, weight)
        p.text(673, y+5, f"{value:.2f} [{lo:.2f}, {hi:.2f}]", 15, weight=weight)
        if summary:
            p.line(48, y-28, 752, y-28, DIM)
            p.path([(X(lo), y), (X(value), y-10), (X(hi), y), (X(value), y+10)], TEAL, 1, TEAL)
        else:
            p.interval(X(lo), X(hi), y)
            p.box(X(value)-6, y-6, 12, 12, BLUE)
    return p


def histogram(d):
    p = Plot("Trip duration in two districts", "Both panels count journeys using the same five-minute intervals and vertical scale.")
    rows = [bins(values, 0, 80, 16) for values in d.values()]
    limit = math.ceil(max(map(max, rows))/5)*5
    for i, (label, counts) in enumerate(zip(d, rows)):
        left = 74+i*365
        X, Y = p.axes(range(0, 81, 20), range(0, limit+1, 5), "Duration (min)", f"{label} / trips",
                      (left, 138, left+302, 419))
        for j, n in enumerate(counts):
            p.box(X(5*j), Y(n), X(5)-X(0)-1, Y(0)-Y(n), COLORS[i])
    return p


def waterfall(d):
    p = Plot("From opening balance to closing balance", "Green steps add cash. Orange steps subtract cash. Blue bars show balances.")
    Y = p.yaxis(80, 755, 129, 420, range(0, 361, 60), "Cash ($k)")
    total = 0
    for i, (label, change) in enumerate(d+[["Close", sum(v for _, v in d)]]):
        x = 124+84*i
        balance = i in (0, len(d))
        start = 0 if balance else total
        total = start+change
        color = BLUE if balance else TEAL if change >= 0 else ORANGE
        if i < len(d):
            p.line(x+27, Y(total), x+57, Y(total), DIM, 1.2, "4 3")
        p.box(x-27, Y(max(start,total)), 54, abs(Y(total)-Y(start)), color)
        p.text(x, Y(max(start,total))-10 if change>=0 else Y(total)+19,
               change if balance else f"{change:+}", 15, color=color, weight=600)
        p.text(x, 447, label)
    return p


def regression(p, X, Y, pairs, color, opacity):
    x, y = zip(*pairs)
    a, b = stats.linear_regression(x, y)
    for u, v in pairs:
        p.dot(X(u), Y(v), 3.4, color, opacity)
    p.line(X(min(x)), Y(a*min(x)+b), X(max(x)), Y(a*max(x)+b), color, 2.8)
    return a, b


def joint(d):
    p = Plot("Airflow and cooling rate", "Darker tiles indicate higher joint density. The line is a least-squares fit.")
    # Evaluate a product Gaussian kernel at the center of each tile.
    weights = []
    for i in range(50):
        for j in range(30):
            x, y = (i+.5)*.2, (j+.5)*2
            w = sum(math.exp(-.5*(((x-u)/.64)**2+((y-v)/3.2)**2)) for u, v in d)
            weights.append((i, j, w))
    X, Y = scale(0, 10, 85, 740), scale(0, 60, 420, 138)
    peak = max(w for _, _, w in weights)
    for i, j, w in weights:
        p.box(X(.2*i), Y(2*j+2), 13.3, 9.6, mix("#f5f9fa", "#67c7b6", w/peak))
    p.axes(range(0, 11, 2), range(0, 61, 10), "Air speed (m/s)", "Cooling (°C/min)", (85, 138, 740, 420))
    a, b = regression(p, X, Y, d, INK, .65)
    p.text(740, 121, f"Fit: y = {a:.2f}x + {b:.2f}", 15, "end", TEAL, 600)
    return p


def squares(d):
    p = Plot("Spaces in the neighborhood plan", "Each small tile represents one room. The number of rooms sets the area of each block.")
    for i, (label, n) in enumerate(d):
        side = math.ceil(math.sqrt(n))
        cx = 113+191*i
        for j in range(n):
            p.box(cx-side*14+(j%side)*28, 328-28*(1+j//side), 26, 26, COLORS[i])
        p.text(cx, 360, label, 17, weight=600)
        p.text(cx, 395, f"{n} rooms", 16, color=COLORS[i])
    return p


def nested(d):
    p = Plot("Routes and pass types", "Ring angles and mosaic areas encode the same trip counts. Columns are sized by route totals.")
    total = sum(a+b for _, a, b in d)
    p.legend([row[0] for row in d], x=95, gap=117)
    p.text(600, 106, "Dark = monthly   /   Light = single", 14, color=DIM)
    start = 0
    for i, (name, a, b) in enumerate(d):
        middle = start + a/total
        end = middle + b/total
        color = COLORS[i]
        light = mix(WHITE, color, .38)
        p.sector(207, 290, 58, 101, start, end, color)
        p.sector(207, 290, 101, 150, start, middle, color)
        p.sector(207, 290, 101, 150, middle, end, light)
        x = 425+325*start
        w = 325*(end-start)
        for v, lo, hi, shade in [(a, start, middle, color), (b, middle, end, light)]:
            theta = math.pi*(lo+hi)
            pos = 143 if lo == start else 143+270*a/(a+b)
            h = 270*v/(a+b)
            ink = INK if shade == light else WHITE
            p.text(207+125*math.sin(theta), 295-125*math.cos(theta), v, 16, color=ink, weight=600)
            p.box(x+1, pos+1, w-2, h-2, shade)
            p.text(x+w/2, pos+h/2+6, v, 17, color=ink, weight=600)
        p.text(x+w/2, 443, name, 16, color=color, weight=600)
        start = end
    p.text(207, 286, total, 23, weight=700)
    p.text(207, 308, "trips", color=DIM)
    return p


def matrix(d):
    p = Plot("Pairwise patterns across growing plots", "The diagonal shows marginal counts. Scatterplots appear below it and Pearson r above it.")
    cols = list(zip(*d["rows"]))
    for i, label in enumerate(d["labels"]):
        p.text(121, 184+112*i, label, 16, "end", INK, 600)
        p.text(244+194*i, 108, label, 16, weight=600)
        for j, xs in enumerate(cols):
            x, y = 150+j*194, 125+i*112
            ys = cols[i]
            p.box(x, y, 188, 106, "#eff5f7")
            if i == j:
                counts = bins(xs, min(xs), max(xs), 10)
                for k, n in enumerate(counts):
                    h = 84*n/max(counts)
                    p.box(x+10+k*17, y+96-h, 15, h, TEAL)
            elif i > j:
                X = scale(min(xs), max(xs), x+10, x+178)
                Y = scale(min(ys), max(ys), y+96, y+10)
                for u, v in zip(xs, ys):
                    p.dot(X(u), Y(v), 3.4, BLUE, .7)
            else:
                r = stats.correlation(xs, ys)
                p.text(x+94, y+60, f"r = {r:.2f}", 19, color=TEAL if r >= 0 else ORANGE, weight=600)
    return p


def pca(d):
    p = Plot("Principal axes of two sensor readings", "Both readings use the same unit. Percentages give the share of variance along each axis.")
    x, y = zip(*(pt for _, group in d for pt in group))
    u, v = stats.mean(x), stats.mean(y)
    xx, yy, xy = stats.variance(x), stats.variance(y), stats.covariance(x, y)
    # Rotate the centered points into the eigenbasis of the 2x2 covariance matrix.
    theta = .5 * math.atan2(2*xy, xx-yy)
    c, s = math.cos(theta), math.sin(theta)
    share = .5 + math.hypot(xx-yy, 2*xy)/(2*(xx+yy))
    proj = [[(c*(a-u)+s*(b-v), -s*(a-u)+c*(b-v)) for a, b in group] for _, group in d]
    xlim = 10*math.ceil(max(abs(a) for group in proj for a, b in group)/10)
    ylim = 5*math.ceil(max(abs(b) for group in proj for a, b in group)/5)
    unit = min(314/xlim, 136/ylim)
    rect = 400-xlim*unit, 278-ylim*unit, 400+xlim*unit, 278+ylim*unit
    X, Y = p.axes(range(-xlim, xlim+1, 10), range(-ylim, ylim+1, 5),
                  f"PC1 ({share:.1%})", f"PC2 ({1-share:.1%})", rect)
    p.line(X(0), Y(ylim), X(0), Y(-ylim), DIM, 1.4, "5 5")
    p.line(X(-xlim), Y(0), X(xlim), Y(0), DIM, 1.4, "5 5")
    p.legend([f"Batch {name}" for name, _ in d], [TEAL, ORANGE], x=511, gap=115)
    for group, color in zip(proj, [TEAL, ORANGE]):
        for a, b in group:
            p.dot(X(a), Y(b), 5, color, .8)
    return p


def calibration(d):
    p = Plot("How well do probabilities match events?", "Dots compare predicted and observed rates. The vertical spans are 95% Wilson intervals.")
    X, Y = p.axes(PROBS, PROBS, "Mean predicted probability", "Observed proportion", (98, 131, 737, 422))
    p.line(X(0), Y(0), X(1), Y(1), DIM, 1.7, "6 4")
    p.path([(X(x), Y(k/n)) for x, n, k in d], TEAL)
    z = 1.96
    for x, n, k in d:
        rate = k/n
        center = (k+z*z/2)/(n+z*z)
        half = z*math.sqrt(n*rate*(1-rate)+z*z/4)/(n+z*z)
        p.line(X(x), Y(center-half), X(x), Y(center+half), BLUE, 2)
        p.dot(X(x), Y(rate), 6, TEAL)
    return p


def bubbles(d):
    p = Plot("Store size, reach and sales", "Bubble area is proportional to annual sales. The table gives the values for each store.")
    X, Y = p.axes(range(0, 61, 15), range(20, 101, 20), "Store area (100 m²)", "Reach (%)", (73, 139, 442, 420))
    for x, label in zip([510, 576, 644, 721], ["Store", "Area", "Reach", "$k"]):
        p.text(x, 148, label, 14, color=DIM, weight=600)
    for i, (name, area, reach, sales) in enumerate(d):
        p.dot(X(area), Y(reach), 1.38*math.sqrt(sales), TEAL, .9)
        p.text(X(area), Y(reach)+5, name, 15, color=WHITE, weight=600)
        p.line(484, 164+i*43, 754, 164+i*43)
        for x, label in zip([510, 576, 644, 721], [name, area, f"{reach}%", sales]):
            p.text(x, 191+43*i, label, 15)
    return p


def hexbin(d):
    p = Plot("Temperature response in two settings", "Group-specific regression fits at left. Darker cells at right contain more observations.")
    p.legend(list(d), x=77, gap=125)
    X, Y = p.axes(range(0, 11, 2), range(0, 61, 10), "Exposure (h)", "Temperature (°C)", (71, 147, 368, 420))
    U, V = p.axes(range(0, 11, 2), range(0, 61, 10), "Exposure (h)", "Temperature (°C)", (454, 147, 751, 420))
    radius = 10
    cells = Counter()

    def center(col, row):
        return (U(0) + radius*math.sqrt(3)*(col+.5*(row%2)), V(0)-radius*1.5*row)

    for pairs, color in zip(d.values(), COLORS):
        regression(p, X, Y, pairs, color, .45)
        for a, b in pairs:
            u, v = U(a), V(b)
            # Find the nearest center across neighboring, staggered rows.
            row = round((V(0)-v)/(1.5*radius))
            col = round((u-U(0))/(math.sqrt(3)*radius))
            nearest = min((center(i, j) for i in range(col-1, col+2) for j in range(row-1, row+2)),
                          key=lambda xy: (u-xy[0])**2+(v-xy[1])**2)
            cells[nearest] += 1
    peak = max(cells.values())
    p.text(751, 105, f"Counts per filled cell: 1 to {peak}", 14, "end", DIM)
    for (u, v), n in cells.items():
        points = [(u+radius*math.sin(i*math.pi/3), v+radius*math.cos(i*math.pi/3)) for i in range(6)]
        p.path(points, WHITE, 1, mix("#c1e5df", "#005d57", n/peak))
    return p


def ridges(d):
    p = Plot("Journey times across the day", "Curves are Gaussian density estimates with a common bandwidth of 2.5 minutes.")
    X = p.xaxis(119, 745, 102, 420, range(0, 61, 10), "Duration (min)")
    for i, (label, values) in enumerate(d.items()):
        base = 177+81*i
        p.text(99, base-8, label, 16, "end")
        p.line(X(0), base, X(60), base)
        points = [(X(0), base)]
        for j in range(181):
            t = j/3
            density = sum(math.exp(-.5*((t-v)/2.5)**2) for v in values)/(len(values)*2.5*math.sqrt(math.tau))
            points.append((X(t), base-1040*density))
        points.append((X(60), base))
        p.path(points, COLORS[i], 2, COLORS[i], .31)
    return p


def sensitivity(d):
    p = Plot("Which input shifts operating cost?", "Change one input at a time and keep all other inputs at their baseline values.")
    p.legend(list(d["runs"]), x=322)
    X, Y = p.axes([-20, -10, -5, 0, 5, 10, 20], range(100, 181, 20), "Input change (%)", "Cost ($k)")
    p.line(X(0), Y(100), X(0), Y(180), DIM, 1.4, "5 5")
    for values, color in zip(d["runs"].values(), COLORS):
        pts = [(X(x), Y(y)) for x, y in zip(d["change"], values)]
        p.path(pts, color)
        for x, y in pts:
            p.dot(x, y, 5, color)
    return p


def pie(d):
    p = Plot("Commuting modes across both peaks", "The pie combines both periods. The opposing bars show trip counts by time of day.")
    p.legend([name for name, _, _ in d], x=89, gap=164)
    p.text(224, 150, "All trips", 16, weight=600)
    p.text(483, 150, "Morning", 16, weight=600)
    p.text(672, 150, "Evening", 16, weight=600)
    total = sum(a+b for _, a, b in d)
    start = 0
    for i, (label, a, b) in enumerate(d):
        share = (a+b)/total
        theta = math.tau * (start + share/2)
        color, y = COLORS[i], 202+65*i
        p.sector(224, 307, 0, 139, start, start+share, color)
        p.text(224+88*math.sin(theta), 313-88*math.cos(theta), f"{share:.1%}", 15, color=WHITE, weight=600)
        start += share
        p.text(576, y+5, label, 15, weight=600)
        p.box(544-3*a, y-13, 3*a, 26, color)
        p.box(608, y-13, 3*b, 26, color)
        p.text(536-3*a, y+5, a, 15, "end")
        p.text(616+3*b, y+5, b, 15, "start")
    return p


def costs(d):
    p = Plot("Monthly production costs", "Layer thickness measures each component. The upper edge gives total monthly cost.")
    p.legend(list(d), x=299)
    X, Y = p.axes(range(1, 13), range(0, 161, 40), "Month", "Cost ($k)")
    base = [0]*12
    for layer, color in zip(d.values(), COLORS):
        top = [a+b for a, b in zip(base, layer)]
        points = [(X(i), Y(v)) for i, v in enumerate(top, 1)]
        points += [(X(i), Y(v)) for i, v in reversed(list(enumerate(base, 1)))]
        p.path(points, WHITE, 1.5, color, .94)
        base = top
    return p


def area_under(points):
    return sum((x2-x1)*(y1+y2)/2 for (x1, y1), (x2, y2) in zip(points, points[1:]))


def roc(d):
    pos, neg = Counter(d["positive"]), Counter(d["negative"])
    pts = [(0, 0)]
    tp = fp = 0
    mark = pts[0]
    for value in sorted(set(pos) | set(neg), reverse=True):
        # Update all samples tied at a threshold together.
        tp += pos[value]
        fp += neg[value]
        pts.append((fp/neg.total(), tp/pos.total()))
        if value >= .5:
            mark = pts[-1]
    p = Plot("Receiver operating characteristic", "Scores at or above the threshold count as positive. The dashed diagonal is the chance baseline.")
    X, Y = p.axes(PROBS, PROBS, "False positive rate", "True positive rate", (95, 131, 733, 417))
    p.line(X(0), Y(0), X(1), Y(1), DIM, 1.5, "6 4")
    p.path([(X(x), Y(y)) for x, y in pts], TEAL, 3)
    p.dot(X(mark[0]), Y(mark[1]), 7, ORANGE)
    p.text(696, 348, f"AUC {area_under(pts):.3f}", 22, "end", TEAL, 700)
    p.legend(["Threshold 0.50"], [ORANGE], 571, 380)
    return p


def lorenz(d):
    p = Plot("Distribution of orders across stores", "Stores are ranked by order volume. The dashed line shows equal shares.")
    X, Y = p.axes(PROBS, PROBS, "Cumulative share of stores", "Cumulative share of orders", (92, 141, 739, 420))
    p.line(X(0), Y(0), X(1), Y(1), DIM, 1.5, "6 4")
    labels = []
    for (name, values), color in zip(d.items(), COLORS):
        pts, total = [(0, 0)], 0
        for i, n in enumerate(sorted(values), 1):
            total += n
            pts.append((i/len(values), total/sum(values)))
        labels.append(f"{name}  /  Gini {1-2*area_under(pts):.3f}")
        p.path([(X(x), Y(y)) for x, y in pts], color, 2.6)
        for x, y in pts:
            p.dot(X(x), Y(y), 4, color)
    p.legend(labels, x=343, gap=211)
    return p


DRAW = {"stat-" + fn.__name__: fn for fn in (
    compare, composition, conditional, confusion, correlation, diagnostics, diverging,
    longtail, frequency, factorial, paired, forest, histogram, waterfall, joint, squares,
    nested, matrix, pca, calibration, bubbles, hexbin, ridges, sensitivity, pie, costs, roc, lorenz
)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "figures")
    parser.add_argument("--only", choices=DRAW)
    args = parser.parse_args()
    data = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    args.out.mkdir(parents=True, exist_ok=True)
    for name in ([args.only] if args.only else DRAW):
        drawing = DRAW[name](data[name])
        ET.indent(drawing.root)
        ET.ElementTree(drawing.root).write(args.out / (name + ".svg"), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
