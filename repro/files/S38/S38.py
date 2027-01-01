"""S38 · 城市出行嵌入与隐性边界
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13850554/figure/F2/

python S38.py --data data.json --out figures --format svg pdf png
python S38.py --write-example copy.json
直接运行优先读取同目录 data.json。用 _style 改画布和主面板，固定颜色可在绘图函数中修改。
用 --panel a 单独导出一级面板。另核对整页共享图例、标注与跨面板连线。
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib import colors, patches, rc_context
from matplotlib.figure import Figure
from matplotlib.image import imread
from matplotlib.lines import Line2D
from matplotlib.path import Path as Shape
from matplotlib.ticker import MaxNLocator

INK, GRID, PAPER = "#243344", "#d6dee4", "#ffffff"
STYLE = {"font.family": ["DejaVu Sans", "Microsoft YaHei"] if sys.platform == "win32" else ["DejaVu Sans"],
         "font.size": 7.5, "axes.linewidth": .65, "axes.edgecolor": INK,
         "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
         "xtick.major.width": .55, "ytick.major.width": .55,
         "xtick.major.size": 2.4, "ytick.major.size": 2.4,
         "svg.fonttype": "none", "pdf.fonttype": 42, "ps.fonttype": 42,
         "lines.solid_capstyle": "round", "legend.frameon": False}


INK = "#181b1e"
GRID = "#dfe1e4"
STYLE.update({"font.family": ["Arial","DejaVu Sans","Microsoft YaHei"] if sys.platform=="win32" else ["DejaVu Sans"], "text.color":INK,"axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK,"axes.edgecolor":INK,"axes.linewidth":.73,"hatch.linewidth":.36,"savefig.facecolor":"white"})
ID = 'S38'
SEED = 1038
PALETTE = ['#662506', '#fdb462', '#7fc97f', '#ef3b2c', '#386cb0', '#a6cee3', '#fb9a99']
SIZE = (13.11, 6.74)
PANELS = [
    ('a', 'countyCluster', (0.009, 0.042, 0.698, 0.912)),
    ('b', 'distanceCounts', (0.815, 0.599, 0.168, 0.351)),
    ('c', 'neighborhoodZoom', (0.752, 0.058, 0.232, 0.414)),
]
MARKS = [[0.007, 0.991], [0.739, 0.988], [0.742, 0.496]]
DESIGN = {'letter': 13.56, 'font': 8.44}
# Natural Earth 1:10m 公开数据的选区与简化示例，非精测边界。https://www.naturalearthdata.com/about/terms-of-use/
NE_counties = {"Suffolk":[[[-71.0487,42.35944],[-71.03742,42.357],[-71.0277,42.35358],[-71.02001,42.34797],[-71.01456,42.33893],[-71.02986,42.33784],[-71.04231,42.33177],[-71.04678,42.32152],[-71.03844,42.30793],[-71.02721,42.30048],[-71.04027,42.28224],[-71.06737,42.2714],[-71.09684,42.26621],[-71.1099,42.24762],[-71.1426,42.23629],[-71.17542,42.2763],[-71.1912,42.28269],[-71.1647,42.30369],[-71.1522,42.29459],[-71.1167,42.32369],[-71.1069,42.34979],[-71.1226,42.35169],[-71.157,42.33009],[-71.1748,42.35079],[-71.12919,42.37144],[-71.10842,42.35088],[-71.07956,42.35777],[-71.06506,42.36906],[-71.06336,42.37311],[-71.07422,42.39066],[-71.05028,42.39286],[-71.0406,42.40179],[-71.02009,42.43829],[-71.02529,42.44489],[-71.0015,42.4383],[-70.96304,42.4383],[-70.97338,42.42512],[-70.97435,42.41645],[-70.96618,42.40038],[-70.96304,42.37836],[-70.96032,42.36905],[-70.9525,42.35944],[-70.96727,42.36074],[-70.98363,42.37661],[-70.99718,42.38056],[-71.00723,42.37759],[-71.00585,42.37079],[-70.99767,42.36367],[-70.98721,42.35944],[-71.00601,42.35712],[-71.02269,42.36664],[-71.03685,42.37246],[-71.0487,42.35944]]],"Middlesex":[[[-71.30632,42.70086],[-71.29631,42.70205],[-71.2884,42.70489],[-71.27365,42.71321],[-71.25908,42.72391],[-71.2406,42.67229],[-71.26179,42.65827],[-71.1714,42.61618],[-71.14862,42.61324],[-71.13529,42.59905],[-71.0573,42.60463],[-71.03383,42.58544],[-71.0282,42.57393],[-71.05801,42.57271],[-71.07103,42.55571],[-71.0753,42.53089],[-71.0412,42.52589],[-71.0356,42.50599],[-71.0542,42.47699],[-71.02009,42.43829],[-71.0406,42.40179],[-71.05028,42.39286],[-71.07422,42.39066],[-71.06336,42.37311],[-71.06506,42.36906],[-71.07956,42.35777],[-71.10842,42.35088],[-71.12919,42.37144],[-71.1748,42.35079],[-71.157,42.33009],[-71.179,42.31429],[-71.1647,42.30369],[-71.1912,42.28269],[-71.20409,42.28873],[-71.22735,42.31949],[-71.2699,42.32799],[-71.3271,42.31369],[-71.3081,42.27059],[-71.30257,42.24805],[-71.3321,42.24869],[-71.32962,42.23402],[-71.35206,42.20754],[-71.3438,42.20059],[-71.40438,42.1882],[-71.40218,42.17863],[-71.44396,42.17458],[-71.46372,42.15798],[-71.47788,42.15668],[-71.49711,42.16654],[-71.50712,42.18878],[-71.58319,42.19498],[-71.60284,42.21756],[-71.58738,42.25938],[-71.56743,42.26601],[-71.50594,42.26447],[-71.48621,42.31039],[-71.48648,42.32977],[-71.55125,42.32668],[-71.58535,42.31117],[-71.62564,42.34948],[-71.61005,42.35768],[-71.60791,42.37048],[-71.58021,42.38717],[-71.60393,42.39773],[-71.55905,42.41197],[-71.5422,42.46164],[-71.5589,42.47402],[-71.53139,42.52028],[-71.53887,42.5429],[-71.58033,42.55042],[-71.59474,42.54329],[-71.62912,42.54773],[-71.63959,42.52993],[-71.67861,42.53028],[-71.66461,42.61158],[-71.77292,42.64328],[-71.77532,42.63658],[-71.84472,42.63778],[-71.85842,42.63368],[-71.85782,42.67498],[-71.89709,42.70382],[-71.89726,42.71534],[-71.30632,42.70086]]],"Norfolk":[[[-70.82107,42.26751],[-70.7838,42.25967],[-70.77655,42.25626],[-70.78424,42.24066],[-70.78871,42.22296],[-70.82693,42.20067],[-70.84085,42.21313],[-70.85298,42.23987],[-70.84461,42.2605],[-70.82107,42.26751]],[[-70.99348,42.31098],[-70.99889,42.28376],[-70.98351,42.27961],[-70.96288,42.28022],[-70.9525,42.26724],[-70.95531,42.26179],[-70.96618,42.25381],[-70.96618,42.24958],[-70.96178,42.24624],[-70.95531,42.24331],[-70.94953,42.24282],[-70.94689,42.24649],[-70.9405,42.246],[-70.92577,42.25039],[-70.91485,42.22442],[-70.92464,42.15749],[-71.2608,42.02489],[-71.36356,41.98547],[-71.3849,41.98478],[-71.38708,42.01582],[-71.43893,42.01641],[-71.49798,42.01553],[-71.49812,42.09328],[-71.50086,42.11797],[-71.47796,42.13186],[-71.47788,42.15668],[-71.46372,42.15798],[-71.44396,42.17458],[-71.40218,42.17863],[-71.40438,42.1882],[-71.3438,42.20059],[-71.35206,42.20754],[-71.32962,42.23402],[-71.3321,42.24869],[-71.30257,42.24805],[-71.3081,42.27059],[-71.3271,42.31369],[-71.2699,42.32799],[-71.22735,42.31949],[-71.20409,42.28873],[-71.17542,42.2763],[-71.1426,42.23629],[-71.1099,42.24762],[-71.09684,42.26621],[-71.06737,42.2714],[-71.04027,42.28224],[-71.02721,42.30048],[-71.01781,42.3002],[-70.99348,42.31098]],[[-71.1647,42.30369],[-71.179,42.31429],[-71.157,42.33009],[-71.1226,42.35169],[-71.1069,42.34979],[-71.1167,42.32369],[-71.1522,42.29459],[-71.1647,42.30369]]],"Plymouth":[[[-70.84057,41.62889],[-70.85009,41.62954],[-70.84514,41.64467],[-70.88659,41.76006],[-70.90473,41.75795],[-70.92171,41.79085],[-71.02638,41.77923],[-71.01449,41.79937],[-71.03665,41.81632],[-70.97393,41.86078],[-70.99484,41.9259],[-71.05053,41.96503],[-71.08019,42.09569],[-70.92464,42.15749],[-70.91485,42.22442],[-70.92577,42.25039],[-70.90954,42.25723],[-70.89851,42.26386],[-70.8872,42.25056],[-70.8754,42.25446],[-70.86734,42.26484],[-70.8671,42.27066],[-70.88012,42.27668],[-70.89192,42.29072],[-70.89908,42.30659],[-70.89851,42.31843],[-70.85578,42.28392],[-70.83141,42.26968],[-70.82107,42.26751],[-70.84461,42.2605],[-70.85298,42.23987],[-70.84085,42.21313],[-70.82693,42.20067],[-70.78871,42.22296],[-70.78424,42.24066],[-70.77655,42.25626],[-70.76159,42.24921],[-70.74181,42.23566],[-70.7163,42.21186],[-70.71373,42.20515],[-70.71312,42.17243],[-70.70836,42.17219],[-70.69587,42.16389],[-70.67821,42.14411],[-70.65298,42.10904],[-70.63097,42.09252],[-70.63614,42.07543],[-70.62776,42.05915],[-70.59756,42.0231],[-70.59219,42.02009],[-70.59081,42.01732],[-70.59679,42.01065],[-70.60676,42.00458],[-70.6173,42.00324],[-70.62792,42.00556],[-70.63781,42.01065],[-70.62361,42.01606],[-70.6173,42.01679],[-70.6293,42.04434],[-70.63891,42.05891],[-70.64835,42.06525],[-70.65575,42.05801],[-70.66511,42.01065],[-70.67504,42.01472],[-70.68285,42.01606],[-70.69034,42.01472],[-70.71483,42.00267],[-70.65494,41.9571],[-70.62369,41.95506],[-70.60497,41.95254],[-70.56583,41.95539],[-70.54499,41.94062],[-70.52965,41.90648],[-70.52392,41.86839],[-70.53165,41.84178],[-70.53311,41.81623],[-70.56528,41.7867],[-70.63253,41.76283],[-70.62172,41.74647],[-70.6306,41.74014],[-70.64,41.74095],[-70.64818,41.7342],[-70.65144,41.72199],[-70.65827,41.72199],[-70.68981,41.73969],[-70.71044,41.74803],[-70.71972,41.74616],[-70.7233,41.71377],[-70.72191,41.70161],[-70.71288,41.68781],[-70.73933,41.69013],[-70.74909,41.67975],[-70.75609,41.66303],[-70.77432,41.64623],[-70.78604,41.66047],[-70.79784,41.65888],[-70.80573,41.65103],[-70.805,41.64256],[-70.82112,41.635],[-70.84057,41.62889]]],"Essex":[[[-70.81428,42.8773],[-70.81534,42.87027],[-70.80724,42.83495],[-70.80915,42.82624],[-70.81827,42.82392],[-70.86376,42.82624],[-70.85363,42.81696],[-70.84415,42.812],[-70.82274,42.80443],[-70.81265,42.80524],[-70.80915,42.80443],[-70.80578,42.80126],[-70.80077,42.79255],[-70.80435,42.78038],[-70.7751,42.71634],[-70.78262,42.70893],[-70.81241,42.74213],[-70.8236,42.74986],[-70.81961,42.71874],[-70.79845,42.70189],[-70.74161,42.68163],[-70.75711,42.67548],[-70.76529,42.6743],[-70.7751,42.67479],[-70.75711,42.65721],[-70.70132,42.65331],[-70.70006,42.64061],[-70.68228,42.63219],[-70.67768,42.64134],[-70.67955,42.66795],[-70.67142,42.67711],[-70.65897,42.68431],[-70.63174,42.69461],[-70.63366,42.68004],[-70.62991,42.67206],[-70.62125,42.66869],[-70.60786,42.66795],[-70.59805,42.66498],[-70.6022,42.64867],[-70.59704,42.64061],[-70.59704,42.63447],[-70.61148,42.63451],[-70.61844,42.62885],[-70.62344,42.62047],[-70.63174,42.61274],[-70.64733,42.60452],[-70.66588,42.60647],[-70.6691,42.61168],[-70.67475,42.61229],[-70.68639,42.60647],[-70.69567,42.5974],[-70.70132,42.58857],[-70.70889,42.58181],[-70.81029,42.56281],[-70.8614,42.54694],[-70.878,42.53754],[-70.87059,42.53071],[-70.8789,42.52595],[-70.88512,42.51996],[-70.88931,42.51227],[-70.89167,42.50275],[-70.8778,42.50788],[-70.86433,42.5183],[-70.85412,42.52367],[-70.85009,42.51366],[-70.84032,42.50487],[-70.83821,42.49917],[-70.84675,42.49657],[-70.8553,42.49506],[-70.86075,42.49136],[-70.86522,42.48688],[-70.88512,42.47285],[-70.89167,42.46931],[-70.8994,42.46817],[-70.91552,42.46943],[-70.92211,42.46556],[-70.9254,42.45319],[-70.91755,42.44278],[-70.90429,42.43439],[-70.89167,42.42829],[-70.91637,42.42243],[-70.94367,42.44697],[-70.96304,42.4383],[-71.0015,42.4383],[-71.02529,42.44489],[-71.0542,42.47699],[-71.0356,42.50599],[-71.0412,42.52589],[-71.0753,42.53089],[-71.07103,42.55571],[-71.05801,42.57271],[-71.0282,42.57393],[-71.03383,42.58544],[-71.0573,42.60463],[-71.13529,42.59905],[-71.14862,42.61324],[-71.1714,42.61618],[-71.26179,42.65827],[-71.2406,42.67229],[-71.25908,42.72391],[-71.24548,42.73667],[-71.23786,42.74046],[-71.22756,42.74375],[-71.20803,42.7481],[-71.19621,42.75215],[-71.18586,42.76075],[-71.18181,42.76751],[-71.17272,42.78626],[-71.16486,42.79688],[-71.15163,42.80972],[-71.14099,42.81595],[-71.13293,42.81822],[-71.12302,42.81939],[-71.10598,42.81873],[-71.0945,42.81712],[-71.08332,42.81707],[-71.0738,42.81939],[-71.06076,42.82642],[-71.05336,42.83199],[-71.03864,42.84534],[-71.0225,42.85474],[-70.92556,42.88653],[-70.91642,42.8868],[-70.90451,42.8854],[-70.87092,42.87469],[-70.84997,42.87066],[-70.81428,42.8773]]],"Rockingham":[[[-70.74409,43.08381],[-70.75451,43.05899],[-70.73249,43.0633],[-70.70954,43.06517],[-70.70421,43.05891],[-70.70849,43.04523],[-70.71589,43.03217],[-70.71972,43.02757],[-70.72838,43.0113],[-70.78181,42.94912],[-70.80329,42.91389],[-70.81188,42.89313],[-70.81428,42.8773],[-70.84997,42.87066],[-70.87092,42.87469],[-70.90451,42.8854],[-70.91642,42.8868],[-70.92556,42.88653],[-71.0225,42.85474],[-71.03864,42.84534],[-71.05336,42.83199],[-71.06076,42.82642],[-71.0738,42.81939],[-71.08332,42.81707],[-71.0945,42.81712],[-71.10598,42.81873],[-71.12302,42.81939],[-71.13293,42.81822],[-71.14099,42.81595],[-71.15163,42.80972],[-71.16486,42.79688],[-71.17272,42.78626],[-71.18181,42.76751],[-71.18586,42.76075],[-71.19621,42.75215],[-71.20803,42.7481],[-71.22756,42.74375],[-71.23786,42.74046],[-71.24548,42.73667],[-71.2599,42.75578],[-71.34944,42.77182],[-71.36305,42.78397],[-71.36162,42.79979],[-71.3865,42.82338],[-71.42708,42.82488],[-71.45131,42.93068],[-71.37541,42.93918],[-71.39221,43.00898],[-71.39367,43.03839],[-71.35618,43.10196],[-71.31535,43.16229],[-71.24721,43.27419],[-71.02669,43.13808],[-71.07206,43.08174],[-70.98216,43.0823],[-70.93323,43.09019],[-70.88802,43.08252],[-70.87918,43.08605],[-70.85938,43.13363],[-70.80641,43.1367],[-70.74409,43.08381]]],"Strafford":[[[-70.96237,43.53111],[-70.96218,43.51604],[-70.96467,43.50179],[-70.96657,43.49693],[-70.9676,43.49065],[-70.96774,43.48194],[-70.96479,43.46736],[-70.96359,43.45066],[-70.96657,43.4396],[-70.97641,43.41502],[-70.97778,43.40911],[-70.97795,43.4022],[-70.97685,43.39451],[-70.97263,43.38311],[-70.96743,43.37481],[-70.96071,43.36663],[-70.92975,43.34024],[-70.86667,43.27105],[-70.828,43.2523],[-70.82194,43.24707],[-70.81706,43.2399],[-70.81359,43.22559],[-70.81325,43.21675],[-70.81457,43.20887],[-70.82463,43.17862],[-70.8259,43.16748],[-70.82512,43.16145],[-70.80641,43.1367],[-70.85938,43.13363],[-70.87918,43.08605],[-70.88802,43.08252],[-70.93323,43.09019],[-70.98216,43.0823],[-71.07206,43.08174],[-71.02669,43.13808],[-71.24721,43.27419],[-71.16013,43.35585],[-71.17874,43.43944],[-71.19221,43.51258],[-71.12773,43.573],[-71.11182,43.50693],[-71.08916,43.51273],[-71.06704,43.52731],[-71.0373,43.52968],[-71.02443,43.48297],[-70.96237,43.53111]]]}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def normalise(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


# 面板的相对位置和基础版式可在 JSON 中修改。局部间距、字距和固定色在对应绘图函数里。
_ORIGINAL_SIZE, _ORIGINAL_PANELS = SIZE, list(PANELS)
_ORIGINAL_STYLE, _ORIGINAL_PALETTE = dict(STYLE), list(PALETTE)

def _before_panel(fig):
    return tuple(map(len,(fig.axes,fig.texts,fig.legends,fig.artists,fig.patches,fig.lines,fig.images)))

def _panel_groups(fig):
    return (fig.axes,fig.texts,fig.legends,fig.artists,fig.patches,fig.lines,fig.images)

def _tag_panel(fig,start,key):
    """SVG 中保留图号及面板组名，包含该面板派生的子图和手写标注。"""
    def tag(obj,part):
        obj._gallery_key=key
        obj.set_gid(ID+'-'+key+'-'+part)
        for idx,child in enumerate(getattr(obj,'child_axes',[])):
            tag(child,part+'-detail'+str(idx+1))
    for kind,n,group in zip(('axis','label','key','element','patch','line','image'),start,_panel_groups(fig)):
        for j,obj in enumerate(group[n:]):tag(obj,kind+str(j+1))

def _letter(index,x,y,top_down=False):
    _,_,(x0,y0,_,h0)=_ORIGINAL_PANELS[index]
    _,_,(x1,y1,_,h1)=PANELS[index]
    return x+(x1-x0), y+(-1 if top_down else 1)*((y1+h1)-(y0+h0))

def _isolate(fig,key,demo):
    """收起其余面板。共享图例、跨面板引线与跨图注释请回看整页。"""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.transforms import Bbox
    from matplotlib.axes import Axes
    keep=[]
    for group in _panel_groups(fig):
        for obj in group:
            if getattr(obj,'_gallery_key',None)==key:
                if obj.get_visible():keep.append(obj)
            else:obj.set_visible(False)
    canvas=FigureCanvasAgg(fig)
    canvas.draw()
    renderer=canvas.get_renderer()
    boxes=[]
    for obj in keep:
        bounds=obj.get_tightbbox(renderer)
        if bounds is not None and np.isfinite(bounds.extents).all() and (bounds.width>0 or bounds.height>0):
            boxes.append(bounds.transformed(fig.dpi_scale_trans.inverted()))
    if not boxes:raise ValueError('面板没有可见元素 '+key)
    box=Bbox.union(boxes)
    if max(box.width,box.height)>48:raise ValueError('面板有远离画布的对象，请检查外置标签')
    crop=Bbox.from_extents(box.x0-.055,box.y0-(.179 if demo else .066),box.x1+.055,box.y1+.071)
    if demo:
        fig.text(box.x1/SIZE[0],(crop.y0+.022)/SIZE[1],ID+"   /   DEMO DATA",ha="right",va="bottom",
                 fontsize=6,color="#596b77")
    return crop


def configure(spec):
    """版式参数只在本次程序内生效。面板坐标用左下为原点的相对值。"""
    global SIZE, PALETTE, PANELS
    SIZE, PALETTE, PANELS = _ORIGINAL_SIZE, list(_ORIGINAL_PALETTE), list(_ORIGINAL_PANELS)
    STYLE.update(_ORIGINAL_STYLE)
    cfg = spec.get("_style", {})
    if not isinstance(cfg,dict):raise ValueError("_style 必须是对象")
    forbidden = set(cfg) - {"canvas_in", "panels", "palette", "font_family", "axis_pt"}
    if forbidden:
        raise ValueError("未知版式字段 " + ", ".join(sorted(forbidden)))
    def numbers(v, n):
        return (isinstance(v, (list, tuple)) and len(v) == n
                and all(type(x) in (int, float) and np.isfinite(x) for x in v))
    if "canvas_in" in cfg:
        x = cfg["canvas_in"]
        if not numbers(x, 2) or min(x) < 1 or max(x) > 32:
            raise ValueError("canvas_in 应给出 1 至 32 英寸的宽和高")
        SIZE = tuple(x)
    if "palette" in cfg:
        cols = cfg["palette"]
        if not isinstance(cols, list) or len(cols) < len(PALETTE) or not all(colors.is_color_like(c) for c in cols):
            raise ValueError("palette 需提供不短于原色板的有效颜色列表")
        PALETTE = list(cols)
    if "font_family" in cfg:
        family = cfg["font_family"]
        if not isinstance(family, list) or not family or not all(isinstance(v,str) and v.strip() for v in family):
            raise ValueError("font_family 请给字体名列表")
        STYLE["font.family"] = family
    if "axis_pt" in cfg:
        v = cfg["axis_pt"]
        if type(v) not in (float, int) or not 0 < v <= 8:
            raise ValueError("axis_pt 超过范围")
        STYLE["axes.linewidth"] = v
    positions = cfg.get("panels", {})
    if not isinstance(positions, dict) or set(positions) - {p[0] for p in PANELS}:
        raise ValueError("panels 面板键与当前图不符")
    for key, box in positions.items():
        if (not numbers(box, 4) or min(box[:2]) < 0 or min(box[2:]) <= 0
                or box[0]+box[2] > 1.00001 or box[1]+box[3] > 1.00001):
            raise ValueError(key + " 应为画布内的 [左, 下, 宽, 高]")
    PANELS = [(k, t, tuple(positions.get(k, box))) for k, t, box in PANELS]
    if type(spec.get("_demo")) is not bool:
        raise ValueError("保留布尔型 _demo。仅在全部换为自己的数据后才设为 false")
    if not spec["_demo"] and spec.get("_case"):
        raise ValueError("练习输入不能作为正式数据，请完整换数并移除 _case")
    if spec.get("_figure", ID) != ID:
        raise ValueError("输入与图号不符")
    missing = [k for k, _, _ in PANELS if not isinstance(spec.get(k), dict)]
    if missing:
        raise ValueError("缺少面板或其格式有误 " + ", ".join(missing))
    json.dumps(spec, default=normalise, allow_nan=False)


def editable_example():
    d = make_example()
    return {"_figure":ID, "_style":{"canvas_in":list(SIZE), "panels":{k:list(b) for k,t,b in PANELS},
                                  "palette":list(PALETTE), "font_family":STYLE["font.family"],
                                  "axis_pt":STYLE["axes.linewidth"]}, **d}


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    choice = p.add_mutually_exclusive_group()
    choice.add_argument("--write-example", type=Path, help="导出完整示例及可编辑参数，保留已有文件")
    choice.add_argument("--data", type=Path, help="改图用 JSON，素材相对该文件定位")
    p.add_argument("--out", type=Path, default=Path("figures"))
    p.add_argument("--format", choices=("svg","pdf","png"), nargs="+", default=["svg","pdf","png"])
    p.add_argument("--dpi", type=int, default=300)
    p.add_argument("--panel", help="单独输出一级面板，隐藏其余面板，检查共享图例")
    args = p.parse_args()
    if args.write_example:
        with args.write_example.open("x", encoding="utf-8") as f:
            json.dump(editable_example(), f, default=normalise, ensure_ascii=False, indent=2, allow_nan=False)
        return
    if not 48 <= args.dpi <= 1200:
        p.error("dpi 应在 48 至 1200 之间")
    data = args.data
    if not data:
        default = Path(__file__).resolve().with_name("data.json")
        data = default if default.is_file() else None
    spec = json.loads(data.read_text("utf-8-sig")) if data else editable_example()
    root = data.parent if data else Path(".")
    configure(spec)
    suffix = "_trial" if spec.get("_case") else "_demo" if spec["_demo"] else ""
    stem = ID + suffix
    crop = None
    if args.panel:
        rect = next((rect for k, t, rect in PANELS if k == args.panel), None)
        if rect is None:
            p.error("可选面板 " + ", ".join(k for k,t,r in PANELS))
        stem += "_panel_" + args.panel
    args.out.mkdir(parents=True,exist_ok=True)
    with rc_context({**STYLE, "svg.hashsalt":ID}):
        fig = render(spec,root)
        if args.panel:
            crop = _isolate(fig, args.panel, spec["_demo"])
        for ext in args.format:
            dest = args.out/(stem+"."+ext)
            meta = {"Creator":None, "Date":None} if ext=="svg" else (
                {"Creator":None, "Producer":None, "CreationDate":None} if ext=="pdf" else {"Software":None})
            fig.savefig(dest,dpi=args.dpi,bbox_inches=crop,metadata=meta)
            print(dest)



def plate_rect(ax,box,label="",fc=PAPER,ec=INK,fs=8.23,lw=.71,r=.0,tc=INK,bold=False,z=2,rotation=0,pattern="-"):
    x,y,w,h=box
    style=dict(fc=fc,ec=ec,lw=lw,zorder=z,ls=pattern)
    if r<0:a=patches.Ellipse((x+w/2,y+h/2),w,h,**style)
    elif r==0:a=patches.Rectangle((x,y),w,h,**style)
    else:a=patches.FancyBboxPatch((x,y),w,h,boxstyle=f"round,pad=0,rounding_size={r}",**style)
    ax.add_patch(a)
    if label:
        ax.text(x+.5*w,y+.5*h,label,fontsize=fs,color=tc,ha="center",va="center",rotation=rotation,
                weight="bold" if bold else "normal",zorder=z+.4,linespacing=1.16)
    return a


def wire(ax,pts,c=INK,lw=.851,head=6.53,ls="-",z=3,bend=0,alpha=1):
    v=np.asarray(pts,float)
    if len(v)>2 or not head:
        ax.plot(*(v[:-1] if head else v).T,color=c,lw=lw,ls=ls,zorder=z,alpha=alpha)
    if head:
        ax.add_patch(patches.FancyArrowPatch(v[-2],v[-1],connectionstyle=f"arc3,rad={bend}",arrowstyle="-|>",
                    mutation_scale=head,shrinkA=.0,shrinkB=.413,color=c,lw=lw,zorder=z,ls=ls,alpha=alpha))


def sheet_note(ax,x,y,s,fs=8.41,c=INK,b=False,ha="center",va="center",rot=0,ital=False,z=4,**kw):
    return ax.text(x,y,s,fontsize=fs,color=c,ha=ha,va=va,rotation=rot,style="italic" if ital else "normal",
                  weight="bold" if b else "normal",zorder=z,**kw)


def sample_townClusters(rng):
    names_ = list(NE_counties)
    clusters = [[[0.525, 0.051], [0.631, 0.157], [0.578, 0.231], [0.746, 0.45], [0.787, 0.558]], [[0.552, 0.251], [0.402, 0.463], [0.597, 0.667], [0.781, 0.678], [0.806, 0.801], [0.603, 0.717], [0.517, 0.58]], [[0.522, 0.09], [0.307, 0.108], [0.298, 0.033], [0.136, 0.074], [0.395, 0.173], [0.344, 0.241]], [[0.078, 0.139], [0.229, 0.099], [0.216, 0.027], [0.126, 0.071]], [[0.57, 0.711], [0.46, 0.747], [0.388, 0.731], [0.489, 0.87], [0.667, 0.856], [0.72, 0.785]], [[0.026, 0.738], [0.112, 0.762], [0.237, 0.883], [0.322, 0.803], [0.231, 0.745], [0.183, 0.801]], [[0.138, 0.761], [0.059, 0.751], [0.12, 0.702]]]
    points = []
    tag = []
    sub = []
    for k, path in enumerate(clusters):
        for l, (a, b) in enumerate(zip(path, path[1:])):
            n = int(rng.integers(44, 133)) if k != 1 else 163
            t = rng.uniform(0, 1, n)[:, None]
            v = np.asarray(a) + t * np.subtract(b, a)
            points.extend(v + rng.normal(0, 0.0082 + 0.0141 * np.cos(t * 6.28) ** 2, (n, 2)))
            tag.extend([k] * n)
            sub.extend(rng.integers(0, 7, n) if k == 0 else [-1] * n)
    emb = -np.array(points)[:, ::-1]
    x = 10 ** (rng.beta(3.53, 1.49, 33254) * 4 - 2)
    y = np.clip(0.21 * np.log10(x) + 0.252 + rng.normal(0, 0.17, len(x)), 0, 1)
    return dict(a=dict(coordinates=emb, county=tag, neighborhood=sub, labels=names_, key='County', cities=['Hub ' + str(j + 1) for j in range(7)], note='North cluster', selected=[5, 6]), b=dict(x=x, y=y, xlabel='Euclidean distance (km)', ylabel='Cosine distance', point=[11.7, 0.896]), c=dict(cluster_source='a', labels=['Ward ' + str(j + 1) for j in range(7)], title='Neighbourhood'))


def embedding_xy(d):
    u=np.asarray(d["coordinates"],float)
    tag=np.array(d["county"],int);sub=np.array(d["neighborhood"],int)
    if u.shape!=(len(tag),2) or len(tag)!=len(sub):raise ValueError("位置、区和子区编号须逐行吻合")
    return -u[:,::-1],tag,sub


def draw_countyCluster(ax,d,i):
    from matplotlib.collections import PolyCollection
    schematic(ax)
    m=ax.inset_axes([.0,.072,.322,.924])
    m.set_axis_off();m.set_aspect(1.341);m.set(xlim=(-71.925,-70.414),ylim=(41.585,43.612))
    for j,k in enumerate(d["labels"]):
        rings=d.get("boundaries",NE_counties)[k]
        m.add_collection(PolyCollection(rings,fc=color(j),ec=color(j),lw=.495))
    sheet_note(ax,.021,.272,d["key"],8.84,b=True,ha="left")
    for k,name in enumerate(d["labels"]):
        y=.224-k*.032
        ax.scatter(.021,y,s=27,c=color(k),lw=.34,ec=INK,zorder=5)
        sheet_note(ax,.038,y,name,7.64,ha="left")
    plate_rect(ax,[.121,.613,.156,.373],fc="none",ec="#828282",lw=.691,pattern="--",z=6)
    q=ax.inset_axes([.335,.004,.668,.982]);schematic(q)
    p,tag,sub=embedding_xy(d)
    selected=p[np.isin(tag,d.get("selected",[5,6]))]
    if len(selected):
        p0,p1=np.array([.335,.004])+np.array([.668,.982])*np.clip([selected.min(0)-.009,selected.max(0)+.009],0,1)
        plate_rect(ax,[*p0,*(p1-p0)],fc="none",ec="#828282",lw=.731,pattern="--",z=6)
        for a,b in [((.277,.986),(p0[0],p1[1])),((.277,.613),p0)]:wire(ax,[a,b],"#808080",.613,0,z=6)
        sheet_note(ax,(p0[0]+p1[0])*.5,p0[1]-.029 if p0[1]>.382 else p1[1]+.029,d["note"],8.15,z=6)
    q.scatter(*p.T,fc=[color(k) for k in tag],lw=.239,ec=PAPER,s=9.86,alpha=.903)
    for j,name in enumerate(d["cities"]):
        xy=p[tag==j]
        if not len(xy):continue
        anchor=xy.mean(0)
        q.annotate(name,anchor,xytext=(.003,9.7+4*(j%2)),textcoords="offset points",fontsize=8.3,
             color=blend(color(j),INK,.22),ha="center",bbox=dict(fc=PAPER,alpha=.754,ec="none",pad=.319))
    idx=(sub>=0)
    if not np.any(idx):raise ValueError("需要至少一个可选取的子区")
    xy=p[idx];low=xy.min(0);high=xy.max(0)
    plate_rect(q,[*low,*(high-low)],fc="none",ec="#797979",lw=.699,pattern=":",z=4)
    if (tag==0).any() and (tag==1).any():
        a,b=[p[tag==k].mean(0) for k in [0,1]]
        wire(q,[a,b],INK,1.61,10,bend=.363)
    sheet_note(q,.567,.349,"d (embedding)",8.81,ital=True,bbox=dict(fc=PAPER,ec="none",alpha=.937,pad=.551))
    for v,t in zip([low[1],high[1]],[.032,.459]):
        q.plot([high[0],1.065],[v,t],color="#7c7c7c",lw=.651,clip_on=False)


def draw_distanceCounts(ax,d,i):
    x,y=paired(d)
    if min(x)<=0:raise ValueError("横坐标需要正距离")
    bins=np.geomspace(x.min(),x.max(),55)
    h,xe,ye=np.histogram2d(x,y,[bins,np.linspace(0,1,50)])
    cs=ax.pcolormesh(xe,ye,np.ma.masked_where(h.T==0,h.T),cmap="Greys",norm=colors.PowerNorm(.58))
    ax.set_xscale("log")
    beta=np.polyfit(np.log10(x),y,1);pred=np.polyval(beta,np.log10(x))
    r2=1-((y-pred)**2).sum()/max(np.ptp(y)*1e-12,((y-y.mean())**2).sum(),1e-11)
    ax.plot(bins,np.polyval(beta,np.log10(bins)),c="#f73732",lw=1.084,ls="--")
    a,b=d["point"];h=np.polyval(beta,np.log10(a))
    ax.annotate("",(a,b),xytext=(a,h),arrowprops=dict(arrowstyle="<->",lw=1.083,color=INK))
    ax.plot(a,b,"o",ms=6.31,c=color(1),mec=INK)
    ax.text(a*.581,(b+h)/2,"Δ %+.2f"%(b-h),ha="right",fontsize=9.59)
    ax.text(.935,.067,"R² = %.2f"%r2,ha="right",fontsize=10.32,transform=ax.transAxes)
    q=inset_bar(ax,cs,[.093,.625,.056,.244],7.12,"vertical")
    q.ax.set_title("Pairs",fontsize=7.38,pad=2.07)
    ax.set_ylim(0,1);ax.spines[:].set_visible(False);axis_names(ax,d,9.43)


def draw_neighborhoodZoom(ax,d,i):
    p,tag,v=embedding_xy(d["group_data"]);z=p[v>=0]
    ax.set_xlim(*tight_limits(z[:,0]));ax.set_ylim(*tight_limits(z[:,1]))
    ok=np.all(p>=z.min(0),axis=1)&np.all(p<=z.max(0),axis=1)
    tone=["#dd4941","#aece14","#0bac9d","#f48f37","#5e76cd","#fbcd41","#9aaa8e"]
    ax.scatter(*p[ok].T,c=[tone[k] if k>=0 else "#dddddd" for k in v[ok]],s=14.7,ec=PAPER,lw=.413)
    for k,name in enumerate(d["labels"]):ax.scatter([],[],c=tone[k],s=13.2,label=name)
    ax.legend(ncols=2,fontsize=6.81,handletextpad=.201,columnspacing=.286,loc="lower right",labelspacing=.195,
              frameon=True,title=d["title"],title_fontsize=7.27,framealpha=.881)
    ax.set_xticks([]);ax.set_yticks([])
    for s in ax.spines.values():s.set(linestyle=(0,(2,4)),linewidth=.711)


def page_sample():
    """生成固定随机种子的可编辑演示值。"""
    doc = EXAMPLE(np.random.default_rng(SEED))
    doc["_demo"] = True
    return doc


def page_check(spec):
    if not isinstance(spec,dict):
        raise ValueError("需要按面板组织的 JSON 输入")
    if type(spec.get("_demo")) is not bool:
        raise ValueError("_demo 需为布尔值")
    for key,kind,rect in PANELS:
        if not isinstance(spec.get(key),dict):
            raise ValueError("缺少面板 "+key)
    json.dumps(spec,default=normalise,allow_nan=False)


def page_paint(ax,data,index=0):
    """在指定轴内画一个组件。面板定位和字母标注由调用方设置。"""
    key,kind,rect=PANELS[index]
    with rc_context(STYLE):
        fs=data.get('font',DESIGN.get('font',7.7))
        if getattr(ax,"name","rectilinear")=="rectilinear":
            ax.spines[["top","right"]].set_visible(False)
            ax.xaxis.set_major_locator(MaxNLocator(5))
            ax.yaxis.set_major_locator(MaxNLocator(5))
        ax.tick_params(labelsize=fs,pad=2)
        ax.set_axisbelow(True)
        DRAW[kind](ax,data,index)
        return ax


def page_data(spec,index,root=Path(".")):
    """读取本面板和它引用的同页字段。演示标记与素材目录统一取自整页。"""
    key,kind,rect=PANELS[index]
    d=dict(spec[key])
    if source:=d.get("cluster_source"):d["group_data"]=spec[source]
    d.update(_demo=spec.get("_demo",False),_root=root)
    return d


def page_render(spec,root=Path(".")):
    """只按给出的数据绘制。相对素材路径以输入文件所在目录为准。"""
    page_check(spec)
    demo=spec["_demo"]
    with rc_context(STYLE):
        fig=Figure(figsize=SIZE,facecolor=PAPER)
        for i,(key,kind,rect) in enumerate(PANELS):
            start=_before_panel(fig)
            d=page_data(spec,i,root)
            ax=fig.add_axes(rect,projection=DESIGN.get("proj",{}).get(kind))
            page_paint(ax,d,i)
            if MARKS[i]:
                x,y,*label=MARKS[i]
                x,y=_letter(i,x,y)
                default=label[0] if label else key.upper() if ID.startswith("S") else key
                fig.text(x,y,d.get("panel_label",default),fontsize=d.get("letter_size",DESIGN.get('letter',10)),
                         va="top",weight="bold",color=DESIGN.get('letter_color',INK))
            _tag_panel(fig,start,key)
        if DESIGN.get("same_y"):
            limits=np.array([ax.get_ylim() for ax in fig.axes]);lo,hi=limits.min(),limits.max()
            for a in fig.axes:a.set_ylim(lo,hi)
        if demo:
            fig.text(.99,.036/SIZE[1],ID+"   /   "+"DEMO DATA",
                     ha="right",va="bottom",color="#596b77",fontsize=DESIGN.get("foot",6.2))
        return fig


def vector(values,label='数据',minimum=1):
    arr=np.asarray(values,float)
    if arr.ndim!=1 or len(arr)<minimum or not np.isfinite(arr).all():
        raise ValueError(label+" 应是一维有限数值，长度至少为 "+str(minimum))
    return arr


def paired(s):
    x=vector(s['x'],'横坐标')
    y=vector(s['y'],'纵坐标')
    if len(x)!=len(y):
        raise ValueError('横坐标和纵坐标长度不同')
    return x,y


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


DRAW = {
    'countyCluster': draw_countyCluster,
    'distanceCounts': draw_distanceCounts,
    'neighborhoodZoom': draw_neighborhoodZoom,
}
EXAMPLE = sample_townClusters
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
