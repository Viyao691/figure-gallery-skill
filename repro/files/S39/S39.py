"""S39 · 屏障因素的分层贡献
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13850554/figure/F3/

python S39.py --data data.json --out figures --format svg pdf png
python S39.py --write-example copy.json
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
ID = 'S39'
SEED = 1039
PALETTE = ['#276685', '#f6c200', '#b3292a', '#03a6a1']
SIZE = (13.35, 7.45)
PANELS = [
    ('a', 'roadBarrier', (0.012, 0.532, 0.296, 0.421)),
    ('b', 'positiveNegative', (0.411, 0.544, 0.566, 0.379)),
    ('c', 'coefSquares', (0.163, 0.096, 0.314, 0.312)),
    ('d', 'coefSquares', (0.618, 0.096, 0.306, 0.312)),
]
MARKS = [[0.009, 0.988], [0.351, 0.987], [0.009, 0.462], [0.512, 0.462]]
DESIGN = {'letter': 13.84}
# Natural Earth 1:10m 公开数据的选区与简化示例，非精测边界。https://www.naturalearthdata.com/about/terms-of-use/
NE_bostonroads = [[[-70.50963,41.74286],[-70.53528,41.7621],[-70.55438,41.79336],[-70.56133,41.83677],[-70.59432,41.86456],[-70.63079,41.92013],[-70.66553,41.94965],[-70.71068,41.96354],[-70.73499,42.06948],[-70.75583,42.10074],[-70.84787,42.15283],[-70.88955,42.16499],[-70.95901,42.19625],[-70.98853,42.20493],[-71.00416,42.22577],[-71.01979,42.22751]],[[-71.00069,42.51231],[-70.97811,42.51925],[-70.98159,42.54183],[-70.96075,42.5783],[-70.96422,42.60087],[-70.97464,42.62345],[-70.97811,42.66513],[-70.96422,42.70854],[-70.92254,42.78669],[-70.90691,42.84052],[-70.89649,42.85963]],[[-71.11704,42.50189],[-71.10141,42.50363],[-71.07883,42.52446],[-71.02326,42.51231],[-71.00069,42.51231]],[[-71.05965,42.36658],[-71.09814,42.49857],[-71.14483,42.54009],[-71.16219,42.58525],[-71.18303,42.60261],[-71.19345,42.66687]],[[-71.19345,42.66687],[-71.26465,42.6304],[-71.30112,42.6165],[-71.3949,42.59393],[-71.44178,42.57135],[-71.4852,42.54357],[-71.51646,42.51404]],[[-71.51646,42.51404],[-71.58245,42.52446],[-71.60676,42.51925],[-71.71269,42.51752]],[[-71.26986,42.3317],[-71.27681,42.3508],[-71.2577,42.40638],[-71.25597,42.45847],[-71.25076,42.46889],[-71.17087,42.49494],[-71.11704,42.50189]],[[-71.00069,42.51231],[-71.01979,42.48105],[-71.01979,42.44458],[-71.025,42.4029],[-71.06494,42.35775],[-71.06302,42.3539]],[[-71.13093,42.20146],[-71.05973,42.20667],[-71.01979,42.22751]],[[-71.13093,42.20146],[-71.19171,42.21709],[-71.21082,42.23272],[-71.22124,42.28134],[-71.26986,42.3317]],[[-71.27229,42.33596],[-71.35843,42.31086],[-71.43484,42.30913],[-71.49562,42.27787],[-71.56161,42.25877]],[[-71.51646,42.51404],[-71.57897,42.44979],[-71.60329,42.40985],[-71.60676,42.37685],[-71.57897,42.32649],[-71.56161,42.25877]],[[-71.56161,42.25877],[-71.63107,42.22751],[-71.6658,42.2223],[-71.74048,42.21709],[-71.84815,42.18757]],[[-71.28375,42.02085],[-71.25423,42.04516],[-71.23513,42.06948],[-71.21603,42.11463],[-71.19866,42.13894],[-71.14135,42.17888],[-71.13093,42.20146]],[[-71.56161,42.25877],[-71.5234,42.17194],[-71.49041,42.15283],[-71.46957,42.11636],[-71.43657,42.09205],[-71.414,42.06427],[-71.3619,42.03474],[-71.28375,42.02085]],[[-70.97811,42.51925],[-70.9538,42.53141],[-70.92254,42.56788],[-70.84613,42.57309],[-70.81835,42.58004],[-70.72457,42.6165],[-70.68115,42.62171],[-70.636,42.61129]],[[-71.33064,42.61129],[-71.3949,42.62692],[-71.41921,42.64082],[-71.44178,42.6877],[-71.45568,42.73112],[-71.4852,42.74154],[-71.49562,42.76411],[-71.49909,42.87352],[-71.47999,42.88568],[-71.46262,42.91172],[-71.47478,42.94819],[-71.47131,43.00376],[-71.48867,43.02287],[-71.47478,43.04371]],[[-71.06514,42.36658],[-71.18063,42.36108],[-71.27229,42.33596]],[[-71.06302,42.3539],[-71.05279,42.33344],[-71.03716,42.2605],[-71.01979,42.22751]],[[-72.54922,42.14523],[-72.53278,42.15121],[-72.50288,42.14822],[-72.50138,42.14074],[-72.46251,42.15121],[-72.43859,42.14822],[-72.41317,42.1527],[-72.36832,42.1542],[-72.34291,42.16317],[-72.29955,42.14523],[-72.26217,42.13626],[-72.24872,42.12131],[-72.22928,42.11383],[-72.19789,42.12131],[-72.17994,42.11084],[-72.14705,42.11084],[-72.11267,42.11533],[-72.09323,42.11084],[-72.06483,42.11682],[-72.03941,42.13476],[-72.00801,42.14373],[-71.9811,42.14672],[-71.96316,42.14373],[-71.93326,42.14672],[-71.90635,42.15569],[-71.89738,42.16466],[-71.86897,42.17961],[-71.82711,42.19008],[-71.80618,42.21101],[-71.78675,42.21101],[-71.75535,42.22895],[-71.74189,42.2439],[-71.7105,42.24988],[-71.67163,42.27978],[-71.64771,42.31865],[-71.63874,42.32015],[-71.60584,42.3351],[-71.57445,42.34108]],[[-71.00334,42.42181],[-70.98689,42.44274],[-70.96447,42.46367]],[[-71.7703,42.2738],[-71.70302,42.27679],[-71.66864,42.28277],[-71.60136,42.28576],[-71.51166,42.29324],[-71.48923,42.29772],[-71.45933,42.29324],[-71.43541,42.30071],[-71.41597,42.29772],[-71.36963,42.29922],[-71.29637,42.30669],[-71.27245,42.31417]],[[-71.26946,42.31417],[-71.20816,42.31865],[-71.17676,42.32015],[-71.15135,42.32613],[-71.11098,42.33211]],[[-71.18424,42.18858],[-71.18723,42.20204],[-71.18125,42.22895]],[[-70.93457,42.46517],[-70.90168,42.48311],[-70.8927,42.49358],[-70.8942,42.5175]],[[-70.88074,42.55487],[-70.89121,42.57431]],[[-70.89869,42.52348],[-70.89121,42.52647],[-70.88074,42.55487]],[[-71.44288,42.14523],[-71.36664,42.16317],[-71.25899,42.20503],[-71.24554,42.20204],[-71.22311,42.21849],[-71.21265,42.24091],[-71.18125,42.25437],[-71.17228,42.27081]],[[-71.14238,42.68644],[-71.06763,42.63112],[-71.01679,42.59673],[-71.01231,42.58926],[-70.97942,42.56384],[-70.94354,42.5459],[-70.93307,42.53544],[-70.91812,42.53693],[-70.8942,42.5175]],[[-71.11995,42.02413],[-71.10799,42.0331],[-71.07809,42.04207],[-71.08258,42.04954],[-71.04072,42.07496],[-71.01978,42.08094]],[[-71.4982,42.01665],[-71.48923,42.02562],[-71.49372,42.03459],[-71.48325,42.06151],[-71.47428,42.06898],[-71.47578,42.09141],[-71.47279,42.11383],[-71.45933,42.11682],[-71.44288,42.13626],[-71.44288,42.14523]],[[-70.94802,42.08094],[-70.94952,42.13775],[-70.9555,42.14672],[-70.9555,42.19456]],[[-71.39803,42.46666],[-71.37411,42.45321],[-71.33973,42.44424],[-71.32029,42.45022],[-71.29338,42.43826],[-71.26049,42.42929]],[[-70.71778,41.98825],[-70.7417,41.99572],[-70.76862,42.01366],[-70.79702,42.02263],[-70.80151,42.03459],[-70.84187,42.04356],[-70.86878,42.03908],[-70.90168,42.04356],[-70.91364,42.07646],[-70.92111,42.08393],[-70.93756,42.07945],[-70.97194,42.08244],[-71.01978,42.08094]],[[-71.57445,42.34108],[-71.53109,42.35155],[-71.50717,42.34856],[-71.46681,42.35603],[-71.45484,42.36052],[-71.42793,42.36052],[-71.39504,42.36351],[-71.33674,42.36052],[-71.27245,42.36799],[-71.25002,42.37547],[-71.22012,42.37846],[-71.18424,42.365],[-71.13789,42.35304]],[[-70.96148,42.59225],[-70.96148,42.59673],[-70.91065,42.70139],[-70.8942,42.75521],[-70.87626,42.79707],[-70.87626,42.81053]],[[-71.14387,42.38743],[-71.14088,42.39789]],[[-71.10949,42.35454],[-71.11547,42.36799],[-71.14387,42.37846],[-71.14387,42.38743]],[[-71.14088,42.39789],[-71.1364,42.40238],[-71.15284,42.41583],[-71.15284,42.44573],[-71.16032,42.45769],[-71.17228,42.46218],[-71.19172,42.48909]],[[-71.44438,42.47414],[-71.39803,42.46666]],[[-71.13789,42.35304],[-71.09603,42.34856]],[[-71.07959,42.36201],[-71.10949,42.35454]],[[-71.06165,42.37098],[-71.03773,42.39191]],[[-71.26049,42.42929],[-71.24404,42.42181],[-71.22461,42.42181],[-71.17527,42.40985],[-71.14537,42.39939]],[[-71.12444,41.68176],[-71.11696,41.72512],[-71.12145,41.74754],[-71.11397,41.75801],[-71.08856,41.77446],[-71.07959,41.78343],[-71.0751,41.80884],[-71.04819,41.89406],[-71.02427,41.93592],[-71.02128,41.94938],[-71.02726,41.96134],[-71.02576,41.98526],[-71.0467,42.01964],[-71.06015,42.05702],[-71.06165,42.07945],[-71.05716,42.10337],[-71.07809,42.20204]],[[-71.06314,42.36949],[-71.06165,42.37098]],[[-71.22012,42.47713],[-71.26497,42.52348],[-71.27544,42.53245],[-71.30085,42.56534],[-71.30982,42.58477],[-71.32627,42.60869]],[[-71.03025,42.37397],[-71.02427,42.37995]],[[-71.25899,42.34108],[-71.17676,42.35753],[-71.12294,42.35753],[-71.10052,42.34856],[-71.03473,42.34706],[-71.02726,42.35304],[-71.03025,42.37397]],[[-71.06015,42.34706],[-71.05268,42.36052],[-71.07361,42.37547],[-71.0766,42.38593],[-71.10201,42.40836],[-71.105,42.44573],[-71.10351,42.46367],[-71.11696,42.48311],[-71.11846,42.50105]],[[-71.50269,42.51899],[-71.46232,42.49358],[-71.44438,42.47414]]]
# Natural Earth 1:10m 公开数据的选区与简化示例，非精测边界。https://www.naturalearthdata.com/about/terms-of-use/
NE_counties = {"Suffolk":[[[-71.0487,42.35944],[-71.03742,42.357],[-71.0277,42.35358],[-71.02001,42.34797],[-71.01456,42.33893],[-71.02986,42.33784],[-71.04231,42.33177],[-71.04678,42.32152],[-71.03844,42.30793],[-71.02721,42.30048],[-71.04027,42.28224],[-71.06737,42.2714],[-71.09684,42.26621],[-71.1099,42.24762],[-71.1426,42.23629],[-71.17542,42.2763],[-71.1912,42.28269],[-71.1647,42.30369],[-71.1522,42.29459],[-71.1167,42.32369],[-71.1069,42.34979],[-71.1226,42.35169],[-71.157,42.33009],[-71.1748,42.35079],[-71.12919,42.37144],[-71.10842,42.35088],[-71.07956,42.35777],[-71.06506,42.36906],[-71.06336,42.37311],[-71.07422,42.39066],[-71.05028,42.39286],[-71.0406,42.40179],[-71.02009,42.43829],[-71.02529,42.44489],[-71.0015,42.4383],[-70.96304,42.4383],[-70.97338,42.42512],[-70.97435,42.41645],[-70.96618,42.40038],[-70.96304,42.37836],[-70.96032,42.36905],[-70.9525,42.35944],[-70.96727,42.36074],[-70.98363,42.37661],[-70.99718,42.38056],[-71.00723,42.37759],[-71.00585,42.37079],[-70.99767,42.36367],[-70.98721,42.35944],[-71.00601,42.35712],[-71.02269,42.36664],[-71.03685,42.37246],[-71.0487,42.35944]]],"Middlesex":[[[-71.30632,42.70086],[-71.29631,42.70205],[-71.2884,42.70489],[-71.27365,42.71321],[-71.25908,42.72391],[-71.2406,42.67229],[-71.26179,42.65827],[-71.1714,42.61618],[-71.14862,42.61324],[-71.13529,42.59905],[-71.0573,42.60463],[-71.03383,42.58544],[-71.0282,42.57393],[-71.05801,42.57271],[-71.07103,42.55571],[-71.0753,42.53089],[-71.0412,42.52589],[-71.0356,42.50599],[-71.0542,42.47699],[-71.02009,42.43829],[-71.0406,42.40179],[-71.05028,42.39286],[-71.07422,42.39066],[-71.06336,42.37311],[-71.06506,42.36906],[-71.07956,42.35777],[-71.10842,42.35088],[-71.12919,42.37144],[-71.1748,42.35079],[-71.157,42.33009],[-71.179,42.31429],[-71.1647,42.30369],[-71.1912,42.28269],[-71.20409,42.28873],[-71.22735,42.31949],[-71.2699,42.32799],[-71.3271,42.31369],[-71.3081,42.27059],[-71.30257,42.24805],[-71.3321,42.24869],[-71.32962,42.23402],[-71.35206,42.20754],[-71.3438,42.20059],[-71.40438,42.1882],[-71.40218,42.17863],[-71.44396,42.17458],[-71.46372,42.15798],[-71.47788,42.15668],[-71.49711,42.16654],[-71.50712,42.18878],[-71.58319,42.19498],[-71.60284,42.21756],[-71.58738,42.25938],[-71.56743,42.26601],[-71.50594,42.26447],[-71.48621,42.31039],[-71.48648,42.32977],[-71.55125,42.32668],[-71.58535,42.31117],[-71.62564,42.34948],[-71.61005,42.35768],[-71.60791,42.37048],[-71.58021,42.38717],[-71.60393,42.39773],[-71.55905,42.41197],[-71.5422,42.46164],[-71.5589,42.47402],[-71.53139,42.52028],[-71.53887,42.5429],[-71.58033,42.55042],[-71.59474,42.54329],[-71.62912,42.54773],[-71.63959,42.52993],[-71.67861,42.53028],[-71.66461,42.61158],[-71.77292,42.64328],[-71.77532,42.63658],[-71.84472,42.63778],[-71.85842,42.63368],[-71.85782,42.67498],[-71.89709,42.70382],[-71.89726,42.71534],[-71.30632,42.70086]]],"Norfolk":[[[-70.82107,42.26751],[-70.7838,42.25967],[-70.77655,42.25626],[-70.78424,42.24066],[-70.78871,42.22296],[-70.82693,42.20067],[-70.84085,42.21313],[-70.85298,42.23987],[-70.84461,42.2605],[-70.82107,42.26751]],[[-70.99348,42.31098],[-70.99889,42.28376],[-70.98351,42.27961],[-70.96288,42.28022],[-70.9525,42.26724],[-70.95531,42.26179],[-70.96618,42.25381],[-70.96618,42.24958],[-70.96178,42.24624],[-70.95531,42.24331],[-70.94953,42.24282],[-70.94689,42.24649],[-70.9405,42.246],[-70.92577,42.25039],[-70.91485,42.22442],[-70.92464,42.15749],[-71.2608,42.02489],[-71.36356,41.98547],[-71.3849,41.98478],[-71.38708,42.01582],[-71.43893,42.01641],[-71.49798,42.01553],[-71.49812,42.09328],[-71.50086,42.11797],[-71.47796,42.13186],[-71.47788,42.15668],[-71.46372,42.15798],[-71.44396,42.17458],[-71.40218,42.17863],[-71.40438,42.1882],[-71.3438,42.20059],[-71.35206,42.20754],[-71.32962,42.23402],[-71.3321,42.24869],[-71.30257,42.24805],[-71.3081,42.27059],[-71.3271,42.31369],[-71.2699,42.32799],[-71.22735,42.31949],[-71.20409,42.28873],[-71.17542,42.2763],[-71.1426,42.23629],[-71.1099,42.24762],[-71.09684,42.26621],[-71.06737,42.2714],[-71.04027,42.28224],[-71.02721,42.30048],[-71.01781,42.3002],[-70.99348,42.31098]],[[-71.1647,42.30369],[-71.179,42.31429],[-71.157,42.33009],[-71.1226,42.35169],[-71.1069,42.34979],[-71.1167,42.32369],[-71.1522,42.29459],[-71.1647,42.30369]]],"Plymouth":[[[-70.84057,41.62889],[-70.85009,41.62954],[-70.84514,41.64467],[-70.88659,41.76006],[-70.90473,41.75795],[-70.92171,41.79085],[-71.02638,41.77923],[-71.01449,41.79937],[-71.03665,41.81632],[-70.97393,41.86078],[-70.99484,41.9259],[-71.05053,41.96503],[-71.08019,42.09569],[-70.92464,42.15749],[-70.91485,42.22442],[-70.92577,42.25039],[-70.90954,42.25723],[-70.89851,42.26386],[-70.8872,42.25056],[-70.8754,42.25446],[-70.86734,42.26484],[-70.8671,42.27066],[-70.88012,42.27668],[-70.89192,42.29072],[-70.89908,42.30659],[-70.89851,42.31843],[-70.85578,42.28392],[-70.83141,42.26968],[-70.82107,42.26751],[-70.84461,42.2605],[-70.85298,42.23987],[-70.84085,42.21313],[-70.82693,42.20067],[-70.78871,42.22296],[-70.78424,42.24066],[-70.77655,42.25626],[-70.76159,42.24921],[-70.74181,42.23566],[-70.7163,42.21186],[-70.71373,42.20515],[-70.71312,42.17243],[-70.70836,42.17219],[-70.69587,42.16389],[-70.67821,42.14411],[-70.65298,42.10904],[-70.63097,42.09252],[-70.63614,42.07543],[-70.62776,42.05915],[-70.59756,42.0231],[-70.59219,42.02009],[-70.59081,42.01732],[-70.59679,42.01065],[-70.60676,42.00458],[-70.6173,42.00324],[-70.62792,42.00556],[-70.63781,42.01065],[-70.62361,42.01606],[-70.6173,42.01679],[-70.6293,42.04434],[-70.63891,42.05891],[-70.64835,42.06525],[-70.65575,42.05801],[-70.66511,42.01065],[-70.67504,42.01472],[-70.68285,42.01606],[-70.69034,42.01472],[-70.71483,42.00267],[-70.65494,41.9571],[-70.62369,41.95506],[-70.60497,41.95254],[-70.56583,41.95539],[-70.54499,41.94062],[-70.52965,41.90648],[-70.52392,41.86839],[-70.53165,41.84178],[-70.53311,41.81623],[-70.56528,41.7867],[-70.63253,41.76283],[-70.62172,41.74647],[-70.6306,41.74014],[-70.64,41.74095],[-70.64818,41.7342],[-70.65144,41.72199],[-70.65827,41.72199],[-70.68981,41.73969],[-70.71044,41.74803],[-70.71972,41.74616],[-70.7233,41.71377],[-70.72191,41.70161],[-70.71288,41.68781],[-70.73933,41.69013],[-70.74909,41.67975],[-70.75609,41.66303],[-70.77432,41.64623],[-70.78604,41.66047],[-70.79784,41.65888],[-70.80573,41.65103],[-70.805,41.64256],[-70.82112,41.635],[-70.84057,41.62889]]],"Essex":[[[-70.81428,42.8773],[-70.81534,42.87027],[-70.80724,42.83495],[-70.80915,42.82624],[-70.81827,42.82392],[-70.86376,42.82624],[-70.85363,42.81696],[-70.84415,42.812],[-70.82274,42.80443],[-70.81265,42.80524],[-70.80915,42.80443],[-70.80578,42.80126],[-70.80077,42.79255],[-70.80435,42.78038],[-70.7751,42.71634],[-70.78262,42.70893],[-70.81241,42.74213],[-70.8236,42.74986],[-70.81961,42.71874],[-70.79845,42.70189],[-70.74161,42.68163],[-70.75711,42.67548],[-70.76529,42.6743],[-70.7751,42.67479],[-70.75711,42.65721],[-70.70132,42.65331],[-70.70006,42.64061],[-70.68228,42.63219],[-70.67768,42.64134],[-70.67955,42.66795],[-70.67142,42.67711],[-70.65897,42.68431],[-70.63174,42.69461],[-70.63366,42.68004],[-70.62991,42.67206],[-70.62125,42.66869],[-70.60786,42.66795],[-70.59805,42.66498],[-70.6022,42.64867],[-70.59704,42.64061],[-70.59704,42.63447],[-70.61148,42.63451],[-70.61844,42.62885],[-70.62344,42.62047],[-70.63174,42.61274],[-70.64733,42.60452],[-70.66588,42.60647],[-70.6691,42.61168],[-70.67475,42.61229],[-70.68639,42.60647],[-70.69567,42.5974],[-70.70132,42.58857],[-70.70889,42.58181],[-70.81029,42.56281],[-70.8614,42.54694],[-70.878,42.53754],[-70.87059,42.53071],[-70.8789,42.52595],[-70.88512,42.51996],[-70.88931,42.51227],[-70.89167,42.50275],[-70.8778,42.50788],[-70.86433,42.5183],[-70.85412,42.52367],[-70.85009,42.51366],[-70.84032,42.50487],[-70.83821,42.49917],[-70.84675,42.49657],[-70.8553,42.49506],[-70.86075,42.49136],[-70.86522,42.48688],[-70.88512,42.47285],[-70.89167,42.46931],[-70.8994,42.46817],[-70.91552,42.46943],[-70.92211,42.46556],[-70.9254,42.45319],[-70.91755,42.44278],[-70.90429,42.43439],[-70.89167,42.42829],[-70.91637,42.42243],[-70.94367,42.44697],[-70.96304,42.4383],[-71.0015,42.4383],[-71.02529,42.44489],[-71.0542,42.47699],[-71.0356,42.50599],[-71.0412,42.52589],[-71.0753,42.53089],[-71.07103,42.55571],[-71.05801,42.57271],[-71.0282,42.57393],[-71.03383,42.58544],[-71.0573,42.60463],[-71.13529,42.59905],[-71.14862,42.61324],[-71.1714,42.61618],[-71.26179,42.65827],[-71.2406,42.67229],[-71.25908,42.72391],[-71.24548,42.73667],[-71.23786,42.74046],[-71.22756,42.74375],[-71.20803,42.7481],[-71.19621,42.75215],[-71.18586,42.76075],[-71.18181,42.76751],[-71.17272,42.78626],[-71.16486,42.79688],[-71.15163,42.80972],[-71.14099,42.81595],[-71.13293,42.81822],[-71.12302,42.81939],[-71.10598,42.81873],[-71.0945,42.81712],[-71.08332,42.81707],[-71.0738,42.81939],[-71.06076,42.82642],[-71.05336,42.83199],[-71.03864,42.84534],[-71.0225,42.85474],[-70.92556,42.88653],[-70.91642,42.8868],[-70.90451,42.8854],[-70.87092,42.87469],[-70.84997,42.87066],[-70.81428,42.8773]]],"Rockingham":[[[-70.74409,43.08381],[-70.75451,43.05899],[-70.73249,43.0633],[-70.70954,43.06517],[-70.70421,43.05891],[-70.70849,43.04523],[-70.71589,43.03217],[-70.71972,43.02757],[-70.72838,43.0113],[-70.78181,42.94912],[-70.80329,42.91389],[-70.81188,42.89313],[-70.81428,42.8773],[-70.84997,42.87066],[-70.87092,42.87469],[-70.90451,42.8854],[-70.91642,42.8868],[-70.92556,42.88653],[-71.0225,42.85474],[-71.03864,42.84534],[-71.05336,42.83199],[-71.06076,42.82642],[-71.0738,42.81939],[-71.08332,42.81707],[-71.0945,42.81712],[-71.10598,42.81873],[-71.12302,42.81939],[-71.13293,42.81822],[-71.14099,42.81595],[-71.15163,42.80972],[-71.16486,42.79688],[-71.17272,42.78626],[-71.18181,42.76751],[-71.18586,42.76075],[-71.19621,42.75215],[-71.20803,42.7481],[-71.22756,42.74375],[-71.23786,42.74046],[-71.24548,42.73667],[-71.2599,42.75578],[-71.34944,42.77182],[-71.36305,42.78397],[-71.36162,42.79979],[-71.3865,42.82338],[-71.42708,42.82488],[-71.45131,42.93068],[-71.37541,42.93918],[-71.39221,43.00898],[-71.39367,43.03839],[-71.35618,43.10196],[-71.31535,43.16229],[-71.24721,43.27419],[-71.02669,43.13808],[-71.07206,43.08174],[-70.98216,43.0823],[-70.93323,43.09019],[-70.88802,43.08252],[-70.87918,43.08605],[-70.85938,43.13363],[-70.80641,43.1367],[-70.74409,43.08381]]],"Strafford":[[[-70.96237,43.53111],[-70.96218,43.51604],[-70.96467,43.50179],[-70.96657,43.49693],[-70.9676,43.49065],[-70.96774,43.48194],[-70.96479,43.46736],[-70.96359,43.45066],[-70.96657,43.4396],[-70.97641,43.41502],[-70.97778,43.40911],[-70.97795,43.4022],[-70.97685,43.39451],[-70.97263,43.38311],[-70.96743,43.37481],[-70.96071,43.36663],[-70.92975,43.34024],[-70.86667,43.27105],[-70.828,43.2523],[-70.82194,43.24707],[-70.81706,43.2399],[-70.81359,43.22559],[-70.81325,43.21675],[-70.81457,43.20887],[-70.82463,43.17862],[-70.8259,43.16748],[-70.82512,43.16145],[-70.80641,43.1367],[-70.85938,43.13363],[-70.87918,43.08605],[-70.88802,43.08252],[-70.93323,43.09019],[-70.98216,43.0823],[-71.07206,43.08174],[-71.02669,43.13808],[-71.24721,43.27419],[-71.16013,43.35585],[-71.17874,43.43944],[-71.19221,43.51258],[-71.12773,43.573],[-71.11182,43.50693],[-71.08916,43.51273],[-71.06704,43.52731],[-71.0373,43.52968],[-71.02443,43.48297],[-70.96237,43.53111]]]}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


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



def sheet_note(ax,x,y,s,fs=8.41,c=INK,b=False,ha="center",va="center",rot=0,ital=False,z=4,**kw):
    return ax.text(x,y,s,fontsize=fs,color=c,ha=ha,va=va,rotation=rot,style="italic" if ital else "normal",
                  weight="bold" if b else "normal",zorder=z,**kw)


def city_roads(ax,extent,areas=None,roads=None,shade=.18):
    from matplotlib.collections import PolyCollection,LineCollection
    ax.set_axis_off();ax.set(xlim=extent[:2],ylim=extent[2:])
    ax.add_patch(patches.Rectangle((0,0),1,1,transform=ax.transAxes,fc="#d7eafa",ec=INK,lw=.797,zorder=.023))
    areas=areas or NE_counties
    for j,b in enumerate(areas.values()):
        ax.add_collection(PolyCollection(b,fc=blend("#ced2d7",PAPER,.392 if j%2 else .78),ec="#a0a7b1",lw=.412,zorder=.5))
    ax.add_collection(LineCollection(roads or NE_bostonroads,colors="#193e85",lw=.78,alpha=shade,zorder=1.25))


def sample_zonesByPeriod(rng):
    doc = {}
    p = np.concatenate(NE_bostonroads)
    p = p[(p[:, 0] > -71.491) & (p[:, 0] < -70.85) & (p[:, 1] > 42.044) & (p[:, 1] < 42.64)]
    s = rng.choice(len(p), 296)
    q = p[s]
    end = q + rng.normal(0, 0.041, q.shape)
    doc['a'] = dict(view=[-71.493, -70.786, 42.052, 42.627], segments=np.stack([q, end], axis=1), title='Mobility barriers')
    periods = [2019, 2020, 2021]
    x = np.arange(1, 21)
    a = []
    for j in range(3):
        v = np.exp(-((x - 6 + j) / 4.9) ** 2)
        a.append(np.column_stack([0.067 + v * 0.114, 0.014 + (0.311 if j != 1 else 0.064) * v, 0.837 - 0.457 * v, 0.074 + (0.251 if j == 1 else 0.079) * v]) * rng.uniform(0.831, 1.19, (len(x), 4)))
    doc['b'] = dict(years=periods, x=x, values=a, categories=['Physical', 'Demographics', 'POI', 'Admin. boundary'], ylabel='Relative importance', xlabel='km')
    for j, k in enumerate('cd'):
        z = (np.array([0.828, -0.437, 0.217, 0.15, -0.36, -0.07, 0.091, 0.083, -0.226, 0.55]) if not j else np.array([0.761, 0.374, 0.069, 0.23, -0.426, 0.16, 0.062, -0.187, 0.21]))[:, None]
        f = np.exp(-x / 11) + 0.44
        a = np.hstack([z * f, z * 0.861]) + rng.normal(0, 0.088, (len(z), 21))
        terms = ['Nearby destinations', 'Similarity', 'Race', 'Income', 'Public transport', 'Waterways', 'Railways', 'Highways', 'Park', 'County'] if not j else ['Shopping', 'Transport', 'College', 'Culture', 'Office', 'Sports', 'Leisure', 'Grocery', 'Service']
        doc[k] = dict(coef=a, filled=abs(a) > 0.094, rows=terms, keys=[*x, 'All'], limit=1.34, xlabel='Distance (km)')
    return doc


def draw_roadBarrier(ax,d,i):
    from matplotlib.collections import LineCollection
    city_roads(ax,d["view"],d.get("boundaries"),d.get("roads"),.679)
    cuts=np.asarray(d["segments"],float)
    ax.add_collection(LineCollection(cuts,colors="#ba232a",lw=.579,alpha=.567,zorder=2))
    ax.text(.941,.949,d["title"],fontsize=9.28,ha="right",transform=ax.transAxes,bbox=dict(fc=PAPER,alpha=.911,ec="none",pad=.545))
    ax.text(.965,.054,str(len(cuts))+" links",ha="right",fontsize=8.74,transform=ax.transAxes,bbox=dict(fc=PAPER,ec=INK,lw=.595,pad=3.55))


def draw_positiveNegative(ax,d,i):
    schematic(ax);x=vector(d["x"])
    from matplotlib.ticker import PercentFormatter
    for j,(year,table) in enumerate(zip(d["years"],d["values"])):
        a=np.asarray(table,float)
        if a.min()<0 or a.shape!=(len(x),4) or np.any(a.sum(1)==0):raise ValueError("输入每组四列非负贡献，按行归一化")
        mat=a/a.sum(axis=1,keepdims=True)
        order=[0,3,1,2]
        q=subpanel(ax,[.341*j,0,.318,.987],7.96)
        stack_matrix(q,x,mat[:,order]*[1,-1,-1,-1],[d["categories"][k] for k in order],[color(k) for k in order],.866,lw=.356)
        q.set_ylim(-1.082,.389);q.margins(x=.007)
        q.set_yticks(np.arange(-1,.26,.25));q.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
        if j:q.set_yticklabels([])
        else:q.set_ylabel(d["ylabel"],fontsize=9.47)
        q.set_xlabel(str(year),labelpad=2,fontsize=9.58,weight="bold")
    ax.legend([patches.Patch(fc=c) for c in PALETTE],d["categories"],ncols=4,loc="lower center",bbox_to_anchor=(.5,1.02),fontsize=9.19,
             handlelength=1.76,handletextpad=.391,columnspacing=.775)
    sheet_note(ax,1.019,-.054,d["xlabel"],8.06)


def draw_coefSquares(ax,d,i):
    z=np.asarray(d["coef"],float);valid=np.array(d["filled"],bool)
    if z.shape!=valid.shape or z.shape!=(len(d["rows"]),len(d["keys"])):raise ValueError("系数、标记和标签需对齐")
    y,x=np.indices(z.shape);y=z.shape[0]-y
    lim=d["limit"]
    def signed(u):return np.sign(u)*np.sqrt(abs(u))
    def reverse(u):return np.sign(u)*np.square(u)
    norm=colors.FuncNorm((signed,reverse),vmin=-lim,vmax=lim)
    cm=colors.LinearSegmentedColormap.from_list("coef",["#216884",PAPER,"#bc1438"])
    size=np.clip(127*np.sqrt(abs(z)),5,77)
    ax.scatter(x[~valid],y[~valid],s=size[~valid],marker="s",fc="none",ec=cm(norm(z[~valid])),lw=.839)
    artist=ax.scatter(x[valid],y[valid],s=size[valid],c=z[valid],cmap=cm,norm=norm,marker="s",lw=0)
    ticks=list(range(0,len(d["keys"])-1,4))+[len(d["keys"])-1]
    ax.set_xticks(ticks,[str(d["keys"][k]) for k in ticks]);ax.set_yticks(y[:,0],d["rows"])
    ax.set(xlim=(-.851,z.shape[1]-.149),ylim=(.326,z.shape[0]+.695))
    ax.tick_params(labelsize=8.68,pad=1.96,length=0)
    ax.spines[:].set_visible(True);ax.spines[:].set_color("#bfc1c3")
    ax.set_xlabel(d["xlabel"],fontsize=8.77,labelpad=2.64)
    if i==3:
        bar=inset_bar(ax,artist,[1.049,.041,.039,.824],7.38,"vertical",[-1,-.5,-.1,0,.1,.5,1])
        bar.ax.set_title("Effect",fontsize=8.11,pad=5.29)


def stack_matrix(ax,x,values,names,tones,width=.83,edge=PAPER,lw=.36,labels=0,cut=.06,percent=False):
    """负贡献累计在零轴下。返回每个项目的正负端点。"""
    v=np.asarray(values,float);x=vector(x)
    if v.shape!=(len(x),len(names)) or len(tones)!=len(names) or not np.isfinite(v).all():
        raise ValueError("检查柱高矩阵和分项名称、颜色")
    p=np.zeros(len(x));n=p.copy()
    lim=np.abs(v).sum(1).max()
    for j,(z,t,c) in enumerate(zip(v.T,names,tones)):
        bottom=np.where(z>=0,p,n)
        ax.bar(x,z,bottom=bottom,label=t,fc=c,ec=edge,lw=lw,width=width)
        if labels:
            for a,y,b in zip(x,z,bottom):
                if abs(y)>cut*lim:
                    value=f"{y:.0%}" if percent else f"{y:.0f}"
                    contrast=np.dot(colors.to_rgb(c),[.299,.587,.114])
                    ax.text(a,b+y*.5,value,ha="center",va="center",fontsize=labels,color="white" if contrast<.46 else INK)
        p+=np.maximum(z,0);n+=np.minimum(z,0)
    ax.axhline(0,lw=.65,c=INK)
    return p,n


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


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'coefSquares': draw_coefSquares,
    'positiveNegative': draw_positiveNegative,
    'roadBarrier': draw_roadBarrier,
}
EXAMPLE = sample_zonesByPeriod
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
