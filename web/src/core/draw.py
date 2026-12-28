"""Rebuild editable vector figures from synthetic inputs. Python 3.10+, no packages."""
import argparse
import json
from pathlib import Path
from statistics import linear_regression, quantiles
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

def forecast(d):
    g = figure("Hourly electricity demand")
    line(g, 43, 76, 79, 76, INK, 3)
    dot(g, 61, 76, 5, INK)
    label(g, 89, 82, "Observed", anchor="start")
    line(g, 214, 76, 254, 76, TEAL, 3, "8 4")
    label(g, 264, 82, "Forecast median", anchor="start")
    bands = [("90", "#cfe8ef"), ("50", "#82c8cc")]
    for i, (level, shade) in enumerate(bands):
        box(g, 474 + 147*i, 66, 27, 19, shade)
        label(g, 510 + 147*i, 82, level + "% PI", anchor="start")
    x = axis(g, 96, range(6, 25, 3), "Hour of day")
    y = ordinate(g, range(30, 91, 10), "Demand (MW)")
    past = [(x(t), y(v)) for t, v in enumerate(d["observed_mw"], d["start_hour"])]
    origin = d["start_hour"] + len(past) - 1

    def projected(series):
        return [past[-1]] + [(x(t), y(v)) for t, v in enumerate(d[series], origin + 1)]

    for level, shade in bands:
        points = projected("upper_" + level) + projected("lower_" + level)[::-1]
        path(g, points, "none", fill=shade)
    line(g, x(origin), 109, x(origin), 414, GRAY, 1.6, "6 6")
    path(g, past, INK, 3.6)
    path(g, projected("median_mw"), TEAL, 3.6, dash="9 5")
    for a, b in past:
        dot(g, a, b, 5.5, INK)
    return g


def intervals(d):
    g = figure("Change in mean wait time")
    label(g, 38, 79, "Intervention minus baseline", 19, "start", GRAY)
    label(g, 750, 79, "Difference with 95% CI", 18, "end", GRAY)
    x = axis(g, 165, range(-8, 7, 2), "Difference (min)", True)
    line(g, x(0), 105, x(0), 414, INK, 1.6, "5 4")
    for i, (name, value, low, high) in enumerate(d["rows"]):
        y = 133 + i * 50
        label(g, 143, y+7, name, 20, "end")
        line(g, x(low), y, x(high), y, TEAL, 4)
        for end in (low, high):
            line(g, x(end), y-8, x(end), y+8, TEAL, 2)
        dot(g, x(value), y, 8.5, INK)
        label(g, x(high)+11, y+6, f"{value:+.1f}", 17, "start", bold=True)
    return g


def sensitivity(d):
    g = figure("Operating cost sensitivity")
    for i, (name, color) in enumerate([("−10% input", AZURE), ("+10% input", AMBER)]):
        box(g, 431+170*i, 64, 31, 17, color)
        label(g, 473+170*i, 79, name, anchor="start")
    x = axis(g, 188, range(-10, 11, 2), "Change from baseline (%)", True)
    for i, (name, lo, hi) in enumerate(sorted(d["rows"], key=lambda r: -abs(r[2]-r[1]))):
        y = 133 + i * 50
        label(g, 165, y+7, name, 20, "end")
        for value, color in ((lo, AZURE), (hi, AMBER)):
            box(g, min(x(value), x(0)), y-14, abs(x(value)-x(0)), 28, color)
            side = 1 if value > 0 else -1
            label(g, x(value)+8*side, y+6, f"{value:+.1f}", anchor="start" if side > 0 else "end")
    line(g, x(0), 105, x(0), 414, INK, 1.6)
    return g


def residuals(d):
    g = figure("Daily demand forecast errors")
    label(g, 38, 80, "Observed minus predicted", 19, "start", GRAY)
    x = axis(g, 96, range(0, 31, 5), "Day")
    y = ordinate(g, range(-8, 9, 4), "Residual (MW)")
    line(g, 96, y(0), 755, y(0), INK, 2)
    pairs = zip(d["observed_mw"], d["predicted_mw"], strict=True)
    for day, (actual, estimate) in enumerate(pairs, 1):
        error = actual - estimate
        color = TEAL if error > 0 else AMBER
        line(g, x(day), y(0), x(day), y(error), color, 3)
        dot(g, x(day), y(error), 6, color)
    return g


