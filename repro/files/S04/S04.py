"""S04 · 聚落网络的社区演化
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13665940/figure/F4/

python S04.py --data data.json --out figures --format svg pdf png
python S04.py --write-example copy.json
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
ID = 'S04'
SEED = 1004
PALETTE = ['#ba41e0', '#39bb72', '#ee543c', '#1aaac5', '#f29916']
SIZE = (7.98, 10.25)
PANELS = [
    ('a', 'urbanCompare', (0.035, 0.694, 0.925, 0.276)),
    ('b', 'urbanCompare', (0.035, 0.389, 0.925, 0.271)),
    ('c', 'urbanCompare', (0.035, 0.064, 0.925, 0.291)),
]
MARKS = [[0.008, 0.983], [0.008, 0.681], [0.008, 0.379]]
DESIGN = {}
# Natural Earth 1:10m 公开数据的选区与简化示例，非精测边界。https://www.naturalearthdata.com/about/terms-of-use/
NE_euphrates = [[[38.813,38.875],[39.004,38.897],[39.249,38.857],[39.477,38.767],[39.5,38.669],[39.528,38.656],[39.78,38.636],[39.861,38.685]],[[43.584,39.412],[43.679,39.515],[43.636,39.575],[43.312,39.673],[43.051,39.711],[42.911,39.567],[42.726,39.515],[42.575,39.378],[42.523,39.162],[42.166,39.165],[42.011,39.091],[41.966,39.105],[41.904,39.091],[41.891,39.057],[41.732,39.038],[41.564,39.077],[41.527,38.993],[41.539,38.851],[41.48,38.871],[41.404,38.823],[41.328,38.858],[41.222,38.828],[41.147,38.755],[40.938,38.892],[40.69,38.837],[40.418,38.713],[40.146,38.755],[39.861,38.685]],[[47.27,35.902],[46.838,35.85],[46.845,35.809],[46.756,35.672],[46.783,35.599]],[[47.272,35.902],[47.406,35.945],[47.458,36.013],[47.89,36.0],[48.121,36.015],[48.166,36.042],[48.178,36.095],[48.14,36.128],[47.996,36.163],[47.927,36.22],[47.941,36.288],[47.828,36.477],[47.836,36.511],[47.601,36.882],[47.749,37.073],[47.77,37.138],[47.749,37.224],[47.814,37.375],[47.806,37.425],[47.941,37.515],[48.047,37.521],[48.256,37.467],[48.233,37.36],[48.325,37.247],[48.39,37.262],[48.471,37.223],[48.499,37.153],[48.712,37.063],[49.052,36.815],[49.225,36.753],[49.36,36.756],[49.49,36.882]],[[39.618,39.879],[39.716,39.979],[39.634,40.005],[39.59,40.086],[39.442,40.139],[39.238,40.095],[39.101,40.132],[39.038,40.096],[38.458,40.167],[38.379,40.148],[38.248,40.24],[38.047,40.223],[37.007,40.494],[36.943,40.532],[36.923,40.607],[36.552,40.716],[36.41,40.831],[36.443,40.87],[36.656,40.909],[36.643,41.027],[36.744,41.153],[36.717,41.25],[36.682,41.256],[36.682,41.331],[36.649,41.34],[36.661,41.366]],[[49.95,37.446],[49.909,37.276],[49.792,37.247],[49.711,37.111],[49.559,36.987],[49.49,36.882]],[[48.983,33.948],[48.888,34.079],[48.845,34.235],[48.68,34.346],[48.408,34.346],[48.239,34.321],[48.18,34.282],[47.948,34.369],[47.709,34.381],[47.612,34.462],[47.434,34.376],[47.338,34.198],[47.497,33.951],[47.503,33.845],[47.359,33.739],[47.058,33.711],[47.003,33.64],[47.013,33.594],[46.845,33.615],[46.828,33.554],[47.009,33.433],[47.029,33.366],[47.41,33.191],[47.607,33.04],[47.797,32.982],[48.028,32.831],[48.085,32.728],[47.965,32.654],[47.974,32.618],[47.909,32.561],[47.967,32.519],[48.01,32.538],[48.147,32.478],[48.155,32.327],[48.223,32.187],[48.216,32.053],[48.27,31.998],[48.254,31.89],[48.338,31.874],[48.593,31.643],[48.459,31.565],[48.456,31.512],[48.396,31.477],[48.19,31.561],[48.135,31.54],[48.106,31.488],[47.886,31.532],[47.817,31.51],[47.671,31.407],[47.625,31.334],[47.634,31.253],[47.53,31.128],[47.522,31.028],[47.466,30.976]],[[43.467,40.798],[43.383,40.815],[43.288,40.975]],[[42.822,40.921],[42.607,40.9],[42.593,40.934],[42.427,40.984],[42.474,41.071],[42.708,41.126],[42.813,41.203],[43.085,41.175],[43.182,41.3],[43.325,41.377],[43.283,41.499],[43.295,41.547],[43.226,41.585],[43.062,41.592],[43.09,41.687],[43.536,41.967],[43.784,42.055],[44.032,42.027],[44.71,41.834],[44.803,41.7],[45.001,41.578],[45.098,41.343],[45.149,41.302],[45.502,41.229],[45.584,41.153],[45.718,41.116],[45.728,41.078],[45.906,40.986],[45.959,40.992],[46.01,40.952],[46.032,40.99],[46.071,40.941],[46.187,40.955],[46.34,40.9]],[[49.367,39.351],[49.243,39.42],[48.983,39.471],[49.024,39.519],[48.997,39.564],[49.021,39.602],[48.955,39.666],[48.992,39.729],[48.942,39.774],[48.916,39.942],[48.839,40.003],[48.592,40.099],[48.466,40.022],[48.304,40.05],[48.26,40.031],[48.229,40.063],[48.161,40.05],[48.073,40.136],[47.972,40.122],[47.964,40.076],[47.893,40.078],[47.801,40.097],[47.724,40.203],[47.682,40.173],[47.595,40.197],[47.544,40.173],[47.484,40.254],[47.524,40.283],[47.445,40.29],[47.422,40.364],[47.366,40.365],[47.378,40.399],[47.324,40.414],[47.361,40.457],[47.311,40.456],[47.263,40.543],[47.222,40.515],[47.229,40.548],[47.181,40.586],[47.194,40.636],[47.069,40.677],[47.078,40.716],[47.02,40.78]],[[46.338,40.9],[46.568,40.935],[46.733,40.921],[46.967,40.838],[47.02,40.78]],[[47.765,38.144],[47.797,38.053],[47.744,37.984],[47.643,37.919],[47.469,37.878],[47.092,38.061],[47.003,38.074],[46.927,38.172],[46.584,38.156],[46.343,38.086],[46.257,38.131],[45.914,37.932],[45.934,37.857],[45.837,37.829],[45.756,37.727]],[[47.763,30.573],[47.678,30.604],[47.633,30.682]],[[43.467,40.798],[43.529,40.79],[43.559,40.742],[43.652,40.705],[43.707,40.612],[43.652,40.53],[43.559,40.478],[43.625,40.42],[43.594,40.346],[43.721,40.17],[43.652,40.139],[43.665,40.11],[43.912,40.025],[44.032,40.009],[44.289,40.044],[44.464,39.973],[44.598,39.831],[44.692,39.793],[44.809,39.637],[44.872,39.625],[44.957,39.435],[45.087,39.351],[45.152,39.214],[45.311,39.201],[45.434,39.053],[45.438,39.004],[46.126,38.863],[46.378,38.925],[46.514,38.882],[46.569,38.898],[46.85,39.156],[47.02,39.19],[47.102,39.309],[47.291,39.38],[47.406,39.477],[47.541,39.515],[47.823,39.681],[47.935,39.687],[48.003,39.803],[48.064,39.816],[48.114,39.881],[48.243,39.893],[48.469,40.023]],[[45.235,31.327],[45.178,31.284],[45.012,31.369],[44.853,31.402],[44.824,31.457],[44.786,31.464]],[[37.661,39.88],[37.14,39.794],[36.909,39.709],[36.861,39.738],[36.614,39.691],[36.464,39.609],[36.371,39.495],[36.066,39.276],[35.962,39.231],[35.947,39.175],[35.799,39.076],[35.69,39.034],[35.561,39.041],[35.496,38.971],[35.318,38.958],[35.292,38.902],[35.162,38.829],[35.024,38.759],[34.905,38.739],[34.634,38.774],[34.369,38.863],[34.156,39.023],[33.809,39.11],[33.455,39.327],[33.445,39.387],[33.395,39.426],[33.433,39.603],[33.489,39.646],[33.446,39.681],[33.485,39.78],[33.462,39.803],[33.482,39.825],[33.418,39.871],[33.414,39.947],[33.461,40.083],[33.563,40.153],[33.66,40.331],[33.989,40.358],[34.113,40.482],[34.241,40.486],[34.533,40.634],[34.646,40.646],[34.856,40.832],[34.866,40.869],[34.839,40.883],[34.866,40.906],[34.833,40.975],[34.766,41.002],[34.727,40.986],[34.463,41.101],[34.451,41.141],[34.755,41.149],[34.876,41.233],[34.944,41.326],[35.113,41.4],[35.185,41.299],[35.34,41.255],[35.413,41.276],[35.452,41.325],[35.506,41.307],[35.626,41.364],[35.759,41.371],[35.847,41.435],[35.846,41.514],[35.915,41.646]],[[44.563,31.615],[44.567,31.713],[44.631,31.855],[44.531,32.053],[44.385,32.142],[44.354,32.241]],[[45.207,31.388],[45.317,31.402],[45.298,31.457],[44.994,31.715],[44.941,31.849],[44.972,31.972],[44.81,32.07],[44.817,32.279],[44.728,32.41],[44.489,32.427],[44.438,32.485],[44.401,32.613],[44.337,32.628],[44.268,32.731]],[[39.173,38.424],[39.509,38.517],[39.621,38.463],[39.689,38.377],[39.984,38.377],[40.03,38.333],[40.026,38.292],[40.191,38.2],[40.14,38.114],[40.267,38.084],[40.239,37.991],[40.259,37.899],[40.232,37.874],[40.257,37.839],[40.415,37.808],[40.518,37.836],[40.677,37.844],[40.759,37.807],[40.843,37.831],[41.217,37.743],[41.764,37.755],[41.86,37.593],[41.834,37.444],[41.87,37.42],[42.028,37.432],[42.192,37.35],[42.223,37.288],[42.292,37.285],[42.353,37.227],[42.335,37.171],[42.377,37.063]],[[47.434,31.019],[47.421,31.107],[47.456,31.149],[47.427,31.181],[47.434,31.375],[47.15,31.711],[47.135,31.864],[47.099,31.896],[46.966,31.869],[46.899,31.949],[46.863,32.062],[46.719,32.129],[46.692,32.211],[46.722,32.257],[46.707,32.318],[46.75,32.358],[46.673,32.471],[46.234,32.565],[46.162,32.641],[46.104,32.655],[45.965,32.61],[45.925,32.551],[45.807,32.511]],[[42.377,37.063],[42.453,36.966],[42.508,36.973],[42.535,36.863],[42.515,36.843],[42.612,36.789],[42.69,36.8],[42.781,36.74],[42.754,36.712],[42.892,36.706],[42.877,36.671],[42.904,36.647],[42.831,36.643],[42.754,36.552],[42.751,36.505],[42.936,36.491],[42.98,36.47],[42.969,36.433],[43.001,36.409],[43.124,36.398],[43.205,36.238],[43.303,36.141],[43.346,35.98],[43.329,35.919],[43.361,35.881],[43.316,35.863],[43.316,35.794],[43.29,35.789],[43.319,35.694],[43.241,35.645],[43.267,35.606],[43.241,35.554],[43.269,35.412],[43.365,35.345],[43.35,35.28],[43.422,35.265],[43.397,35.201],[43.584,35.031],[43.522,34.933],[43.577,34.789],[43.676,34.713],[43.716,34.554],[43.77,34.53],[43.823,34.236],[43.929,34.106],[44.291,34.042],[44.448,33.935],[44.389,33.784],[44.426,33.725],[44.385,33.63],[44.323,33.613],[44.309,33.55],[44.38,33.295],[44.448,33.289],[44.489,33.233],[44.487,33.173],[44.551,33.136],[44.576,33.073],[44.612,33.077],[44.666,33.016],[44.739,33.023],[44.728,32.974],[44.839,32.972],[44.969,32.876],[45.06,32.895],[45.027,32.847],[45.104,32.786],[45.267,32.774],[45.256,32.693],[45.379,32.648],[45.426,32.574],[45.512,32.595],[45.526,32.534],[45.661,32.564],[45.736,32.518],[45.791,32.531],[45.809,32.502]],[[46.366,30.964],[46.4,31.017],[46.366,31.055],[46.418,31.162],[46.228,31.323],[46.129,31.502],[46.076,31.863],[45.956,31.941],[46.011,32.197],[45.92,32.286],[45.931,32.407],[45.816,32.456],[45.809,32.502]],[[45.467,31.305],[45.235,31.327],[45.2,31.402],[45.133,31.428],[44.935,31.431],[44.852,31.491],[44.786,31.464],[44.494,31.659],[44.478,31.936],[44.357,32.118],[44.354,32.275],[44.288,32.41],[44.295,32.467],[44.223,32.57],[44.29,32.8],[44.253,32.879],[44.175,32.934],[44.159,33.032],[44.036,33.129],[44.07,33.142],[43.956,33.156],[43.907,33.212],[43.861,33.183],[43.837,33.261],[43.808,33.252],[43.761,33.3],[43.754,33.349],[43.727,33.335],[43.669,33.388],[43.608,33.376],[43.555,33.423],[43.495,33.404],[43.487,33.431],[43.357,33.472],[43.265,33.449],[43.119,33.537],[43.066,33.494],[43.011,33.533],[42.932,33.53],[42.85,33.636],[42.712,33.718],[42.747,33.747],[42.719,33.807],[42.759,33.853],[42.644,33.902],[42.583,33.848],[42.537,33.86],[42.521,33.896],[42.556,33.971],[42.494,34.047],[42.425,34.017],[42.371,34.088],[42.387,34.191],[42.313,34.245],[42.378,34.274],[42.384,34.321],[42.312,34.355],[42.278,34.271],[42.245,34.315],[42.145,34.279],[42.125,34.332],[42.03,34.389],[41.968,34.472],[41.842,34.475],[41.78,34.522],[41.713,34.456],[41.595,34.479],[41.589,34.445],[41.527,34.424],[41.451,34.428],[41.424,34.472],[41.404,34.46],[41.432,34.424],[41.297,34.457],[41.268,34.416],[41.224,34.449],[41.178,34.424],[41.219,34.396],[41.161,34.374],[41.106,34.369],[40.993,34.428]],[[45.463,31.305],[45.532,31.288],[45.567,31.203],[45.687,31.162],[46.041,31.126],[46.104,31.072],[46.252,31.044],[46.511,30.884],[46.748,30.962],[47.009,30.979],[47.297,30.95],[47.433,31.016],[47.469,30.968]],[[38.74,39.078],[38.787,38.981],[38.778,38.905],[38.813,38.875],[38.768,38.813]],[[38.327,37.49],[38.495,37.501],[38.646,37.624],[38.868,37.651],[38.8,37.697],[38.923,37.714],[38.889,37.741],[38.965,37.761],[38.954,37.801],[38.889,37.789],[38.978,37.83],[38.983,37.899]],[[39.073,38.348],[38.957,38.331],[38.81,38.44],[38.689,38.421],[38.403,38.508],[38.349,38.596],[38.387,38.66],[38.46,38.692],[38.471,38.741]],[[41.455,40.18],[41.277,39.982],[40.87,39.92],[40.469,39.954],[40.16,39.9],[40.14,39.856],[40.259,39.728],[40.199,39.674],[40.184,39.593],[40.102,39.56],[39.451,39.701],[39.306,39.631],[38.866,39.582],[38.712,39.5],[38.632,39.512],[38.458,39.454],[38.361,39.399],[38.368,39.371],[38.62,39.172],[38.711,39.166],[38.74,39.078]],[[38.026,36.836],[38.041,36.88],[37.964,36.999],[37.979,37.05],[37.869,37.065],[37.852,37.304],[37.99,37.445],[38.094,37.454],[38.18,37.412],[38.207,37.454],[38.327,37.49]],[[38.983,37.899],[39.04,37.925],[39.072,38.0],[39.225,38.064],[39.256,38.153],[39.222,38.205],[39.115,38.193],[39.145,38.308],[39.073,38.348]],[[38.471,38.741],[38.619,38.748],[38.636,38.782],[38.677,38.765],[38.768,38.813]],[[38.561,35.863],[38.46,35.859],[38.3,35.917],[38.175,35.973],[38.085,36.054],[38.062,36.141],[38.189,36.265],[38.184,36.342]],[[38.184,36.342],[38.203,36.439],[38.256,36.463],[38.293,36.528],[38.21,36.648],[38.067,36.71],[38.026,36.836]],[[40.993,34.428],[40.931,34.468],[40.927,34.618],[40.87,34.67],[40.839,34.65],[40.808,34.67],[40.829,34.698],[40.804,34.729],[40.767,34.718],[40.638,34.797],[40.623,34.883],[40.581,34.883],[40.566,34.959],[40.444,35.035],[40.471,35.067],[40.431,35.082],[40.397,35.185],[40.418,35.212],[40.294,35.28],[40.253,35.267],[40.267,35.308],[40.232,35.288],[40.17,35.327],[40.102,35.37],[40.059,35.461],[39.948,35.535],[39.917,35.527],[39.832,35.626],[39.805,35.735],[39.766,35.753],[39.743,35.732],[39.622,35.795],[39.595,35.76],[39.591,35.793],[39.417,35.801],[39.396,35.85],[39.283,35.829],[39.088,35.884],[39.034,35.929],[38.813,35.932],[38.743,35.91],[38.759,35.884],[38.721,35.85],[38.56,35.863]],[[48.532,29.961],[48.453,30.002],[48.381,30.146],[48.408,30.203],[48.305,30.313],[48.2,30.324],[48.13,30.448],[47.874,30.488],[47.756,30.585],[47.729,30.744],[47.62,30.785],[47.469,30.968]],[[36.723,38.638],[36.867,38.651],[36.902,38.612],[36.886,38.522],[36.84,38.474],[36.913,38.448],[36.958,38.338],[37.104,38.268],[37.092,38.209],[37.02,38.174],[36.982,38.104],[36.994,38.067],[37.096,38.061],[37.096,38.025],[36.982,37.972],[36.967,37.827],[36.779,37.583],[36.682,37.597],[36.653,37.53],[36.477,37.454],[36.47,37.377],[36.286,37.348],[36.219,37.162],[35.991,37.221],[35.847,37.185],[35.799,37.118],[35.84,37.083],[35.785,37.052],[35.805,37.022],[35.764,37.033],[35.609,36.952],[35.586,36.918],[35.62,36.904],[35.565,36.904],[35.575,36.849],[35.476,36.822],[35.476,36.658],[35.572,36.651],[35.593,36.617],[35.567,36.587]]]


def color(i):
    return PALETTE[i % len(PALETTE)]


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



def mask_bounds(polys,pad=.045):
    ox,oy=np.vstack(polys).T
    return [*tight_limits(ox,pad),*tight_limits(oy,pad)]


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


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


def k_nearest(xy,n):
    a=np.asarray(xy,float)
    if a.ndim!=2 or a.shape[1]!=2 or len(a)<=n:raise ValueError("邻接点数量不足")
    pairs=set()
    for k,p in enumerate(a):
        for j in np.argsort(np.linalg.norm(a-p,axis=1))[1:n+1]:
            if j!=k:pairs.add(tuple(sorted([k,int(j)])))
    return sorted(pairs)


def mesh_lines(points,edges):
    xy=np.asarray(points,float);e=np.asarray(edges)
    if xy.ndim!=2 or xy.shape[1]!=2 or e.ndim!=2 or e.shape[1]!=2 or e.dtype.kind not in "iu" or e.min()<0 or e.max()>=len(xy):
        raise ValueError("边表需按点位行号从 0 开始，以整数索引配对")
    return xy[e]


def sample_townNet(rng):
    doc = {}
    origins = np.array([[39.3, 36.7], [42.2, 35.9], [44.5, 32.8], [46.4, 31.5]])
    network = [rng.normal(loc=v, scale=[1.02, 0.63], size=(21, 2)) for v in origins]
    for j, key in enumerate('abc'):
        x = np.concatenate([p[:9 + 6 * j] for p in network])
        e = k_nearest(x, 4)
        e = sorted(set(e) | {(m * (9 + 6 * j), (m + 1) * (9 + 6 * j)) for m in range(3)})
        w = rng.gamma(0.85, 1.26, len(e))
        vals = dict(points=x, edges=e, weight=w, extent=mask_bounds(network, 0.081), group=np.repeat(np.arange(len(origins)), 9 + 6 * j), name=f'Stage {j + 1}')
        if ID == 'S03':
            vals.update(rivers=NE_euphrates, extent=[36, 51, 28, 42])
        doc[key] = vals
    return doc


def draw_urbanCompare(ax,d,i):
    from matplotlib.collections import LineCollection
    schematic(ax)
    xy=np.asarray(d["points"]);paths=mesh_lines(xy,d['edges'])
    weight=vector(d['weight']);cats=np.asarray(d["group"])
    if len(cats)!=len(xy) or len(weight)!=len(paths):raise ValueError("核对分组和路线数量")
    for j in range(2):
        a=ax.inset_axes([j*.508,.009,.475,.983])
        a.set_axis_off()
        tones=[color(cats[u]) if cats[u]==cats[v] else '#888888' for u,v in d['edges']] if j else "#8b8b8a"
        a.add_collection(LineCollection(paths,colors=tones,linewidths=.298+np.sqrt(weight)*.491,alpha=.771))
        a.scatter(*xy.T,c=[color(k) if j else "#aaaaaa" for k in cats],s=17.2,lw=.31,ec=INK,zorder=3)
        a.set_xlim(*d["extent"][:2]);a.set_ylim(*d["extent"][2:])
        if not j:a.set_title(d['name'],fontsize=7.77,pad=1.66)


DRAW = {
    'urbanCompare': draw_urbanCompare,
}
EXAMPLE = sample_townNet
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