def heatmap(d):
    g = figure("Weekly occupancy")
    shades = ["#e5f3f4", "#b6dddc", "#75b9b9", "#257c89", "#104765"]
    label(g, 360, 80, "Occupancy (%)", 17, "start", GRAY)
    for i, color in enumerate(shades):
        box(g, 513+47*i, 66, 47, 15, color)
    for i in range(6):
        label(g, 513+47*i, 60, i*20, 15, color=GRAY)
    for i, (day, row) in enumerate(zip(d["weekdays"], d["occupancy_pct"], strict=True)):
        label(g, 115, 133+i*45, day, 19, "end")
        for j, n in enumerate(row):
            k = min(4, int(n // 20))
            box(g, 135+j*103, 104+i*45, 100, 42, shades[k])
            label(g, 185+j*103, 132+i*45, n, 19, color=INK if k < 3 else "white")
    for j, start in enumerate(d["start_hours"]):
        label(g, 185+j*103, 447, f"{start:02}:00", color=GRAY)
    label(g, 444, 481, "Start of four-hour window", 20)
    return g


def workflow(d):
    g = figure("Rolling-origin evaluation")
    colors = [AZURE, TEAL, AMBER]
    for j, text in enumerate(["Train", "Validate", "Held-out test"]):
        box(g, 148+196*j, 70, 31, 18, colors[j])
        label(g, 189+196*j, 86, text, 19, "start")
    for j, month in enumerate(d["periods"]):
        label(g, 164+52*j, 139, month, 17, color=GRAY)
    for i, length in enumerate(d["training_lengths"]):
        last = i == len(d["training_lengths"]) - 1
        y = 155 + 52*i + 24*last
        if last:
            line(g, 40, y-17, 761, y-17)
        label(g, 117, y+25, "Final" if last else f"Fold {i+1}", 19, "end")
        for j in range(len(d["periods"])):
            color = "#ecf0f4"
            if j < length:
                color = colors[0]
            elif j < length + d["evaluation_length"]:
                color = colors[1 + last]
            box(g, 140+52*j, y, 48, 36, color)
    for i, text in enumerate(["Tune across folds", "Freeze settings", "Score once"]):
        label(g, 169+242*i, 449, text, 21, color=colors[i], bold=True)
        if i < 2:
            x = 271+242*i
            line(g, x, 442, x+42, 442, GRAY, 2)
            path(g, [(x+33, 435), (x+42, 442), (x+33, 449)], GRAY, 2)
    return g


def scatter(d):
    g = figure("Peak load and temperature")
    x = axis(g, 96, range(5, 36, 5), "Air temperature (°C)")
    y = ordinate(g, range(20, 81, 10), "Peak demand (MW)")
    for i, (group, color) in enumerate((("weekdays", TEAL), ("weekends", AMBER))):
        rows = d[group]
        xs, ys = zip(*rows)
        slope, intercept = linear_regression(xs, ys)
        ends = [min(xs), max(xs)]
        dash = "9 6" if i else None
        path(g, [(x(t), y(slope*t + intercept)) for t in ends], color, dash=dash)
        key = 70 + 205*i
        line(g, key-21, 75, key+21, 75, color, 3, dash)
        label(g, key+34, 81, group.capitalize(), 19, "start")
        for a, b in [(key, 75)] + [(x(t), y(v)) for t, v in rows]:
            if i:
                box(g, a-5, b-5, 10, 10, color, stroke="white", stroke_width=1.3)
            else:
                dot(g, a, b, 6.5, color)
    label(g, 749, 81, "Lines show least-squares fits", 17, "end", GRAY)
    return g


def distribution(d):
    g = figure("Waiting times by plan")
    label(g, 38, 80, "Median and middle 50% with full range", 18, "start", GRAY)
    dot(g, 566, 74, 6)
    label(g, 582, 80, "Individual waits", 18, "start", GRAY)
    x = axis(g, 146, range(0, 31, 5), "Waiting time (min)", True)
    for i, (name, samples) in enumerate(d["wait_minutes"].items()):
        y = 136 + 101*i
        label(g, 116, y+8, name, 21, "end", bold=True)
        label(g, 116, y+34, f"n = {len(samples)}", 17, "end", GRAY)
        q1, median, q3 = quantiles(samples, method="inclusive")
        line(g, x(min(samples)), y, x(max(samples)), y, INK, 2)
        for end in (min(samples), max(samples)):
            line(g, x(end), y-10, x(end), y+10, INK, 2)
        box(g, x(q1), y-16, x(q3)-x(q1), 32, "#c2e5e1", stroke=TEAL, stroke_width=2)
        line(g, x(median), y-16, x(median), y+16, INK, 4)
        stacks = {}
        for t in samples:
            dot(g, x(t), y+35+13*stacks.get(t, 0), 6)
            stacks[t] = stacks.get(t, 0) + 1
    return g


DRAW = {f.__name__: f for f in (forecast, intervals, sensitivity, residuals,
                                heatmap, workflow, scatter, distribution)}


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
