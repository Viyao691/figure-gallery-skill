# 617 张图例的预览与源码

[返回首页](../README.md) · 所有示例均使用模拟数据。选择图名查看预览，选择 Python 文件查看源码。

下载标准库模板时，请把同一组的 `draw.py` 和 `data.json` 放在一起，然后用 `python draw.py --only 图号 --out output` 生成。期刊风格示例每份脚本可以独立使用，参见[换数说明](../README.md#试画期刊风格的双层箱线图)。

[精选](#精选) · [统计比较](#统计比较) · [趋势验证](#趋势验证) · [地图空间](#地图空间) · [网络流程](#网络流程) · [机理示意](#机理示意) · [优化决策](#优化决策) · [组合排版](#组合排版) · [期刊重绘](#期刊重绘)

## 精选

本组 8 张 · [draw.py](../skills/figure-gallery/examples/draw.py) · [data.json](../skills/figure-gallery/examples/data.json)


| 图名与预览 | 源码 | 图号 | 图型 |
| --- | --- | --- | --- |
| [观测序列与双层预测区间](../skills/figure-gallery/examples/figures/forecast.svg) | [draw.py](../skills/figure-gallery/examples/draw.py) | `forecast` | 折线图 |
| [分组差值与置信区间](../skills/figure-gallery/examples/figures/intervals.svg) | [draw.py](../skills/figure-gallery/examples/draw.py) | `intervals` | 区间点图 |
| [投入变化对成本的影响](../skills/figure-gallery/examples/figures/sensitivity.svg) | [draw.py](../skills/figure-gallery/examples/draw.py) | `sensitivity` | 龙卷风图 |
| [逐日预测残差与零线](../skills/figure-gallery/examples/figures/residuals.svg) | [draw.py](../skills/figure-gallery/examples/draw.py) | `residuals` | 残差图 |
| [每周分时占用率矩阵](../skills/figure-gallery/examples/figures/heatmap.svg) | [draw.py](../skills/figure-gallery/examples/draw.py) | `heatmap` | 热图 |
| [滚动验证与独立留出流程](../skills/figure-gallery/examples/figures/workflow.svg) | [draw.py](../skills/figure-gallery/examples/draw.py) | `workflow` | 流程图 |
| [工作日与周末分组回归](../skills/figure-gallery/examples/figures/scatter.svg) | [draw.py](../skills/figure-gallery/examples/draw.py) | `scatter` | 散点图 |
| [三种方案的等待时间分布](../skills/figure-gallery/examples/figures/distribution.svg) | [draw.py](../skills/figure-gallery/examples/draw.py) | `distribution` | 箱线图 |

## 统计比较

本组 28 张 · [draw.py](../skills/figure-gallery/examples/statistics/draw.py) · [data.json](../skills/figure-gallery/examples/statistics/data.json)


| 图名与预览 | 源码 | 图号 | 图型 |
| --- | --- | --- | --- |
| [条形图与区间点图](../skills/figure-gallery/examples/statistics/figures/stat-compare.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-compare` | 区间点图 |
| [构成比例图](../skills/figure-gallery/examples/statistics/figures/stat-composition.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-composition` | 百分比堆叠条形图 |
| [条件单位图](../skills/figure-gallery/examples/statistics/figures/stat-conditional.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-conditional` | 单位图 |
| [混淆矩阵](../skills/figure-gallery/examples/statistics/figures/stat-confusion.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-confusion` | 混淆矩阵 |
| [相关热图](../skills/figure-gallery/examples/statistics/figures/stat-correlation.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-correlation` | 相关热图 |
| [回归残差诊断图](../skills/figure-gallery/examples/statistics/figures/stat-diagnostics.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-diagnostics` | 残差图 |
| [发散堆叠条形图](../skills/figure-gallery/examples/statistics/figures/stat-diverging.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-diverging` | 发散条形图 |
| [箱线图与分布长尾](../skills/figure-gallery/examples/statistics/figures/stat-longtail.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-longtail` | 箱线图 |
| [离散频次柱形图](../skills/figure-gallery/examples/statistics/figures/stat-frequency.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-frequency` | 柱状图 |
| [双因素热图](../skills/figure-gallery/examples/statistics/figures/stat-factorial.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-factorial` | 热图 |
| [分组柱与配对点图](../skills/figure-gallery/examples/statistics/figures/stat-paired.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-paired` | 分组柱状图 |
| [风险比森林图](../skills/figure-gallery/examples/statistics/figures/stat-forest.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-forest` | 森林图 |
| [分组直方图](../skills/figure-gallery/examples/statistics/figures/stat-histogram.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-histogram` | 直方图 |
| [瀑布图](../skills/figure-gallery/examples/statistics/figures/stat-waterfall.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-waterfall` | 瀑布图 |
| [联合密度与回归图](../skills/figure-gallery/examples/statistics/figures/stat-joint.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-joint` | 联合密度图 |
| [等面积方块图](../skills/figure-gallery/examples/statistics/figures/stat-squares.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-squares` | 方块图 |
| [嵌套环图与马赛克图](../skills/figure-gallery/examples/statistics/figures/stat-nested.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-nested` | 马赛克图 |
| [散点矩阵](../skills/figure-gallery/examples/statistics/figures/stat-matrix.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-matrix` | 散点矩阵 |
| [主成分投影图](../skills/figure-gallery/examples/statistics/figures/stat-pca.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-pca` | 主成分分析 |
| [概率校准曲线](../skills/figure-gallery/examples/statistics/figures/stat-calibration.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-calibration` | 校准曲线 |
| [气泡图与指标对照](../skills/figure-gallery/examples/statistics/figures/stat-bubbles.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-bubbles` | 气泡图 |
| [分组回归与六边形密度图](../skills/figure-gallery/examples/statistics/figures/stat-hexbin.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-hexbin` | 六边形分箱图 |
| [山脊图](../skills/figure-gallery/examples/statistics/figures/stat-ridges.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-ridges` | 山脊图 |
| [单因素敏感性图](../skills/figure-gallery/examples/statistics/figures/stat-sensitivity.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-sensitivity` | 敏感性分析 |
| [饼图与双向对比图](../skills/figure-gallery/examples/statistics/figures/stat-pie.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-pie` | 双向条形图 |
| [成本堆叠面积图](../skills/figure-gallery/examples/statistics/figures/stat-costs.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-costs` | 堆叠面积图 |
| [ROC曲线](../skills/figure-gallery/examples/statistics/figures/stat-roc.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-roc` | ROC曲线 |
| [洛伦兹曲线](../skills/figure-gallery/examples/statistics/figures/stat-lorenz.svg) | [draw.py](../skills/figure-gallery/examples/statistics/draw.py) | `stat-lorenz` | 洛伦兹曲线 |

## 趋势验证

本组 19 张 · [draw.py](../skills/figure-gallery/examples/trends/draw.py) · [data.json](../skills/figure-gallery/examples/trends/data.json)


| 图名与预览 | 源码 | 图号 | 图型 |
| --- | --- | --- | --- |
| [运行寿命与删失](../skills/figure-gallery/examples/trends/figures/trend-survival.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-survival` | 生存曲线 |
| [分区域通勤构成](../skills/figure-gallery/examples/trends/figures/trend-composition.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-composition` | 分面构成图 |
| [配送批次累计份额](../skills/figure-gallery/examples/trends/figures/trend-allocation.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-allocation` | 累计分配阶梯图 |
| [活动前后客流差](../skills/figure-gallery/examples/trends/figures/trend-event.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-event` | 事件分面差异图 |
| [线性标定与残差](../skills/figure-gallery/examples/trends/figures/trend-fit.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-fit` | 拟合与残差图 |
| [留出段预测与检验](../skills/figure-gallery/examples/trends/figures/trend-prediction.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-prediction` | 留出预测带 |
| [昼夜水温与定时剖面](../skills/figure-gallery/examples/trends/figures/trend-profile.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-profile` | 时空热图与剖面 |
| [逐次预测区间命中](../skills/figure-gallery/examples/trends/figures/trend-coverage.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-coverage` | 区间覆盖图 |
| [巡检间隔与温度读数](../skills/figure-gallery/examples/trends/figures/trend-irregular.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-irregular` | 不等距时间轴 |
| [降雨概率校准](../skills/figure-gallery/examples/trends/figures/trend-probability.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-probability` | 概率诊断图 |
| [配对散点与边际分位数](../skills/figure-gallery/examples/trends/figures/trend-pairs.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-pairs` | 分位数与配对散点图 |
| [残差形状与正态分位数](../skills/figure-gallery/examples/trends/figures/trend-normality.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-normality` | 残差直方图与分位数图 |
| [序列残差的相关结构](../skills/figure-gallery/examples/trends/figures/trend-correlation.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-correlation` | 残差自相关与偏自相关图 |
| [联合响应与定温切片](../skills/figure-gallery/examples/trends/figures/trend-surface.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-surface` | 响应面与切片 |
| [滚动预测窗口误差](../skills/figure-gallery/examples/trends/figures/trend-rolling.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-rolling` | 滚动预测误差对照图 |
| [成本差距的来源](../skills/figure-gallery/examples/trends/figures/trend-decomposition.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-decomposition` | 方案差距与贡献分解图 |
| [分情景需求路径](../skills/figure-gallery/examples/trends/figures/trend-scenarios.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-scenarios` | 情景分面轨迹图 |
| [不同窗口的平滑效果](../skills/figure-gallery/examples/trends/figures/trend-average.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-average` | 滑动平均对照图 |
| [迭代误差与停止阈值](../skills/figure-gallery/examples/trends/figures/trend-convergence.svg) | [draw.py](../skills/figure-gallery/examples/trends/draw.py) | `trend-convergence` | 收敛曲线 |

## 地图空间

本组 20 张 · [draw.py](../skills/figure-gallery/examples/spatial/draw.py) · [data.json](../skills/figure-gallery/examples/spatial/data.json)


| 图名与预览 | 源码 | 图号 | 图型 |
| --- | --- | --- | --- |
| [三维点云与投影](../skills/figure-gallery/examples/spatial/figures/geo-cloud.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-cloud` | 三维散点图 |
| [饼图地图](../skills/figure-gallery/examples/spatial/figures/geo-pies.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-pies` | 饼图地图 |
| [矢量场与轨迹](../skills/figure-gallery/examples/spatial/figures/geo-vector.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-vector` | 矢量场图 |
| [分区设色图](../skills/figure-gallery/examples/spatial/figures/geo-choropleth.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-choropleth` | 分区设色图 |
| [等面积圆](../skills/figure-gallery/examples/spatial/figures/geo-area.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-area` | 比例符号图 |
| [分类栅格时序图](../skills/figure-gallery/examples/spatial/figures/geo-grid-series.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-grid-series` | 栅格地图 |
| [分区设色与比例符号图](../skills/figure-gallery/examples/spatial/figures/geo-bivariate.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-bivariate` | 复合地图 |
| [比例与不确定性地图](../skills/figure-gallery/examples/spatial/figures/geo-uncertainty.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-uncertainty` | 多面板地图 |
| [前后期差值地图](../skills/figure-gallery/examples/spatial/figures/geo-change.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-change` | 差值地图 |
| [传球有向网络](../skills/figure-gallery/examples/spatial/figures/geo-passes.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-passes` | 有向网络图 |
| [河道纵剖面](../skills/figure-gallery/examples/spatial/figures/geo-river.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-river` | 剖面图 |
| [轮廓叠合图](../skills/figure-gallery/examples/spatial/figures/geo-outline.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-outline` | 轮廓地图 |
| [服务区覆盖变化图](../skills/figure-gallery/examples/spatial/figures/geo-coverage.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-coverage` | 覆盖地图 |
| [采样点地图](../skills/figure-gallery/examples/spatial/figures/geo-sampling.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-sampling` | 点位地图 |
| [点位与柱形图](../skills/figure-gallery/examples/spatial/figures/geo-bars.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-bars` | 柱状地图 |
| [测站插值图](../skills/figure-gallery/examples/spatial/figures/geo-stations.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-stations` | 插值地图 |
| [栅格与等值线图](../skills/figure-gallery/examples/spatial/figures/geo-isolines.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-isolines` | 等值线图 |
| [等高线与地形图](../skills/figure-gallery/examples/spatial/figures/geo-topography.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-topography` | 等高线图 |
| [时间距离图](../skills/figure-gallery/examples/spatial/figures/geo-distance.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-distance` | 时空图 |
| [轨迹与垂向剖面](../skills/figure-gallery/examples/spatial/figures/geo-track.svg) | [draw.py](../skills/figure-gallery/examples/spatial/draw.py) | `geo-track` | 轨迹剖面图 |

## 网络流程

本组 38 张 · [draw.py](../skills/figure-gallery/examples/graphs/draw.py) · [data.json](../skills/figure-gallery/examples/graphs/data.json)


| 图名与预览 | 源码 | 图号 | 图型 |
| --- | --- | --- | --- |
| [巡检人员与站点的最短匹配](../skills/figure-gallery/examples/graphs/figures/graph-matching.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-matching` | 二分匹配图 |
| [五项指标的相关结构](../skills/figure-gallery/examples/graphs/figures/graph-correlation.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-correlation` | 相关网络 |
| [三类经费的分配去向](../skills/figure-gallery/examples/graphs/figures/graph-budget.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-budget` | 预算桑基图 |
| [往返路线的行驶与停留](../skills/figure-gallery/examples/graphs/figures/graph-itinerary.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-itinerary` | 行程时空图 |
| [同一网络的社群划分对照](../skills/figure-gallery/examples/graphs/figures/graph-communities.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-communities` | 社群对照图 |
| [服务渠道与处理结果](../skills/figure-gallery/examples/graphs/figures/graph-crossflow.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-crossflow` | 桑基图与交叉表 |
| [观测值的全链接层次聚类](../skills/figure-gallery/examples/graphs/figures/graph-dendrogram.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-dendrogram` | 层次聚类树 |
| [分区间的定向出行量](../skills/figure-gallery/examples/graphs/figures/graph-directed.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-directed` | 有向弦图与矩阵 |
| [能量转换与损耗](../skills/figure-gallery/examples/graphs/figures/graph-energy.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-energy` | 能量桑基图 |
| [节点之间的双边交换](../skills/figure-gallery/examples/graphs/figures/graph-chord.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-chord` | 无向弦图 |
| [库存补货的平衡回路](../skills/figure-gallery/examples/graphs/figures/graph-causal.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-causal` | 因果回路图 |
| [湿地营养级与摄食通量](../skills/figure-gallery/examples/graphs/figures/graph-food.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-food` | 食物网 |
| [三个时点的协作变化](../skills/figure-gallery/examples/graphs/figures/graph-temporal.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-temporal` | 时序网络 |
| [项目汇报关系与跨组协作](../skills/figure-gallery/examples/graphs/figures/graph-organization.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-organization` | 组织树与横向协作 |
| [通信与运输网络之间的依赖](../skills/figure-gallery/examples/graphs/figures/graph-multilayer.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-multilayer` | 多层网络 |
| [核心节点的一跳与两跳邻域](../skills/figure-gallery/examples/graphs/figures/graph-ego.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-ego` | 自我中心网络 |
| [申请筛查的阶段留存与构成](../skills/figure-gallery/examples/graphs/figures/graph-stages.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-stages` | 分阶段状态图 |
| [资源同步的标识变化](../skills/figure-gallery/examples/graphs/figures/graph-petri.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-petri` | Petri网 |
| [不确定需求下的方案收益](../skills/figure-gallery/examples/graphs/figures/graph-decisions.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-decisions` | 决策树 |
| [服务分流与各通道负载](../skills/figure-gallery/examples/graphs/figures/graph-queues.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-queues` | 排队网络 |
| [移除桥接点后的连通性](../skills/figure-gallery/examples/graphs/figures/graph-removal.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-removal` | 删点连通性对照图 |
| [按年份排列的引用关系](../skills/figure-gallery/examples/graphs/figures/graph-citations.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-citations` | 引用网络 |
| [断路前后的最短路径](../skills/figure-gallery/examples/graphs/figures/graph-shortest.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-shortest` | 最短路对照图 |
| [候选管线与最短连通骨架](../skills/figure-gallery/examples/graphs/figures/graph-spanning.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-spanning` | 生成树对照图 |
| [进出库数量与库存轨迹](../skills/figure-gallery/examples/graphs/figures/graph-stock.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-stock` | 存量流量图 |
| [多状态系统的一步转移](../skills/figure-gallery/examples/graphs/figures/graph-transition.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-transition` | 状态转移图 |
| [迭代优化的继续与停止](../skills/figure-gallery/examples/graphs/figures/graph-algorithm.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-algorithm` | 算法步骤图 |
| [标定反馈和验证误差](../skills/figure-gallery/examples/graphs/figures/graph-calibration.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-calibration` | 标定反馈流程图 |
| [增强回路与平衡回路](../skills/figure-gallery/examples/graphs/figures/graph-feedback.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-feedback` | 反馈回路对照图 |
| [质检分流的优先级规则](../skills/figure-gallery/examples/graphs/figures/graph-branch.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-branch` | 分支决策树 |
| [分批组装的合并顺序](../skills/figure-gallery/examples/graphs/figures/graph-merge.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-merge` | 合并树 |
| [数据到决策的分层结构](../skills/figure-gallery/examples/graphs/figures/graph-layers.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-layers` | 分层模型图 |
| [各模型对研究问题的支持](../skills/figure-gallery/examples/graphs/figures/graph-questions.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-questions` | 模型与分问对应图 |
| [三种网格邻域的并排对照](../skills/figure-gallery/examples/graphs/figures/graph-neighbors.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-neighbors` | 邻域情形图 |
| [相同任务的顺序与并行排程](../skills/figure-gallery/examples/graphs/figures/graph-parallel.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-parallel` | 并行时序图 |
| [从成因链到干预目标](../skills/figure-gallery/examples/graphs/figures/graph-objectives.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-objectives` | 问题树与目标树 |
| [设备运行的状态和触发事件](../skills/figure-gallery/examples/graphs/figures/graph-machine.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-machine` | 状态机图 |
| [由事件记录构建共现网络](../skills/figure-gallery/examples/graphs/figures/graph-records.svg) | [draw.py](../skills/figure-gallery/examples/graphs/draw.py) | `graph-records` | 记录到网络的转换图 |

## 机理示意

本组 21 张 · [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) · [data.json](../skills/figure-gallery/examples/mechanisms/data.json)


| 图名与预览 | 源码 | 图号 | 图型 |
| --- | --- | --- | --- |
| [往复压缩的能量损耗](../skills/figure-gallery/examples/mechanisms/figures/mech-hysteresis.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-hysteresis` | 力位移回线 |
| [弹性接触带的压力分布](../skills/figure-gallery/examples/mechanisms/figures/mech-contact.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-contact` | 接触载荷示意图 |
| [双脉冲实验的采样窗口](../skills/figure-gallery/examples/mechanisms/figures/mech-timing.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-timing` | 实验与采样时序图 |
| [阻容充电与阶跃响应](../skills/figure-gallery/examples/mechanisms/figures/mech-circuit.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-circuit` | 等效电路与响应图 |
| [林地到湿地的水分通道](../skills/figure-gallery/examples/mechanisms/figures/mech-ecosystem.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-ecosystem` | 生态场景总览 |
| [含水层的分层与厚度](../skills/figure-gallery/examples/mechanisms/figures/mech-cutaway.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-cutaway` | 立体剖切图 |
| [亮斑强度与二值分割](../skills/figure-gallery/examples/mechanisms/figures/mech-threshold.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-threshold` | 图像处理前后对照 |
| [湖盆水量收支](../skills/figure-gallery/examples/mechanisms/figures/mech-balance.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-balance` | 水量平衡图 |
| [样方抽取与个体计数](../skills/figure-gallery/examples/mechanisms/figures/mech-quadrats.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-quadrats` | 取样网格图 |
| [测量轮廓与外包边界](../skills/figure-gallery/examples/mechanisms/figures/mech-hull.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-hull` | 轮廓与凸包 |
| [格点上的局部移动选择](../skills/figure-gallery/examples/mechanisms/figures/mech-choice.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-choice` | 局部选择示意图 |
| [狭缝截光与透射光斑](../skills/figure-gallery/examples/mechanisms/figures/mech-cutoff.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-cutoff` | 光路截断图 |
| [颗粒视场与等比例放大](../skills/figure-gallery/examples/mechanisms/figures/mech-framing.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-framing` | 局部取景图 |
| [浅滩水草与捕食路径](../skills/figure-gallery/examples/mechanisms/figures/mech-predation.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-predation` | 栖境与捕食图 |
| [双挡板的重叠投影](../skills/figure-gallery/examples/mechanisms/figures/mech-projection.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-projection` | 投影遮挡图 |
| [两个运动体的相对速度](../skills/figure-gallery/examples/mechanisms/figures/mech-velocity.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-velocity` | 相对速度图 |
| [沿山脊剖面的日照与阴影](../skills/figure-gallery/examples/mechanisms/figures/mech-terrain.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-terrain` | 地形阴影图 |
| [疏伐前后的林分变化](../skills/figure-gallery/examples/mechanisms/figures/mech-intervention.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-intervention` | 干预阶段图 |
| [静水压力与液面深度](../skills/figure-gallery/examples/mechanisms/figures/mech-vessel.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-vessel` | 容器截面图 |
| [相对设计高程的挖填区](../skills/figure-gallery/examples/mechanisms/figures/mech-profile.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-profile` | 基准剖面图 |
| [恒流泵送与接收容量](../skills/figure-gallery/examples/mechanisms/figures/mech-apparatus.svg) | [draw.py](../skills/figure-gallery/examples/mechanisms/draw.py) | `mech-apparatus` | 实验装置与容量图 |

## 优化决策

本组 9 张 · [draw.py](../skills/figure-gallery/examples/decisions/draw.py) · [data.json](../skills/figure-gallery/examples/decisions/data.json)


| 图名与预览 | 源码 | 图号 | 图型 |
| --- | --- | --- | --- |
| [固定合同与按需择优的成本差](../skills/figure-gallery/examples/decisions/figures/decision-costs.svg) | [draw.py](../skills/figure-gallery/examples/decisions/draw.py) | `decision-costs` | 固定与重优化成本曲线 |
| [单参数敏感度与联合响应](../skills/figure-gallery/examples/decisions/figures/decision-sensitivity.svg) | [draw.py](../skills/figure-gallery/examples/decisions/draw.py) | `decision-sensitivity` | 龙卷风图与热图切片 |
| [覆盖阈值与预算上限](../skills/figure-gallery/examples/decisions/figures/decision-boundary.svg) | [draw.py](../skills/figure-gallery/examples/decisions/draw.py) | `decision-boundary` | 决策边界与预算权衡图 |
| [基本效应的强度与离散度](../skills/figure-gallery/examples/decisions/figures/decision-morris.svg) | [draw.py](../skills/figure-gallery/examples/decisions/draw.py) | `decision-morris` | Morris 参数筛选散点图 |
| [速度权重引发方案偏好翻转](../skills/figure-gallery/examples/decisions/figures/decision-reversal.svg) | [draw.py](../skills/figure-gallery/examples/decisions/draw.py) | `decision-reversal` | 权重交点与偏好翻转图 |
| [跨情景的方案排序变化](../skills/figure-gallery/examples/decisions/figures/decision-ranks.svg) | [draw.py](../skills/figure-gallery/examples/decisions/draw.py) | `decision-ranks` | 名次变化图 |
| [参数分岔与状态演化方向](../skills/figure-gallery/examples/decisions/figures/decision-bifurcation.svg) | [draw.py](../skills/figure-gallery/examples/decisions/draw.py) | `decision-bifurcation` | 分岔图与相轨迹 |
| [逐对分差与胜率门槛](../skills/figure-gallery/examples/decisions/figures/decision-paired.svg) | [draw.py](../skills/figure-gallery/examples/decisions/draw.py) | `decision-paired` | 配对差值与胜率阶梯图 |
| [预测期与各项方差贡献](../skills/figure-gallery/examples/decisions/figures/decision-variance.svg) | [draw.py](../skills/figure-gallery/examples/decisions/draw.py) | `decision-variance` | 方差贡献曲线 |

## 组合排版

本组 22 张 · [draw.py](../skills/figure-gallery/examples/layouts/draw.py) · [data.json](../skills/figure-gallery/examples/layouts/data.json)


| 图名与预览 | 源码 | 图号 | 图型 |
| --- | --- | --- | --- |
| [月度日历热图](../skills/figure-gallery/examples/layouts/figures/layout-calendar.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-calendar` | 日历热图 |
| [出流机制与削峰率](../skills/figure-gallery/examples/layouts/figures/layout-retention.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-retention` | 原理与科学插画 |
| [出流曲线与方案对比](../skills/figure-gallery/examples/layouts/figures/layout-outflow.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-outflow` | 折线图 |
| [台阶磨损测量流程](../skills/figure-gallery/examples/layouts/figures/layout-wear.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-wear` | 测量示意图 |
| [同轴排程对照](../skills/figure-gallery/examples/layouts/figures/layout-schedule.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-schedule` | 甘特图 |
| [农田生态系统关系图](../skills/figure-gallery/examples/layouts/figures/layout-farm.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-farm` | 科学插画 |
| [建模流程](../skills/figure-gallery/examples/layouts/figures/layout-pipeline.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-pipeline` | 流程图 |
| [拆题导图](../skills/figure-gallery/examples/layouts/figures/layout-questions.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-questions` | 思维导图 |
| [水量平衡原理](../skills/figure-gallery/examples/layouts/figures/layout-balance.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-balance` | 机理图 |
| [遮阳剖面与参数曲线](../skills/figure-gallery/examples/layouts/figures/layout-shade.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-shade` | 原理图 |
| [鳍肢长度分布](../skills/figure-gallery/examples/layouts/figures/layout-flippers.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-flippers` | 分布图 |
| [结局流向图](../skills/figure-gallery/examples/layouts/figures/layout-outcomes.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-outcomes` | 流向图 |
| [泳道流程版式](../skills/figure-gallery/examples/layouts/figures/layout-swimlane.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-swimlane` | 泳道图 |
| [有向网络优化前 · 原始节点顺序](../skills/figure-gallery/examples/layouts/figures/layout-layer-before.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-layer-before` | 有向网络图 |
| [有向网络优化后 · 分层重排](../skills/figure-gallery/examples/layouts/figures/layout-layer-after.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-layer-after` | 有向网络图 |
| [有向网络优化前 · 环形穿插](../skills/figure-gallery/examples/layouts/figures/layout-cluster-before.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-cluster-before` | 有向网络图 |
| [有向网络优化后 · 社群分离](../skills/figure-gallery/examples/layouts/figures/layout-cluster-after.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-cluster-after` | 有向网络图 |
| [配对区间与数值列](../skills/figure-gallery/examples/layouts/figures/layout-paired.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-paired` | 森林图 |
| [观测与情景分界](../skills/figure-gallery/examples/layouts/figures/layout-boundary.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-boundary` | 情景折线图 |
| [独立留出与验证支路](../skills/figure-gallery/examples/layouts/figures/layout-holdout.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-holdout` | 流程图 |
| [有向网络层内排序对照](../skills/figure-gallery/examples/layouts/figures/layout-layer-order.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-layer-order` | 有向网络图 |
| [每日单词难度预测与验证流程](../skills/figure-gallery/examples/layouts/figures/layout-word-difficulty.svg) | [draw.py](../skills/figure-gallery/examples/layouts/draw.py) | `layout-word-difficulty` | 流程图 |

## 期刊重绘

A 风格接近 · B 部分接近 · C 构图参考 · D 素材示意。前两列链接为本项目独立示例，最后一列为论文和作者资料的外部链接。


| 图名与预览 | 源码 | 等级 | 来源 |
| --- | --- | --- | --- |
| [中心机制与四类应用](../skills/figure-gallery/examples/studies/figures/N01.png) | [N01.py](../skills/figure-gallery/examples/studies/N01.py) | B | [论文](https://www.nature.com/articles/s41378-025-00993-5/figures/1) |
| [反应循环与候选构型](../skills/figure-gallery/examples/studies/figures/N02.png) | [N02.py](../skills/figure-gallery/examples/studies/N02.py) | B | [论文](https://www.nature.com/articles/s41467-025-66495-0/figures/1) |
| [局部放大与双支路汇合](../skills/figure-gallery/examples/studies/figures/N03.png) | [N03.py](../skills/figure-gallery/examples/studies/N03.py) | B | [论文](https://www.nature.com/articles/s41467-025-60570-2/figures/1) |
| [制备到细胞内部的跨尺度剖面](../skills/figure-gallery/examples/studies/figures/N04.png) | [N04.py](../skills/figure-gallery/examples/studies/N04.py) | C | [论文](https://www.nature.com/articles/s41467-026-68636-5/figures/1) |
| [连续组织界面与干预结果](../skills/figure-gallery/examples/studies/figures/N05.png) | [N05.py](../skills/figure-gallery/examples/studies/N05.py) | C | [论文](https://www.nature.com/articles/s41467-026-69382-4/figures/1) |
| [样本变换与编码解码架构](../skills/figure-gallery/examples/studies/figures/N06.png) | [N06.py](../skills/figure-gallery/examples/studies/N06.py) | B | [论文](https://www.nature.com/articles/s41467-023-40219-8/figures/1) |
| [生命周期与减排情景](../skills/figure-gallery/examples/studies/figures/N07.png) | [N07.py](../skills/figure-gallery/examples/studies/N07.py) | B | [论文](https://www.nature.com/articles/s41467-026-69893-0/figures/1) |
| [系统边界与情景矩阵](../skills/figure-gallery/examples/studies/figures/N08.png) | [N08.py](../skills/figure-gallery/examples/studies/N08.py) | B | [论文](https://www.nature.com/articles/s43247-024-01743-7/figures/1) |
| [筛选流程与排名证据](../skills/figure-gallery/examples/studies/figures/N09.png) | [N09.py](../skills/figure-gallery/examples/studies/N09.py) | C | [论文](https://www.nature.com/articles/s41587-024-02143-0/figures/1) |
| [应用场景与双管线对照](../skills/figure-gallery/examples/studies/figures/N10.png) | [N10.py](../skills/figure-gallery/examples/studies/N10.py) | B | [论文](https://www.nature.com/articles/s41467-026-68659-y/figures/1) |
| [热图与气泡矩阵分层](../skills/figure-gallery/examples/studies/figures/N11.png) | [N11.py](../skills/figure-gallery/examples/studies/N11.py) | C | [论文](https://www.nature.com/articles/s41586-025-09539-1/figures/1) |
| [原始影像到构成分解](../skills/figure-gallery/examples/studies/figures/N12.png) | [N12.py](../skills/figure-gallery/examples/studies/N12.py) | C | [论文](https://www.nature.com/articles/s41586-025-09539-1/figures/2) |
| [双条件原始观测与散点汇总](../skills/figure-gallery/examples/studies/figures/N13.png) | [N13.py](../skills/figure-gallery/examples/studies/N13.py) | C | [论文](https://www.nature.com/articles/s41586-025-09539-1/figures/3) |
| [两套对照下的分布与统计](../skills/figure-gallery/examples/studies/figures/N14.png) | [N14.py](../skills/figure-gallery/examples/studies/N14.py) | B | [论文](https://www.nature.com/articles/s41586-025-09539-1/figures/4) |
| [共享嵌入坐标的特征小图](../skills/figure-gallery/examples/studies/figures/N15.png) | [N15.py](../skills/figure-gallery/examples/studies/N15.py) | B | [论文](https://www.nature.com/articles/s41586-025-09539-1/figures/5) |
| [阈值筛选与动态响应](../skills/figure-gallery/examples/studies/figures/N16.png) | [N16.py](../skills/figure-gallery/examples/studies/N16.py) | C | [论文](https://www.nature.com/articles/s41586-026-10432-8/figures/4) |
| [重复干预的时间轨迹与终点](../skills/figure-gallery/examples/studies/figures/N17.png) | [N17.py](../skills/figure-gallery/examples/studies/N17.py) | C | [论文](https://www.nature.com/articles/s41586-026-10432-8/figures/10) |
| [配对变化与双时间线](../skills/figure-gallery/examples/studies/figures/N18.png) | [N18.py](../skills/figure-gallery/examples/studies/N18.py) | B | [论文](https://www.nature.com/articles/s41586-026-10432-8/figures/6) |
| [全球定位与区域微图](../skills/figure-gallery/examples/studies/figures/N19.png) | [N19.py](../skills/figure-gallery/examples/studies/N19.py) | B | [论文](https://www.nature.com/articles/s41586-021-03436-z/figures/1) · [分图脚本](https://github.com/rhugonnet/ww_tvol_study/blob/dbd4d059c4bc53d4ddb225d852eec7be4865f913/figures/fig_1_world_tdh.py) |
| [多源数据管线与独立验证](../skills/figure-gallery/examples/studies/figures/N20.png) | [N20.py](../skills/figure-gallery/examples/studies/N20.py) | C | [论文](https://www.nature.com/articles/s41586-021-03436-z/figures/5) |
| [同一投影下的多变量差值](../skills/figure-gallery/examples/studies/figures/N21.png) | [N21.py](../skills/figure-gallery/examples/studies/N21.py) | B | [论文](https://www.nature.com/articles/s41586-021-03436-z/figures/4) |
| [误差模型与逐步过滤](../skills/figure-gallery/examples/studies/figures/N22.png) | [N22.py](../skills/figure-gallery/examples/studies/N22.py) | A | [论文](https://www.nature.com/articles/s41586-021-03436-z/figures/7) |
| [卷对卷工艺与显微证据](../skills/figure-gallery/examples/studies/figures/N23.png) | [N23.py](../skills/figure-gallery/examples/studies/N23.py) | C | [论文](https://advanced.onlinelibrary.wiley.com/doi/full/10.1002/adfm.202308039) |
| [同构骨架与表面变化](../skills/figure-gallery/examples/studies/figures/N24.png) | [N24.py](../skills/figure-gallery/examples/studies/N24.py) | C | [论文](https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/smll.202303974#page=3) |
| [分段峰值扫描与相关矩阵](../skills/figure-gallery/examples/studies/figures/N25.png) | [N25.py](../skills/figure-gallery/examples/studies/N25.py) | B | [论文](https://www.nature.com/articles/s41586-026-10992-9/figures/1) |
| [网络总览与四列路径分解](../skills/figure-gallery/examples/studies/figures/N26.png) | [N26.py](../skills/figure-gallery/examples/studies/N26.py) | C | [论文](https://www.sciencedirect.com/science/article/pii/S1934590926002729) |
| [二维响应表与三维交互曲面](../skills/figure-gallery/examples/studies/figures/N27.png) | [N27.py](../skills/figure-gallery/examples/studies/N27.py) | C | [论文](https://www.nature.com/articles/s41467-025-65441-4/figures/2) |
| [分组柱上的原始点与误差](../skills/figure-gallery/examples/studies/figures/N28.png) | [N28.py](../skills/figure-gallery/examples/studies/N28.py) | A | [论文](https://www.nature.com/articles/s41467-025-65441-4/figures/3) |
| [单一路径族的四轴带图](../skills/figure-gallery/examples/studies/figures/N29.png) | [N29.py](../skills/figure-gallery/examples/studies/N29.py) | B | [论文](https://www.sciencedirect.com/science/article/pii/S1934590926002729) |
| [全球站点预测差值地图](../skills/figure-gallery/examples/studies/figures/N30.png) | [N30.py](../skills/figure-gallery/examples/studies/N30.py) | A | [论文](https://www.nature.com/articles/s41586-024-07145-1/figures/1) · [分图脚本](https://github.com/google-research-datasets/global_streamflow_model_paper/blob/1e88caf06120fc16a8ed61da310d32dfdfe87a13/notebooks/figure_1_global_f1_scores_map.ipynb) |
| [精确率与召回率的双层箱线图](../skills/figure-gallery/examples/studies/figures/N31.png) | [N31.py](../skills/figure-gallery/examples/studies/N31.py) | A | [论文](https://www.nature.com/articles/s41586-024-07145-1/figures/2) · [分图脚本](https://github.com/google-research-datasets/global_streamflow_model_paper/blob/1e88caf06120fc16a8ed61da310d32dfdfe87a13/notebooks/figure_2_return_period_reliability_distributions.ipynb) |
| [预报提前量与重现期的箱线矩阵](../skills/figure-gallery/examples/studies/figures/N32.png) | [N32.py](../skills/figure-gallery/examples/studies/N32.py) | A | [论文](https://www.nature.com/articles/s41586-024-07145-1/figures/3) · [分图脚本](https://github.com/google-research-datasets/global_streamflow_model_paper/blob/1e88caf06120fc16a8ed61da310d32dfdfe87a13/notebooks/figure_3_lead_time_reliability_distributions.ipynb) |
| [经济损失总量与空间分布联排](../skills/figure-gallery/examples/studies/figures/N33.png) | [N33.py](../skills/figure-gallery/examples/studies/N33.py) | A | [论文](https://www.nature.com/articles/s41586-024-07147-z/figures/1) |
| [两种情景下的区域损失排行](../skills/figure-gallery/examples/studies/figures/N34.png) | [N34.py](../skills/figure-gallery/examples/studies/N34.py) | A | [论文](https://www.nature.com/articles/s41586-024-07147-z/figures/2) |
| [供应链损失的双向条形剖面](../skills/figure-gallery/examples/studies/figures/N35.png) | [N35.py](../skills/figure-gallery/examples/studies/N35.py) | A | [论文](https://www.nature.com/articles/s41586-024-07147-z/figures/4) |
| [累计暴露曲线与阈值分布](../skills/figure-gallery/examples/studies/figures/N36.png) | [N36.py](../skills/figure-gallery/examples/studies/N36.py) | C | [论文](https://www.nature.com/articles/s41586-025-08907-1/figures/1) · [分图脚本](https://github.com/VUB-HYDR/2025_Grant_etal_Nature/blob/0d35df5bfb4a25bc863ea86c98d3c8adae8a0232/plot_ms.py#L49) |
| [世代风险与升温情景的联动地图](../skills/figure-gallery/examples/studies/figures/N37.png) | [N37.py](../skills/figure-gallery/examples/studies/N37.py) | B | [论文](https://www.nature.com/articles/s41586-025-08907-1/figures/2) · [分图脚本](https://github.com/VUB-HYDR/2025_Grant_etal_Nature/blob/0d35df5bfb4a25bc863ea86c98d3c8adae8a0232/plot_ms.py#L2370) |
| [六类极端事件的世代风险热图](../skills/figure-gallery/examples/studies/figures/N38.png) | [N38.py](../skills/figure-gallery/examples/studies/N38.py) | A | [论文](https://www.nature.com/articles/s41586-025-08907-1/figures/3) · [绘图代码包](https://github.com/VUB-HYDR/2025_Grant_etal_Nature/blob/0d35df5bfb4a25bc863ea86c98d3c8adae8a0232/plot_ms.py) |
| [脆弱人群地图与对称人口条形图](../skills/figure-gallery/examples/studies/figures/N39.png) | [N39.py](../skills/figure-gallery/examples/studies/N39.py) | B | [论文](https://www.nature.com/articles/s41586-025-08907-1/figures/4) · [分图脚本](https://github.com/VUB-HYDR/2025_Grant_etal_Nature/blob/0d35df5bfb4a25bc863ea86c98d3c8adae8a0232/plot_ms.py#L6793) |
| [概率天气预报的逐步生成示意](../skills/figure-gallery/examples/studies/figures/N40.png) | [N40.py](../skills/figure-gallery/examples/studies/N40.py) | B | [论文](https://www.nature.com/articles/s41586-024-08252-9/figures/1) |
| [集合预报场与气旋路径对比](../skills/figure-gallery/examples/studies/figures/N41.png) | [N41.py](../skills/figure-gallery/examples/studies/N41.py) | C | [论文](https://www.nature.com/articles/s41586-024-08252-9/figures/2) |
| [分层预报评分与校准诊断](../skills/figure-gallery/examples/studies/figures/N42.png) | [N42.py](../skills/figure-gallery/examples/studies/N42.py) | B | [论文](https://www.nature.com/articles/s41586-024-08252-9/figures/3) |
| [风电与气旋的并列预测检验](../skills/figure-gallery/examples/studies/figures/N43.png) | [N43.py](../skills/figure-gallery/examples/studies/N43.py) | B | [论文](https://www.nature.com/articles/s41586-024-08252-9/figures/4) |
| [材料发现的闭环算法与证据组图](../skills/figure-gallery/examples/studies/figures/N44.png) | [N44.py](../skills/figure-gallery/examples/studies/N44.py) | B | [论文](https://www.nature.com/articles/s41586-023-06735-9/figures/1) |
| [候选规模与物性一致性四联图](../skills/figure-gallery/examples/studies/figures/N45.png) | [N45.py](../skills/figure-gallery/examples/studies/N45.py) | A | [论文](https://www.nature.com/articles/s41586-023-06735-9/figures/2) |
| [四城绿地与降温效应地图矩阵](../skills/figure-gallery/examples/studies/figures/N46.png) | [N46.py](../skills/figure-gallery/examples/studies/N46.py) | C | [论文](https://www.nature.com/articles/s41467-024-51355-0/figures/1) |
| [全球城市点图与纬度剖面及雨云图](../skills/figure-gallery/examples/studies/figures/N47.png) | [N47.py](../skills/figure-gallery/examples/studies/N47.py) | A | [论文](https://www.nature.com/articles/s41467-024-51355-0/figures/2) |
| [双回归散点与路径系数组图](../skills/figure-gallery/examples/studies/figures/N48.png) | [N48.py](../skills/figure-gallery/examples/studies/N48.py) | B | [论文](https://www.nature.com/articles/s41467-024-51355-0/figures/4) |
| [逐小时电力调度的多情景堆叠图](../skills/figure-gallery/examples/studies/figures/N49.png) | [N49.py](../skills/figure-gallery/examples/studies/N49.py) | A | [论文](https://www.nature.com/articles/s41467-020-16184-x/figures/3) |
| [区域供需堆叠柱和输电流向地图](../skills/figure-gallery/examples/studies/figures/N50.png) | [N50.py](../skills/figure-gallery/examples/studies/N50.py) | C | [论文](https://www.nature.com/articles/s41467-020-16184-x/figures/7) |
| [扰动场景下的容量与发电构成](../skills/figure-gallery/examples/studies/figures/N51.png) | [N51.py](../skills/figure-gallery/examples/studies/N51.py) | B | [论文](https://www.nature.com/articles/s41467-020-16184-x/figures/8) |
| [电池寿命预测的四段模型流程](../skills/figure-gallery/examples/studies/figures/N52.png) | [N52.py](../skills/figure-gallery/examples/studies/N52.py) | B | [论文](https://www.nature.com/articles/s41467-025-66819-0/figures/1) |
| [退化轨迹与预测一致性矩阵](../skills/figure-gallery/examples/studies/figures/N53.png) | [N53.py](../skills/figure-gallery/examples/studies/N53.py) | B | [论文](https://www.nature.com/articles/s41467-025-66819-0/figures/3) |
| [不同阶段的分裂小提琴误差矩阵](../skills/figure-gallery/examples/studies/figures/N54.png) | [N54.py](../skills/figure-gallery/examples/studies/N54.py) | B | [论文](https://www.nature.com/articles/s41467-025-66819-0/figures/5) |
| [从卫星影像到城市流量的预测架构](../skills/figure-gallery/examples/studies/figures/N55.png) | [N55.py](../skills/figure-gallery/examples/studies/N55.py) | B | [论文](https://www.nature.com/articles/s41467-025-65373-z/figures/1) |
| [流量实测与预测地图及分层误差](../skills/figure-gallery/examples/studies/figures/N56.png) | [N56.py](../skills/figure-gallery/examples/studies/N56.py) | B | [论文](https://www.nature.com/articles/s41467-025-65373-z/figures/2) · [绘图代码包](https://github.com/GeoDS/Imagery2Flow/blob/1b9322739864134f94b07e9897c525c814502566/code/figs.ipynb) |
| [城市间迁移性能的四联热图](../skills/figure-gallery/examples/studies/figures/N57.png) | [N57.py](../skills/figure-gallery/examples/studies/N57.py) | A | [论文](https://www.nature.com/articles/s41467-025-65373-z/figures/5) |
| [足球传球网络与邻接矩阵对读](../skills/figure-gallery/examples/studies/figures/N58.png) | [N58.py](../skills/figure-gallery/examples/studies/N58.py) | A | [论文](https://www.nature.com/articles/s41598-020-76835-3/figures/1) |
| [多场比赛的网络比较流程](../skills/figure-gallery/examples/studies/figures/N59.png) | [N59.py](../skills/figure-gallery/examples/studies/N59.py) | A | [论文](https://www.nature.com/articles/s41598-020-76835-3/figures/2) |
| [网格粒度检验与主客场一致性](../skills/figure-gallery/examples/studies/figures/N60.png) | [N60.py](../skills/figure-gallery/examples/studies/N60.py) | B | [论文](https://www.nature.com/articles/s41598-020-76835-3/figures/3) |

| 图名与预览 | 源码 | 等级 | 来源 |
| --- | --- | --- | --- |
| [带边际箱线图的分组散点](../skills/figure-gallery/examples/studies/figures/N61.png) | [N61.py](../skills/figure-gallery/examples/studies/N61.py) | B | [论文](https://www.nature.com/articles/s41467-018-07992-3/figures/1) · [分图脚本](https://github.com/karkman/crassphage_project/blob/19a5536d96ff021b191b7aa1ac9e8f28745ea6d6/README.Rmd#L108) |
| [分组拟合线与点形双编码](../skills/figure-gallery/examples/studies/figures/N62.png) | [N62.py](../skills/figure-gallery/examples/studies/N62.py) | B | [论文](https://www.nature.com/articles/s41467-018-07992-3/figures/2) · [分图脚本](https://github.com/karkman/crassphage_project/blob/19a5536d96ff021b191b7aa1ac9e8f28745ea6d6/README.Rmd#L150) |
| [五场比赛与三类机会的球场热图](../skills/figure-gallery/examples/studies/figures/N63.png) | [N63.py](../skills/figure-gallery/examples/studies/N63.py) | A | [论文](https://www.nature.com/articles/s41598-021-89184-6/figures/2) · [绘图代码包](https://github.com/luisjordana/landscape-passing-opportunities/blob/a5680cc7735cbe5f4b49794fdb04f3688e5efd04/heatmap_creation.m) |
| [排放与电价的多年度策略散点](../skills/figure-gallery/examples/studies/figures/N64.png) | [N64.py](../skills/figure-gallery/examples/studies/N64.py) | B | [论文](https://www.nature.com/articles/s41467-023-40337-3/figures/2) · [分图脚本](https://github.com/switch-model/switch-china-open-model/blob/4265043ab2842a87255c7b3d0fcb7f03e4233f4f/peng_et_al_nc_2023/Fig2_Trade-off%20between%20national%20CO2%20and%20system%20costs.ipynb) |
| [供需两类地区的正负能量平衡柱](../skills/figure-gallery/examples/studies/figures/N65.png) | [N65.py](../skills/figure-gallery/examples/studies/N65.py) | B | [论文](https://www.nature.com/articles/s41467-023-40337-3/figures/4) · [分图脚本](https://github.com/switch-model/switch-china-open-model/blob/4265043ab2842a87255c7b3d0fcb7f03e4233f4f/peng_et_al_nc_2023/Fig4_Energy%20balance%20of%20two%20provinces.ipynb) |
| [威胁类型与物种保护缺口九宫格](../skills/figure-gallery/examples/studies/figures/N66.png) | [N66.py](../skills/figure-gallery/examples/studies/N66.py) | B | [论文](https://www.nature.com/articles/s41586-024-07498-7/figures/2) · [绘图代码包](https://github.com/rasenior/ConservationActions/blob/1da79f6bbec1fa70fdadf537a3ce8f652019ec59/code/7.figures_ctry_maps.Rmd) |
| [动物剪影中的类别占比矩阵](../skills/figure-gallery/examples/studies/figures/N67.png) | [N67.py](../skills/figure-gallery/examples/studies/N67.py) | B | [论文](https://www.nature.com/articles/s41586-024-07498-7/figures/4) · [绘图代码包](https://github.com/rasenior/ConservationActions/blob/1da79f6bbec1fa70fdadf537a3ce8f652019ec59/code/7.figures.Rmd) |
| [从物种出现矩阵到多样性指标](../skills/figure-gallery/examples/studies/figures/N68.png) | [N68.py](../skills/figure-gallery/examples/studies/N68.py) | C | [论文](https://www.nature.com/articles/s41586-025-08814-5/figures/1) |
| [生态响应与样地分布的上下联图](../skills/figure-gallery/examples/studies/figures/N69.png) | [N69.py](../skills/figure-gallery/examples/studies/N69.py) | B | [论文](https://www.nature.com/articles/s41586-025-08814-5/figures/2) |
| [食物网选取策略与可行域](../skills/figure-gallery/examples/studies/figures/N70.png) | [N70.py](../skills/figure-gallery/examples/studies/N70.py) | B | [论文](https://www.nature.com/articles/s41467-025-64179-3/figures/1) |
| [多策略的生态与经济双目标对照](../skills/figure-gallery/examples/studies/figures/N71.png) | [N71.py](../skills/figure-gallery/examples/studies/N71.py) | B | [论文](https://www.nature.com/articles/s41467-025-64179-3/figures/2) · [分图脚本](https://github.com/AWernerCode/Multi_fishery/blob/6442e476c2068734fea75b1912df77bdd4ca3b28/Werner_et_al_2025/Code/dataset_and_images/Figures_for_paper.R#L10) |
| [不同营养级的生物量变化箱线图](../skills/figure-gallery/examples/studies/figures/N72.png) | [N72.py](../skills/figure-gallery/examples/studies/N72.py) | B | [论文](https://www.nature.com/articles/s41467-025-64179-3/figures/3) · [分图脚本](https://github.com/AWernerCode/Multi_fishery/blob/6442e476c2068734fea75b1912df77bdd4ca3b28/Werner_et_al_2025/Code/dataset_and_images/Figures_for_paper.R#L185) |
| [多情景散点与合并样本的主次布局](../skills/figure-gallery/examples/studies/figures/N73.png) | [N73.py](../skills/figure-gallery/examples/studies/N73.py) | B | [论文](https://www.nature.com/articles/s41467-025-64179-3/figures/4) · [分图脚本](https://github.com/AWernerCode/Multi_fishery/blob/6442e476c2068734fea75b1912df77bdd4ca3b28/Werner_et_al_2025/Code/dataset_and_images/Figures_for_paper.R#L217) |
| [固定坐标的多指标响应散点组图](../skills/figure-gallery/examples/studies/figures/N74.png) | [N74.py](../skills/figure-gallery/examples/studies/N74.py) | B | [论文](https://www.nature.com/articles/s41467-025-64179-3/figures/5) · [分图脚本](https://github.com/AWernerCode/Multi_fishery/blob/6442e476c2068734fea75b1912df77bdd4ca3b28/Werner_et_al_2025/Code/dataset_and_images/Figures_for_paper.R#L394) |
| [夏奥会东道主奖牌矩阵](../skills/figure-gallery/examples/studies/figures/N75.png) | [N75.py](../skills/figure-gallery/examples/studies/N75.py) | A | [论文](https://www.nature.com/articles/s41598-022-27259-8/figures/1) |
| [两种零膨胀模型的拟合偏差点图](../skills/figure-gallery/examples/studies/figures/N76.png) | [N76.py](../skills/figure-gallery/examples/studies/N76.py) | B | [论文](https://www.nature.com/articles/s41598-022-27259-8/figures/3) |
| [陆海对照的二维密度与边际分布](../skills/figure-gallery/examples/studies/figures/N77.png) | [N77.py](../skills/figure-gallery/examples/studies/N77.py) | B | [论文](https://www.nature.com/articles/s41467-024-53241-1/figures/1) · [分图脚本](https://github.com/FRBCesab/pelagic/blob/8b16c32b815a77a05e70a338fa7bf02d817b3ff1/analyses/figure_1.R) |
| [陆海因素重要性的极坐标条形组图](../skills/figure-gallery/examples/studies/figures/N78.png) | [N78.py](../skills/figure-gallery/examples/studies/N78.py) | B | [论文](https://www.nature.com/articles/s41467-024-53241-1/figures/3) · [绘图代码包](https://github.com/FRBCesab/pelagic/blob/8b16c32b815a77a05e70a338fa7bf02d817b3ff1/analyses/fig2.R) |
| [九项因素的局部响应曲线](../skills/figure-gallery/examples/studies/figures/N79.png) | [N79.py](../skills/figure-gallery/examples/studies/N79.py) | A | [论文](https://www.nature.com/articles/s41467-024-53241-1/figures/4) · [绘图代码包](https://github.com/FRBCesab/pelagic/blob/8b16c32b815a77a05e70a338fa7bf02d817b3ff1/analyses/Fig3.R) |
| [保护优先等级和可实施性地图](../skills/figure-gallery/examples/studies/figures/N80.png) | [N80.py](../skills/figure-gallery/examples/studies/N80.py) | C | [论文](https://www.nature.com/articles/s41467-024-53241-1/figures/6) · [绘图代码包](https://github.com/FRBCesab/pelagic/tree/8b16c32b815a77a05e70a338fa7bf02d817b3ff1/analyses) |
| [几何求解中的神经与符号协作](../skills/figure-gallery/examples/studies/figures/N81.png) | [N81.py](../skills/figure-gallery/examples/studies/N81.py) | C | [论文](https://www.nature.com/articles/s41586-023-06747-5/figures/1) |
| [从几何构造到依赖图再到样本](../skills/figure-gallery/examples/studies/figures/N82.png) | [N82.py](../skills/figure-gallery/examples/studies/N82.py) | B | [论文](https://www.nature.com/articles/s41586-023-06747-5/figures/3) |
| [证明长度分布与典型几何实例](../skills/figure-gallery/examples/studies/figures/N83.png) | [N83.py](../skills/figure-gallery/examples/studies/N83.py) | B | [论文](https://www.nature.com/articles/s41586-023-06747-5/figures/4) |
| [推导文本与几何构造逐项对应](../skills/figure-gallery/examples/studies/figures/N84.png) | [N84.py](../skills/figure-gallery/examples/studies/N84.py) | C | [论文](https://www.nature.com/articles/s41586-023-06747-5/figures/5) |
| [假设生成与数学验证的反馈环](../skills/figure-gallery/examples/studies/figures/N85.png) | [N85.py](../skills/figure-gallery/examples/studies/N85.py) | B | [论文](https://www.nature.com/articles/s41586-021-04086-x/figures/1) |
| [特征贡献排序与二维密度证据](../skills/figure-gallery/examples/studies/figures/N86.png) | [N86.py](../skills/figure-gallery/examples/studies/N86.py) | B | [论文](https://www.nature.com/articles/s41586-021-04086-x/figures/3) · [绘图代码包](https://github.com/google-deepmind/mathematics_conjectures/blob/8302f29101019434e5a0a25807a4e42cd9d96414/knot_theory.ipynb) |
| [三角矩阵与网络子结构验证](../skills/figure-gallery/examples/studies/figures/N87.png) | [N87.py](../skills/figure-gallery/examples/studies/N87.py) | B | [论文](https://www.nature.com/articles/s41586-021-04086-x/figures/5) · [绘图代码包](https://github.com/google-deepmind/mathematics_conjectures/blob/8302f29101019434e5a0a25807a4e42cd9d96414/representation_theory.ipynb) |
| [物理方程与神经模块的混合模型](../skills/figure-gallery/examples/studies/figures/N88.png) | [N88.py](../skills/figure-gallery/examples/studies/N88.py) | C | [论文](https://www.nature.com/articles/s41586-024-07744-y/figures/1) |
| [随时效变化的误差曲线和全球评分](../skills/figure-gallery/examples/studies/figures/N89.png) | [N89.py](../skills/figure-gallery/examples/studies/N89.py) | B | [论文](https://www.nature.com/articles/s41586-024-07744-y/figures/2) |
| [天气场连续快照与局部放大](../skills/figure-gallery/examples/studies/figures/N90.png) | [N90.py](../skills/figure-gallery/examples/studies/N90.py) | C | [论文](https://www.nature.com/articles/s41586-024-07744-y/figures/3) |
| [气候模拟的时间趋势与空间偏差](../skills/figure-gallery/examples/studies/figures/N91.png) | [N91.py](../skills/figure-gallery/examples/studies/N91.py) | B | [论文](https://www.nature.com/articles/s41586-024-07744-y/figures/4) |
| [仿生传感器的部位与信号对应图](../skills/figure-gallery/examples/studies/figures/N92.png) | [N92.py](../skills/figure-gallery/examples/studies/N92.py) | C | [论文](https://www.nature.com/articles/s41467-024-48903-z/figures/1) |
| [多材料器件的分层结构与变形证据](../skills/figure-gallery/examples/studies/figures/N93.png) | [N93.py](../skills/figure-gallery/examples/studies/N93.py) | C | [论文](https://www.nature.com/articles/s41467-024-48903-z/figures/2) |
| [锂矿到电池正极的多阶段桑基图](../skills/figure-gallery/examples/studies/figures/N94.png) | [N94.py](../skills/figure-gallery/examples/studies/N94.py) | B | [论文](https://www.nature.com/articles/s41467-024-46418-1/figures/2) · [分图脚本](https://github.com/acheng98/ev-battery-chemistry-supply-chain-vulnerabilities/blob/6fbf2a5697dbcb027572f294657c029ea176b39f/SankeyData.py) |
| [供应中断的敏感性场景矩阵](../skills/figure-gallery/examples/studies/figures/N95.png) | [N95.py](../skills/figure-gallery/examples/studies/N95.py) | B | [论文](https://www.nature.com/articles/s41467-024-46418-1/figures/4) |
| [化石原料和循环替代路径对照](../skills/figure-gallery/examples/studies/figures/N96.png) | [N96.py](../skills/figure-gallery/examples/studies/N96.py) | C | [论文](https://www.nature.com/articles/s41893-022-01054-9/figures/1) |
| [相对环境阈值的极坐标分组柱](../skills/figure-gallery/examples/studies/figures/N97.png) | [N97.py](../skills/figure-gallery/examples/studies/N97.py) | B | [论文](https://www.nature.com/articles/s41893-022-01054-9/figures/2) |
| [环境足迹的正负贡献分解](../skills/figure-gallery/examples/studies/figures/N98.png) | [N98.py](../skills/figure-gallery/examples/studies/N98.py) | B | [论文](https://www.nature.com/articles/s41893-022-01054-9/figures/4) |
| [资源消耗与回收率的可行边界](../skills/figure-gallery/examples/studies/figures/N99.png) | [N99.py](../skills/figure-gallery/examples/studies/N99.py) | A | [论文](https://www.nature.com/articles/s41893-022-01054-9/figures/5) |
| [电池产能结构与增长轨迹](../skills/figure-gallery/examples/studies/figures/N100.png) | [N100.py](../skills/figure-gallery/examples/studies/N100.py) | B | [论文](https://www.nature.com/articles/s41560-023-01355-z/figures/1) |
| [工序变化与能耗矩阵的连线对照](../skills/figure-gallery/examples/studies/figures/N101.png) | [N101.py](../skills/figure-gallery/examples/studies/N101.py) | C | [论文](https://www.nature.com/articles/s41560-023-01355-z/figures/2) |
| [能耗变化的分段贡献柱](../skills/figure-gallery/examples/studies/figures/N102.png) | [N102.py](../skills/figure-gallery/examples/studies/N102.py) | B | [论文](https://www.nature.com/articles/s41560-023-01355-z/figures/5) |
| [充电负荷从个体到电网的流程](../skills/figure-gallery/examples/studies/figures/N103.png) | [N103.py](../skills/figure-gallery/examples/studies/N103.py) | C | [论文](https://www.nature.com/articles/s41560-022-01105-7/figures/1) · [分图脚本](https://github.com/Stanford-Sustainable-Systems-Lab/speech-grid-impact/blob/002cb137b5bd4e9cc9a8c01613118b18a2a6c20f/EVDemandModel_EVScenarios/Plotting/paperfig1_2a_loadprofiles.ipynb) |
| [充电需求日内剖面小多图](../skills/figure-gallery/examples/studies/figures/N104.png) | [N104.py](../skills/figure-gallery/examples/studies/N104.py) | B | [论文](https://www.nature.com/articles/s41560-022-01105-7/figures/2) · [分图脚本](https://github.com/Stanford-Sustainable-Systems-Lab/speech-grid-impact/blob/002cb137b5bd4e9cc9a8c01613118b18a2a6c20f/EVDemandModel_EVScenarios/Plotting/paperfig1_2a_loadprofiles.ipynb) |
| [负荷峰值与时刻的联合诊断](../skills/figure-gallery/examples/studies/figures/N105.png) | [N105.py](../skills/figure-gallery/examples/studies/N105.py) | B | [论文](https://www.nature.com/articles/s41560-022-01105-7/figures/3) · [分图脚本](https://github.com/Stanford-Sustainable-Systems-Lab/speech-grid-impact/blob/002cb137b5bd4e9cc9a8c01613118b18a2a6c20f/GridModel_GridImpact/MainPlotting/paperfig3ab_peakdemandincreases.ipynb) |
| [充电控制策略的多指标曲线](../skills/figure-gallery/examples/studies/figures/N106.png) | [N106.py](../skills/figure-gallery/examples/studies/N106.py) | B | [论文](https://www.nature.com/articles/s41560-022-01105-7/figures/6) · [分图脚本](https://github.com/Stanford-Sustainable-Systems-Lab/speech-grid-impact/blob/002cb137b5bd4e9cc9a8c01613118b18a2a6c20f/GridModel_GridImpact/MainPlotting/paperfig6a_emissions.ipynb) |
| [重型车辆电池成本预测与局部放大](../skills/figure-gallery/examples/studies/figures/N107.png) | [N107.py](../skills/figure-gallery/examples/studies/N107.py) | A | [论文](https://www.nature.com/articles/s41560-024-01531-9/figures/1) |
| [全球塑料循环的闭环物质流](../skills/figure-gallery/examples/studies/figures/N108.png) | [N108.py](../skills/figure-gallery/examples/studies/N108.py) | B | [论文](https://www.nature.com/articles/s43247-025-02169-5/figures/1) |
| [分链贸易流与区域净额联图](../skills/figure-gallery/examples/studies/figures/N109.png) | [N109.py](../skills/figure-gallery/examples/studies/N109.py) | B | [论文](https://www.nature.com/articles/s43247-025-02169-5/figures/2) |
| [产品存量与废弃物流的分层拆解](../skills/figure-gallery/examples/studies/figures/N110.png) | [N110.py](../skills/figure-gallery/examples/studies/N110.py) | C | [论文](https://www.nature.com/articles/s43247-025-02169-5/figures/4) |
| [净零能源情景的五步图解](../skills/figure-gallery/examples/studies/figures/N111.png) | [N111.py](../skills/figure-gallery/examples/studies/N111.py) | C | [论文](https://www.nature.com/articles/s41560-025-01898-3/figures/1) |
| [四类未来情景的分部门雷达图](../skills/figure-gallery/examples/studies/figures/N112.png) | [N112.py](../skills/figure-gallery/examples/studies/N112.py) | C | [论文](https://www.nature.com/articles/s41560-025-01898-3/figures/3) |
| [多情景预测线与外部基准范围](../skills/figure-gallery/examples/studies/figures/N113.png) | [N113.py](../skills/figure-gallery/examples/studies/N113.py) | B | [论文](https://www.nature.com/articles/s41560-025-01898-3/figures/4) |
| [多源气象观测的编码预测解码流程](../skills/figure-gallery/examples/studies/figures/N114.png) | [N114.py](../skills/figure-gallery/examples/studies/N114.py) | C | [论文](https://www.nature.com/articles/s41586-025-08897-0/figures/1) |
| [预报场实况场与差值场的三列对照](../skills/figure-gallery/examples/studies/figures/N115.png) | [N115.py](../skills/figure-gallery/examples/studies/N115.py) | B | [论文](https://www.nature.com/articles/s41586-025-08897-0/figures/3) |
| [消融实验的时间热矩阵](../skills/figure-gallery/examples/studies/figures/N116.png) | [N116.py](../skills/figure-gallery/examples/studies/N116.py) | B | [论文](https://www.nature.com/articles/s41586-025-08897-0/figures/4) |
| [站点预报误差与分区汇总](../skills/figure-gallery/examples/studies/figures/N117.png) | [N117.py](../skills/figure-gallery/examples/studies/N117.py) | B | [论文](https://www.nature.com/articles/s41586-025-08897-0/figures/5) |
| [博弈网络的状态切换对照](../skills/figure-gallery/examples/studies/figures/N118.png) | [N118.py](../skills/figure-gallery/examples/studies/N118.py) | B | [论文](https://doi.org/10.1371/journal.pcbi.1007557.g001) · [绘图代码包](https://github.com/specialistgeneralist/Collaborating2Cooperate/blob/47fb61fcb579168ccba562a3ebf3da3d7ba4a280/fig_networks.m) |
| [合作水平的双参数等值面板](../skills/figure-gallery/examples/studies/figures/N119.png) | [N119.py](../skills/figure-gallery/examples/studies/N119.py) | B | [论文](https://doi.org/10.1371/journal.pcbi.1007557.g002) · [分图脚本](https://github.com/specialistgeneralist/Collaborating2Cooperate/blob/47fb61fcb579168ccba562a3ebf3da3d7ba4a280/fig_contours.m) |
| [重复模拟轨迹与均值收敛](../skills/figure-gallery/examples/studies/figures/N120.png) | [N120.py](../skills/figure-gallery/examples/studies/N120.py) | A | [论文](https://doi.org/10.1371/journal.pcbi.1007557.g003) · [分图脚本](https://github.com/specialistgeneralist/Collaborating2Cooperate/blob/47fb61fcb579168ccba562a3ebf3da3d7ba4a280/fig_timeseries.m) |

| 图名与预览 | 源码 | 等级 | 来源 |
| --- | --- | --- | --- |
| [不同稀疏度下的节点行为](../skills/figure-gallery/examples/studies/figures/N121.png) | [N121.py](../skills/figure-gallery/examples/studies/N121.py) | B | [论文](https://doi.org/10.1371/journal.pcbi.1007557.g004) · [绘图代码包](https://github.com/specialistgeneralist/Collaborating2Cooperate/blob/47fb61fcb579168ccba562a3ebf3da3d7ba4a280/fig_networks.m) |
| [轨道交通与接驳巴士双层网络](../skills/figure-gallery/examples/studies/figures/N122.png) | [N122.py](../skills/figure-gallery/examples/studies/N122.py) | B | [论文](https://doi.org/10.1371/journal.pone.0277577.g002) |
| [真实地铁线路与抽象子网并排](../skills/figure-gallery/examples/studies/figures/N123.png) | [N123.py](../skills/figure-gallery/examples/studies/N123.py) | C | [论文](https://doi.org/10.1371/journal.pone.0277577.g004) |
| [多条候选接驳线路的弧线图](../skills/figure-gallery/examples/studies/figures/N124.png) | [N124.py](../skills/figure-gallery/examples/studies/N124.py) | C | [论文](https://doi.org/10.1371/journal.pone.0277577.g005) |
| [多国铁路延误的并列网络地图](../skills/figure-gallery/examples/studies/figures/N125.png) | [N125.py](../skills/figure-gallery/examples/studies/N125.py) | B | [论文](https://doi.org/10.1371/journal.pone.0246077.g001) |
| [级联延误的空间序列与时间轨迹](../skills/figure-gallery/examples/studies/figures/N126.png) | [N126.py](../skills/figure-gallery/examples/studies/N126.py) | C | [论文](https://doi.org/10.1371/journal.pone.0246077.g002) |
| [观测与仿真的双地图加时间曲线](../skills/figure-gallery/examples/studies/figures/N127.png) | [N127.py](../skills/figure-gallery/examples/studies/N127.py) | C | [论文](https://doi.org/10.1371/journal.pone.0246077.g003) |
| [延误来源的正负分层时间图](../skills/figure-gallery/examples/studies/figures/N128.png) | [N128.py](../skills/figure-gallery/examples/studies/N128.py) | B | [论文](https://doi.org/10.1371/journal.pone.0246077.g004) |
| [干预时机与预测性能的三角矩阵](../skills/figure-gallery/examples/studies/figures/N129.png) | [N129.py](../skills/figure-gallery/examples/studies/N129.py) | C | [论文](https://doi.org/10.1371/journal.pone.0246077.g005) |
| [气旋集合预报的轨迹与概率锥](../skills/figure-gallery/examples/studies/figures/N130.png) | [N130.py](../skills/figure-gallery/examples/studies/N130.py) | C | [论文](https://www.nature.com/articles/s41586-026-10953-2/figures/1) |
| [预报提前量与气旋误差](../skills/figure-gallery/examples/studies/figures/N131.png) | [N131.py](../skills/figure-gallery/examples/studies/N131.py) | B | [论文](https://www.nature.com/articles/s41586-026-10953-2/figures/2) |
| [集合预报的校准与技巧评分](../skills/figure-gallery/examples/studies/figures/N132.png) | [N132.py](../skills/figure-gallery/examples/studies/N132.py) | B | [论文](https://www.nature.com/articles/s41586-026-10953-2/figures/3) |
| [预报价值随成本比的变化](../skills/figure-gallery/examples/studies/figures/N133.png) | [N133.py](../skills/figure-gallery/examples/studies/N133.py) | B | [论文](https://www.nature.com/articles/s41586-026-10953-2/figures/4) |
| [共识预报的改进幅度](../skills/figure-gallery/examples/studies/figures/N134.png) | [N134.py](../skills/figure-gallery/examples/studies/N134.py) | B | [论文](https://www.nature.com/articles/s41586-026-10953-2/figures/5) |
| [红树林幼苗定植时间窗](../skills/figure-gallery/examples/studies/figures/N135.png) | [N135.py](../skills/figure-gallery/examples/studies/N135.py) | C | [论文](https://www.nature.com/articles/s41586-026-11089-z/figures/1) |
| [红树林沿岸样点与全球波况](../skills/figure-gallery/examples/studies/figures/N136.png) | [N136.py](../skills/figure-gallery/examples/studies/N136.py) | B | [论文](https://www.nature.com/articles/s41586-026-11089-z/figures/2) |
| [定植波高阈值的站点排序](../skills/figure-gallery/examples/studies/figures/N137.png) | [N137.py](../skills/figure-gallery/examples/studies/N137.py) | C | [论文](https://www.nature.com/articles/s41586-026-11089-z/figures/3) |
| [海岸变化的敏感性对照](../skills/figure-gallery/examples/studies/figures/N138.png) | [N138.py](../skills/figure-gallery/examples/studies/N138.py) | B | [论文](https://www.nature.com/articles/s41586-026-11089-z/figures/4) |
| [光学计算机的系统与实物](../skills/figure-gallery/examples/studies/figures/N139.png) | [N139.py](../skills/figure-gallery/examples/studies/N139.py) | C | [论文](https://www.nature.com/articles/s41586-025-09430-z/figures/1) |
| [光学计算的输入与输出](../skills/figure-gallery/examples/studies/figures/N140.png) | [N140.py](../skills/figure-gallery/examples/studies/N140.py) | B | [论文](https://www.nature.com/articles/s41586-025-09430-z/figures/2) |
| [循环计算单元展开图](../skills/figure-gallery/examples/studies/figures/N141.png) | [N141.py](../skills/figure-gallery/examples/studies/N141.py) | C | [论文](https://www.nature.com/articles/s41586-025-09430-z/figures/3) |
| [光学计算任务的性能比较](../skills/figure-gallery/examples/studies/figures/N142.png) | [N142.py](../skills/figure-gallery/examples/studies/N142.py) | C | [论文](https://www.nature.com/articles/s41586-025-09430-z/figures/4) |
| [树种组成与土壤食物网](../skills/figure-gallery/examples/studies/figures/N143.png) | [N143.py](../skills/figure-gallery/examples/studies/N143.py) | B | [论文](https://www.nature.com/articles/s41586-026-10455-1/figures/2) |
| [土壤食物网效应量的森林图](../skills/figure-gallery/examples/studies/figures/N144.png) | [N144.py](../skills/figure-gallery/examples/studies/N144.py) | B | [论文](https://www.nature.com/articles/s41586-026-10455-1/figures/3) |
| [树种效应的机制路径与验证](../skills/figure-gallery/examples/studies/figures/N145.png) | [N145.py](../skills/figure-gallery/examples/studies/N145.py) | B | [论文](https://www.nature.com/articles/s41586-026-10455-1/figures/4) |
| [蜜蜂归巢与机器人导航策略](../skills/figure-gallery/examples/studies/figures/N146.png) | [N146.py](../skills/figure-gallery/examples/studies/N146.py) | C | [论文](https://www.nature.com/articles/s41586-026-10461-3/figures/1) |
| [归巢仿真的路线与误差](../skills/figure-gallery/examples/studies/figures/N147.png) | [N147.py](../skills/figure-gallery/examples/studies/N147.py) | C | [论文](https://www.nature.com/articles/s41586-026-10461-3/figures/2) |
| [导航实测的环境与小提琴图](../skills/figure-gallery/examples/studies/figures/N148.png) | [N148.py](../skills/figure-gallery/examples/studies/N148.py) | C | [论文](https://www.nature.com/articles/s41586-026-10461-3/figures/3) |
| [场地导航路径与成功率](../skills/figure-gallery/examples/studies/figures/N149.png) | [N149.py](../skills/figure-gallery/examples/studies/N149.py) | C | [论文](https://www.nature.com/articles/s41586-026-10461-3/figures/4) |
| [光伏退役规模与地区构成](../skills/figure-gallery/examples/studies/figures/N150.png) | [N150.py](../skills/figure-gallery/examples/studies/N150.py) | B | [论文](https://www.nature.com/articles/s41586-026-10905-w/figures/1) |
| [光伏回收收益的分面排名](../skills/figure-gallery/examples/studies/figures/N151.png) | [N151.py](../skills/figure-gallery/examples/studies/N151.py) | B | [论文](https://www.nature.com/articles/s41586-026-10905-w/figures/2) |
| [再生收益的地区差异](../skills/figure-gallery/examples/studies/figures/N152.png) | [N152.py](../skills/figure-gallery/examples/studies/N152.py) | B | [论文](https://www.nature.com/articles/s41586-026-10905-w/figures/3) |
| [光伏收益与离散度的阈值比较](../skills/figure-gallery/examples/studies/figures/N153.png) | [N153.py](../skills/figure-gallery/examples/studies/N153.py) | B | [论文](https://www.nature.com/articles/s41586-026-10905-w/figures/4) |
| [补贴路径与回收收益的权衡](../skills/figure-gallery/examples/studies/figures/N154.png) | [N154.py](../skills/figure-gallery/examples/studies/N154.py) | C | [论文](https://www.nature.com/articles/s41586-026-10905-w/figures/5) |
| [文化遗产与植物调查的空间联系](../skills/figure-gallery/examples/studies/figures/N155.png) | [N155.py](../skills/figure-gallery/examples/studies/N155.py) | C | [论文](https://www.nature.com/articles/s41586-026-10741-y/figures/1) |
| [植物气候影响的区域地图矩阵](../skills/figure-gallery/examples/studies/figures/N156.png) | [N156.py](../skills/figure-gallery/examples/studies/N156.py) | B | [论文](https://www.nature.com/articles/s41586-026-10741-y/figures/2) |
| [文化遗产风险与空间暴露](../skills/figure-gallery/examples/studies/figures/N157.png) | [N157.py](../skills/figure-gallery/examples/studies/N157.py) | B | [论文](https://www.nature.com/articles/s41586-026-10741-y/figures/3) |
| [大气甲烷记录的多尺度对读](../skills/figure-gallery/examples/studies/figures/N158.png) | [N158.py](../skills/figure-gallery/examples/studies/N158.py) | B | [论文](https://www.nature.com/articles/s41586-026-10938-1/figures/1) · [分图脚本](https://zenodo.org/records/18657346) |
| [甲烷长期记录的分层时序](../skills/figure-gallery/examples/studies/figures/N159.png) | [N159.py](../skills/figure-gallery/examples/studies/N159.py) | B | [论文](https://www.nature.com/articles/s41586-026-10938-1/figures/2) · [分图脚本](https://zenodo.org/records/18657346) |
| [乒乓球机器人的感知与控制](../skills/figure-gallery/examples/studies/figures/N160.png) | [N160.py](../skills/figure-gallery/examples/studies/N160.py) | C | [论文](https://www.nature.com/articles/s41586-026-10338-5/figures/1) |
| [乒乓球场与传感器布置](../skills/figure-gallery/examples/studies/figures/N161.png) | [N161.py](../skills/figure-gallery/examples/studies/N161.py) | C | [论文](https://www.nature.com/articles/s41586-026-10338-5/figures/2) |
| [人机对赛评估与落点分布](../skills/figure-gallery/examples/studies/figures/N162.png) | [N162.py](../skills/figure-gallery/examples/studies/N162.py) | B | [论文](https://www.nature.com/articles/s41586-026-10338-5/figures/3) |
| [击球瞬间与运动轨迹同步](../skills/figure-gallery/examples/studies/figures/N163.png) | [N163.py](../skills/figure-gallery/examples/studies/N163.py) | B | [论文](https://www.nature.com/articles/s41586-026-10338-5/figures/4) |
| [食物系统情景的多模型估计](../skills/figure-gallery/examples/studies/figures/N164.png) | [N164.py](../skills/figure-gallery/examples/studies/N164.py) | B | [论文](https://www.nature.com/articles/s41586-026-10775-2/figures/1) · [绘图代码包](https://zenodo.org/records/14876855) |
| [农产品产值与实物量的构成](../skills/figure-gallery/examples/studies/figures/N165.png) | [N165.py](../skills/figure-gallery/examples/studies/N165.py) | B | [论文](https://www.nature.com/articles/s41586-026-10775-2/figures/3) · [绘图代码包](https://zenodo.org/records/14876855) |
| [农业用地长期演化与未来分支](../skills/figure-gallery/examples/studies/figures/N166.png) | [N166.py](../skills/figure-gallery/examples/studies/N166.py) | C | [论文](https://www.nature.com/articles/s41586-026-10775-2/figures/4) |
| [多模型集合的分析流程](../skills/figure-gallery/examples/studies/figures/N167.png) | [N167.py](../skills/figure-gallery/examples/studies/N167.py) | B | [论文](https://www.nature.com/articles/s41586-026-10775-2/figures/5) |
| [全球氢源汇的时序分面](../skills/figure-gallery/examples/studies/figures/N168.png) | [N168.py](../skills/figure-gallery/examples/studies/N168.py) | B | [论文](https://www.nature.com/articles/s41586-025-09806-1/figures/1) |
| [大气氢的来源与汇](../skills/figure-gallery/examples/studies/figures/N169.png) | [N169.py](../skills/figure-gallery/examples/studies/N169.py) | C | [论文](https://www.nature.com/articles/s41586-025-09806-1/figures/2) |
| [全球氢源汇与纬向剖面](../skills/figure-gallery/examples/studies/figures/N170.png) | [N170.py](../skills/figure-gallery/examples/studies/N170.py) | A | [论文](https://www.nature.com/articles/s41586-025-09806-1/figures/3) |
| [分区氢收支瀑布图](../skills/figure-gallery/examples/studies/figures/N171.png) | [N171.py](../skills/figure-gallery/examples/studies/N171.py) | B | [论文](https://www.nature.com/articles/s41586-025-09806-1/figures/4) |
| [全球氢使用与排放情景带](../skills/figure-gallery/examples/studies/figures/N172.png) | [N172.py](../skills/figure-gallery/examples/studies/N172.py) | B | [论文](https://www.nature.com/articles/s41586-025-09806-1/figures/5) |
| [降水站观测覆盖与局部放大](../skills/figure-gallery/examples/studies/figures/N173.png) | [N173.py](../skills/figure-gallery/examples/studies/N173.py) | C | [论文](https://www.nature.com/articles/s41586-026-10300-5/figures/1) |
| [全球雨量站密度的环形比较](../skills/figure-gallery/examples/studies/figures/N174.png) | [N174.py](../skills/figure-gallery/examples/studies/N174.py) | C | [论文](https://www.nature.com/articles/s41586-026-10300-5/figures/2) |
| [新增观测站的选址优先级](../skills/figure-gallery/examples/studies/figures/N175.png) | [N175.py](../skills/figure-gallery/examples/studies/N175.py) | B | [论文](https://www.nature.com/articles/s41586-026-10300-5/figures/3) |
| [未来选址优先级的变化](../skills/figure-gallery/examples/studies/figures/N176.png) | [N176.py](../skills/figure-gallery/examples/studies/N176.py) | B | [论文](https://www.nature.com/articles/s41586-026-10300-5/figures/4) |
| [量子优化的双向变换步骤](../skills/figure-gallery/examples/studies/figures/N177.png) | [N177.py](../skills/figure-gallery/examples/studies/N177.py) | C | [论文](https://www.nature.com/articles/s41586-025-09527-5/figures/1) |
| [两条函数曲线与区间标识](../skills/figure-gallery/examples/studies/figures/N178.png) | [N178.py](../skills/figure-gallery/examples/studies/N178.py) | C | [论文](https://www.nature.com/articles/s41586-025-09527-5/figures/2) |
| [参数扫描阵列与性能轨迹](../skills/figure-gallery/examples/studies/figures/N179.png) | [N179.py](../skills/figure-gallery/examples/studies/N179.py) | C | [论文](https://www.nature.com/articles/s41586-025-09490-1/figures/2) |
| [实验空间的分布与降维对照](../skills/figure-gallery/examples/studies/figures/N180.png) | [N180.py](../skills/figure-gallery/examples/studies/N180.py) | C | [论文](https://www.nature.com/articles/s41586-025-09490-1/figures/5) |

| 图名与预览 | 源码 | 等级 | 来源 |
| --- | --- | --- | --- |
| [全球河岸形态与局部剖面](../skills/figure-gallery/examples/studies/figures/N181.png) | [N181.py](../skills/figure-gallery/examples/studies/N181.py) | C | [论文](https://www.nature.com/articles/s41586-026-10218-y/figures/1) · [绘图代码包](https://github.com/jswade/SWOT-river-volume/blob/653d6943b7f9e673b429f11646229f7fbeb37e13/src/swot_volume_plots.py) |
| [河道蓄水变化的全球对照](../skills/figure-gallery/examples/studies/figures/N182.png) | [N182.py](../skills/figure-gallery/examples/studies/N182.py) | B | [论文](https://www.nature.com/articles/s41586-026-10218-y/figures/2) · [绘图代码包](https://github.com/jswade/SWOT-river-volume/blob/653d6943b7f9e673b429f11646229f7fbeb37e13/src/swot_volume_plots.py) |
| [流域观测的分级着色](../skills/figure-gallery/examples/studies/figures/N183.png) | [N183.py](../skills/figure-gallery/examples/studies/N183.py) | A | [论文](https://www.nature.com/articles/s41586-026-10218-y/figures/3) · [绘图代码包](https://github.com/jswade/SWOT-river-volume/blob/653d6943b7f9e673b429f11646229f7fbeb37e13/src/swot_volume_plots.py) |
| [月度河道蓄水估计对照](../skills/figure-gallery/examples/studies/figures/N184.png) | [N184.py](../skills/figure-gallery/examples/studies/N184.py) | B | [论文](https://www.nature.com/articles/s41586-026-10218-y/figures/4) · [绘图代码包](https://github.com/jswade/SWOT-river-volume/blob/653d6943b7f9e673b429f11646229f7fbeb37e13/src/swot_volume_plots.py) |
| [人机手写界面的采集示意](../skills/figure-gallery/examples/studies/figures/N185.png) | [N185.py](../skills/figure-gallery/examples/studies/N185.py) | C | [论文](https://www.nature.com/articles/s41586-025-09255-w/figures/1) |
| [手势分类表现与泛化能力](../skills/figure-gallery/examples/studies/figures/N186.png) | [N186.py](../skills/figure-gallery/examples/studies/N186.py) | B | [论文](https://www.nature.com/articles/s41586-025-09255-w/figures/2) |
| [手势解码任务与混淆矩阵](../skills/figure-gallery/examples/studies/figures/N187.png) | [N187.py](../skills/figure-gallery/examples/studies/N187.py) | C | [论文](https://www.nature.com/articles/s41586-025-09255-w/figures/3) |
| [解码网络的逐层嵌入](../skills/figure-gallery/examples/studies/figures/N188.png) | [N188.py](../skills/figure-gallery/examples/studies/N188.py) | C | [论文](https://www.nature.com/articles/s41586-025-09255-w/figures/4) |
| [手写解码个性化的样本效应](../skills/figure-gallery/examples/studies/figures/N189.png) | [N189.py](../skills/figure-gallery/examples/studies/N189.py) | B | [论文](https://www.nature.com/articles/s41586-025-09255-w/figures/5) |
| [全球物候与多尺度局部视图](../skills/figure-gallery/examples/studies/figures/N190.png) | [N190.py](../skills/figure-gallery/examples/studies/N190.py) | C | [论文](https://www.nature.com/articles/s41586-025-09410-3/figures/1) · [绘图代码包](https://github.com/erthward/phen_asynch/blob/4918409ab4921b7f6b21c4c7100a61922c42909f/src/phen/anal/div/plot_EOF_and_RGB_results.py) |
| [空间物候差异与气候关联](../skills/figure-gallery/examples/studies/figures/N191.png) | [N191.py](../skills/figure-gallery/examples/studies/N191.py) | B | [论文](https://www.nature.com/articles/s41586-025-09410-3/figures/3) |
| [物候变化的跨物种图解](../skills/figure-gallery/examples/studies/figures/N192.png) | [N192.py](../skills/figure-gallery/examples/studies/N192.py) | C | [论文](https://www.nature.com/articles/s41586-025-09410-3/figures/4) |
| [样点分布与生境丰富度](../skills/figure-gallery/examples/studies/figures/N193.png) | [N193.py](../skills/figure-gallery/examples/studies/N193.py) | B | [论文](https://www.nature.com/articles/s41586-025-09277-4/figures/1) |
| [真菌丰富度与空间不确定性](../skills/figure-gallery/examples/studies/figures/N194.png) | [N194.py](../skills/figure-gallery/examples/studies/N194.py) | B | [论文](https://www.nature.com/articles/s41586-025-09277-4/figures/2) |
| [真菌热点与保护区占比](../skills/figure-gallery/examples/studies/figures/N195.png) | [N195.py](../skills/figure-gallery/examples/studies/N195.py) | C | [论文](https://www.nature.com/articles/s41586-025-09277-4/figures/4) |
| [两栖动物空间分布与密度侧图](../skills/figure-gallery/examples/studies/figures/N196.png) | [N196.py](../skills/figure-gallery/examples/studies/N196.py) | B | [论文](https://www.nature.com/articles/s41586-025-08665-0/figures/1) · [分图脚本](https://github.com/p-pottier/Vulnerability_amphibians_global_warming/blob/f47fb6b4935ac4265c0302e2a1c7e51d7b49fdf9/R/Master_file.Rmd#L33608) |
| [两栖动物系统树与分类覆盖](../skills/figure-gallery/examples/studies/figures/N197.png) | [N197.py](../skills/figure-gallery/examples/studies/N197.py) | C | [论文](https://www.nature.com/articles/s41586-025-08665-0/figures/2) · [分图脚本](https://github.com/p-pottier/Vulnerability_amphibians_global_warming/blob/f47fb6b4935ac4265c0302e2a1c7e51d7b49fdf9/R/Master_file.Rmd#L33720) |
| [气候情景与纬向热安全裕度](../skills/figure-gallery/examples/studies/figures/N198.png) | [N198.py](../skills/figure-gallery/examples/studies/N198.py) | B | [论文](https://www.nature.com/articles/s41586-025-08665-0/figures/3) · [分图脚本](https://github.com/p-pottier/Vulnerability_amphibians_global_warming/blob/f47fb6b4935ac4265c0302e2a1c7e51d7b49fdf9/R/Master_file.Rmd#L33831) |
| [受影响物种与纬度梯度](../skills/figure-gallery/examples/studies/figures/N199.png) | [N199.py](../skills/figure-gallery/examples/studies/N199.py) | C | [论文](https://www.nature.com/articles/s41586-025-08665-0/figures/5) · [分图脚本](https://github.com/p-pottier/Vulnerability_amphibians_global_warming/blob/f47fb6b4935ac4265c0302e2a1c7e51d7b49fdf9/R/Master_file.Rmd#L34780) |
| [卫星测高的跨尺度细节](../skills/figure-gallery/examples/studies/figures/N200.png) | [N200.py](../skills/figure-gallery/examples/studies/N200.py) | C | [论文](https://www.nature.com/articles/s41586-025-08722-8/figures/1) · [分图脚本](https://zenodo.org/records/14736001) |
| [全球海洋中小尺度信号](../skills/figure-gallery/examples/studies/figures/N201.png) | [N201.py](../skills/figure-gallery/examples/studies/N201.py) | B | [论文](https://www.nature.com/articles/s41586-025-08722-8/figures/2) · [分图脚本](https://zenodo.org/records/14736001) |
| [内波振幅的条带放大](../skills/figure-gallery/examples/studies/figures/N202.png) | [N202.py](../skills/figure-gallery/examples/studies/N202.py) | C | [论文](https://www.nature.com/articles/s41586-025-08722-8/figures/3) · [分图脚本](https://zenodo.org/records/14736001) |
| [海洋涡旋的多源观测](../skills/figure-gallery/examples/studies/figures/N203.png) | [N203.py](../skills/figure-gallery/examples/studies/N203.py) | C | [论文](https://www.nature.com/articles/s41586-025-08722-8/figures/4) · [分图脚本](https://zenodo.org/records/14736001) |
| [农业观测覆盖与样本分布](../skills/figure-gallery/examples/studies/figures/N204.png) | [N204.py](../skills/figure-gallery/examples/studies/N204.py) | C | [论文](https://www.nature.com/articles/s41586-025-09085-w/figures/1) |
| [农作物产量变化的六幅情景图](../skills/figure-gallery/examples/studies/figures/N205.png) | [N205.py](../skills/figure-gallery/examples/studies/N205.py) | B | [论文](https://www.nature.com/articles/s41586-025-09085-w/figures/2) |
| [主要作物的经济影响与响应曲线](../skills/figure-gallery/examples/studies/figures/N206.png) | [N206.py](../skills/figure-gallery/examples/studies/N206.py) | C | [论文](https://www.nature.com/articles/s41586-025-09085-w/figures/3) |
| [地球边界的四时期扇区对比](../skills/figure-gallery/examples/studies/figures/N207.png) | [N207.py](../skills/figure-gallery/examples/studies/N207.py) | B | [论文](https://www.nature.com/articles/s41586-025-08928-w/figures/1) · [绘图代码包](https://github.com/imagepbl/planetary_boundaries) |
| [发展情景下的行星边界](../skills/figure-gallery/examples/studies/figures/N208.png) | [N208.py](../skills/figure-gallery/examples/studies/N208.py) | B | [论文](https://www.nature.com/articles/s41586-025-08928-w/figures/2) · [绘图代码包](https://github.com/imagepbl/planetary_boundaries) |
| [多条发展路径的边界对读](../skills/figure-gallery/examples/studies/figures/N209.png) | [N209.py](../skills/figure-gallery/examples/studies/N209.py) | B | [论文](https://www.nature.com/articles/s41586-025-08928-w/figures/3) · [绘图代码包](https://github.com/imagepbl/planetary_boundaries) |
| [地球系统基础模型的编码与解码](../skills/figure-gallery/examples/studies/figures/N210.png) | [N210.py](../skills/figure-gallery/examples/studies/N210.py) | B | [论文](https://www.nature.com/articles/s41586-025-09005-y/figures/1) |
| [预报空间误差与分层评分](../skills/figure-gallery/examples/studies/figures/N211.png) | [N211.py](../skills/figure-gallery/examples/studies/N211.py) | C | [论文](https://www.nature.com/articles/s41586-025-09005-y/figures/2) |
| [海洋预报与实况场的地图对读](../skills/figure-gallery/examples/studies/figures/N212.png) | [N212.py](../skills/figure-gallery/examples/studies/N212.py) | B | [论文](https://www.nature.com/articles/s41586-025-09005-y/figures/3) |
| [气旋预报技巧与实例轨迹](../skills/figure-gallery/examples/studies/figures/N213.png) | [N213.py](../skills/figure-gallery/examples/studies/N213.py) | B | [论文](https://www.nature.com/articles/s41586-025-09005-y/figures/4) |
| [天气基准评分与区域案例](../skills/figure-gallery/examples/studies/figures/N214.png) | [N214.py](../skills/figure-gallery/examples/studies/N214.py) | C | [论文](https://www.nature.com/articles/s41586-025-09005-y/figures/5) |
| [多样性调查点与样本构成](../skills/figure-gallery/examples/studies/figures/N215.png) | [N215.py](../skills/figure-gallery/examples/studies/N215.py) | B | [论文](https://www.nature.com/articles/s41586-025-08752-2/figures/1) · [分图脚本](https://github.com/fkeck/metabeta/blob/3e6e612eada21e694e93c88573e8bb05e9950d7c/R/PBL_plots.R#L3) |
| [人类活动对群落同质化的效应](../skills/figure-gallery/examples/studies/figures/N216.png) | [N216.py](../skills/figure-gallery/examples/studies/N216.py) | B | [论文](https://www.nature.com/articles/s41586-025-08752-2/figures/2) · [分图脚本](https://github.com/fkeck/metabeta/blob/3e6e612eada21e694e93c88573e8bb05e9950d7c/R/PBL_plots.R#L235) |
| [局部多样性变化的分层效应](../skills/figure-gallery/examples/studies/figures/N217.png) | [N217.py](../skills/figure-gallery/examples/studies/N217.py) | B | [论文](https://www.nature.com/articles/s41586-025-08752-2/figures/3) · [分图脚本](https://github.com/fkeck/metabeta/blob/3e6e612eada21e694e93c88573e8bb05e9950d7c/R/PBL_plots.R#L239) |
| [多样性关系与分组效应对照](../skills/figure-gallery/examples/studies/figures/N218.png) | [N218.py](../skills/figure-gallery/examples/studies/N218.py) | B | [论文](https://www.nature.com/articles/s41586-025-08752-2/figures/4) · [分图脚本](https://github.com/fkeck/metabeta/blob/3e6e612eada21e694e93c88573e8bb05e9950d7c/R/PBL_plots.R#L245) |
| [碳预算修正量的分项瀑布](../skills/figure-gallery/examples/studies/figures/N219.png) | [N219.py](../skills/figure-gallery/examples/studies/N219.py) | A | [论文](https://www.nature.com/articles/s41586-025-09802-5/figures/1) |
| [碳汇变化与累积影响](../skills/figure-gallery/examples/studies/figures/N220.png) | [N220.py](../skills/figure-gallery/examples/studies/N220.py) | B | [论文](https://www.nature.com/articles/s41586-025-09802-5/figures/2) |
| [全球碳收支的逐项平衡](../skills/figure-gallery/examples/studies/figures/N221.png) | [N221.py](../skills/figure-gallery/examples/studies/N221.py) | A | [论文](https://www.nature.com/articles/s41586-025-09802-5/figures/3) |
| [陆地碳通量归因的地图与周边小图](../skills/figure-gallery/examples/studies/figures/N222.png) | [N222.py](../skills/figure-gallery/examples/studies/N222.py) | B | [论文](https://www.nature.com/articles/s41586-025-09802-5/figures/4) |
| [极端气候情景的筛选过程](../skills/figure-gallery/examples/studies/figures/N223.png) | [N223.py](../skills/figure-gallery/examples/studies/N223.py) | C | [论文](https://www.nature.com/articles/s41586-026-10237-9/figures/1) |
| [极端降水情景的尾部比较](../skills/figure-gallery/examples/studies/figures/N224.png) | [N224.py](../skills/figure-gallery/examples/studies/N224.py) | B | [论文](https://www.nature.com/articles/s41586-026-10237-9/figures/2) · [绘图代码包](https://github.com/emanueleBevH2O/Code-for-Bevacqua-et-al-2026/blob/20ac9e729cea9460d9aad09c76121891a1df3b59/bbb_unifiedFinalCodeForMultipleSectors/analysis_multipleSectors_014.5_v2.R#L3320) |
| [极端干旱的区域上下界](../skills/figure-gallery/examples/studies/figures/N225.png) | [N225.py](../skills/figure-gallery/examples/studies/N225.py) | B | [论文](https://www.nature.com/articles/s41586-026-10237-9/figures/3) · [绘图代码包](https://github.com/emanueleBevH2O/Code-for-Bevacqua-et-al-2026/blob/20ac9e729cea9460d9aad09c76121891a1df3b59/bbb_unifiedFinalCodeForMultipleSectors/analysis_multipleSectors_014.5_v2.R#L3320) |
| [火险天气与极端情景分位](../skills/figure-gallery/examples/studies/figures/N226.png) | [N226.py](../skills/figure-gallery/examples/studies/N226.py) | B | [论文](https://www.nature.com/articles/s41586-026-10237-9/figures/4) · [绘图代码包](https://github.com/emanueleBevH2O/Code-for-Bevacqua-et-al-2026/blob/20ac9e729cea9460d9aad09c76121891a1df3b59/bbb_unifiedFinalCodeForMultipleSectors/analysis_multipleSectors_014.5_v2.R#L3320) |
| [全球土地系统制图框架](../skills/figure-gallery/examples/studies/figures/N227.png) | [N227.py](../skills/figure-gallery/examples/studies/N227.py) | C | [论文](https://www.nature.com/articles/s41597-025-04991-0/figures/1) |
| [土地用途的分类层次](../skills/figure-gallery/examples/studies/figures/N228.png) | [N228.py](../skills/figure-gallery/examples/studies/N228.py) | A | [论文](https://www.nature.com/articles/s41597-025-04991-0/figures/2) |
| [土地覆盖与利用方式的多对多映射](../skills/figure-gallery/examples/studies/figures/N229.png) | [N229.py](../skills/figure-gallery/examples/studies/N229.py) | B | [论文](https://www.nature.com/articles/s41597-025-04991-0/figures/4) |
| [全球三角洲沉降的定位气泡](../skills/figure-gallery/examples/studies/figures/N230.png) | [N230.py](../skills/figure-gallery/examples/studies/N230.py) | B | [论文](https://www.nature.com/articles/s41586-025-09928-6/figures/1) |
| [三角洲沉降强度与局部影像](../skills/figure-gallery/examples/studies/figures/N231.png) | [N231.py](../skills/figure-gallery/examples/studies/N231.py) | B | [论文](https://www.nature.com/articles/s41586-025-09928-6/figures/2) |
| [沉降驱动的气泡与三元图](../skills/figure-gallery/examples/studies/figures/N232.png) | [N232.py](../skills/figure-gallery/examples/studies/N232.py) | B | [论文](https://www.nature.com/articles/s41586-025-09928-6/figures/3) |
| [沉降相对贡献的双向排序](../skills/figure-gallery/examples/studies/figures/N233.png) | [N233.py](../skills/figure-gallery/examples/studies/N233.py) | B | [论文](https://www.nature.com/articles/s41586-025-09928-6/figures/4) |
| [相对海平面变化与适应能力](../skills/figure-gallery/examples/studies/figures/N234.png) | [N234.py](../skills/figure-gallery/examples/studies/N234.py) | C | [论文](https://www.nature.com/articles/s41586-025-09928-6/figures/5) |
| [社会缺口与生态超限的双向环](../skills/figure-gallery/examples/studies/figures/N235.png) | [N235.py](../skills/figure-gallery/examples/studies/N235.py) | B | [论文](https://www.nature.com/articles/s41586-025-09385-1/figures/1) |
| [社会与生态指标的双向偏差](../skills/figure-gallery/examples/studies/figures/N236.png) | [N236.py](../skills/figure-gallery/examples/studies/N236.py) | B | [论文](https://www.nature.com/articles/s41586-025-09385-1/figures/2) · [分图脚本](https://github.com/a-fanning/doughnut-v3/blob/bfc78f5230a85dfee4c874f8d48ea154bff3dbc7/Analysis-Final/scripts/7_baguette.R) |
| [不同群体的社会生态边界](../skills/figure-gallery/examples/studies/figures/N237.png) | [N237.py](../skills/figure-gallery/examples/studies/N237.py) | B | [论文](https://www.nature.com/articles/s41586-025-09385-1/figures/3) |
| [社会短缺与生态超限的分面比较](../skills/figure-gallery/examples/studies/figures/N238.png) | [N238.py](../skills/figure-gallery/examples/studies/N238.py) | B | [论文](https://www.nature.com/articles/s41586-025-09385-1/figures/4) · [分图脚本](https://github.com/a-fanning/doughnut-v3/blob/bfc78f5230a85dfee4c874f8d48ea154bff3dbc7/Analysis-Final/scripts/11_grpMultiPanel.R) |
| [城市研究数据库的规模与结构](../skills/figure-gallery/examples/studies/figures/N239.png) | [N239.py](../skills/figure-gallery/examples/studies/N239.py) | B | [论文](https://www.nature.com/articles/s44284-025-00260-8/figures/1) |
| [研究地点覆盖与区域偏差](../skills/figure-gallery/examples/studies/figures/N240.png) | [N240.py](../skills/figure-gallery/examples/studies/N240.py) | B | [论文](https://www.nature.com/articles/s44284-025-00260-8/figures/2) |

| 图名与预览 | 源码 | 等级 | 来源 |
| --- | --- | --- | --- |
| [主题规模的正负偏差排序](../skills/figure-gallery/examples/studies/figures/N241.png) | [N241.py](../skills/figure-gallery/examples/studies/N241.py) | B | [论文](https://www.nature.com/articles/s44284-025-00260-8/figures/3) |
| [城市研究引用来源的占比](../skills/figure-gallery/examples/studies/figures/N242.png) | [N242.py](../skills/figure-gallery/examples/studies/N242.py) | B | [论文](https://www.nature.com/articles/s44284-025-00260-8/figures/4) |
| [研究覆盖与基准线对照](../skills/figure-gallery/examples/studies/figures/N243.png) | [N243.py](../skills/figure-gallery/examples/studies/N243.py) | C | [论文](https://www.nature.com/articles/s44284-025-00260-8/figures/5) |
| [英国低碳技术的地方特征](../skills/figure-gallery/examples/studies/figures/N244.png) | [N244.py](../skills/figure-gallery/examples/studies/N244.py) | B | [论文](https://www.nature.com/articles/s41560-024-01542-6/figures/1) |
| [地方能源成本的双路径计算](../skills/figure-gallery/examples/studies/figures/N245.png) | [N245.py](../skills/figure-gallery/examples/studies/N245.py) | C | [论文](https://www.nature.com/articles/s41560-024-01542-6/figures/2) |
| [区域成本分布与局部差异](../skills/figure-gallery/examples/studies/figures/N246.png) | [N246.py](../skills/figure-gallery/examples/studies/N246.py) | C | [论文](https://www.nature.com/articles/s41560-024-01542-6/figures/3) · [绘图代码包](https://github.com/sheridanfew/UKLCTD/blob/1812a49607dc51fca72ed1e394835d2e7a7370bf/Plot_violins_and_distribution.R) |
| [城乡差异与技术组合的交互](../skills/figure-gallery/examples/studies/figures/N247.png) | [N247.py](../skills/figure-gallery/examples/studies/N247.py) | B | [论文](https://www.nature.com/articles/s41560-024-01542-6/figures/4) |
| [局部节约潜力与位置放大](../skills/figure-gallery/examples/studies/figures/N248.png) | [N248.py](../skills/figure-gallery/examples/studies/N248.py) | C | [论文](https://www.nature.com/articles/s41560-024-01542-6/figures/5) |
| [区域电网的节点容量与负荷时序](../skills/figure-gallery/examples/studies/figures/N249.png) | [N249.py](../skills/figure-gallery/examples/studies/N249.py) | C | [论文](https://www.nature.com/articles/s41467-024-53274-6/figures/1) · [分图脚本](https://github.com/REAM-lab/switch/blob/97db8b734916fdbd0bfe10a6d2ff99940554d818/papers/Martin_Staadecker_et_al_2022/figure-1-baseline.ipynb) |
| [储能需求的四因素敏感性](../skills/figure-gallery/examples/studies/figures/N250.png) | [N250.py](../skills/figure-gallery/examples/studies/N250.py) | C | [论文](https://www.nature.com/articles/s41467-024-53274-6/figures/2) · [分图脚本](https://github.com/REAM-lab/switch/blob/97db8b734916fdbd0bfe10a6d2ff99940554d818/papers/Martin_Staadecker_et_al_2022/figure-2-analysis-of-4-factors.ipynb) |
| [不同发电结构下的电网布局](../skills/figure-gallery/examples/studies/figures/N251.png) | [N251.py](../skills/figure-gallery/examples/studies/N251.py) | B | [论文](https://www.nature.com/articles/s41467-024-53274-6/figures/3) · [分图脚本](https://github.com/REAM-lab/switch/blob/97db8b734916fdbd0bfe10a6d2ff99940554d818/papers/Martin_Staadecker_et_al_2022/figure-3-wind-vs-solar.py) |
| [输电约束放宽前后的地区差异](../skills/figure-gallery/examples/studies/figures/N252.png) | [N252.py](../skills/figure-gallery/examples/studies/N252.py) | B | [论文](https://www.nature.com/articles/s41467-024-53274-6/figures/4) · [分图脚本](https://github.com/REAM-lab/switch/blob/97db8b734916fdbd0bfe10a6d2ff99940554d818/papers/Martin_Staadecker_et_al_2022/figure-4-baseline-vs-unlimited-tx.py) |
| [长时储能的参数响应](../skills/figure-gallery/examples/studies/figures/N253.png) | [N253.py](../skills/figure-gallery/examples/studies/N253.py) | C | [论文](https://www.nature.com/articles/s41467-024-53274-6/figures/5) · [分图脚本](https://github.com/REAM-lab/switch/blob/97db8b734916fdbd0bfe10a6d2ff99940554d818/papers/Martin_Staadecker_et_al_2022/figure-5-impact-of-ldes-on-grid.py) |
| [风光资源选址与装机优化](../skills/figure-gallery/examples/studies/figures/N254.png) | [N254.py](../skills/figure-gallery/examples/studies/N254.py) | C | [论文](https://www.nature.com/articles/s41586-023-06180-8/figures/1) |
| [减排成本的分布与边际排序](../skills/figure-gallery/examples/studies/figures/N255.png) | [N255.py](../skills/figure-gallery/examples/studies/N255.py) | B | [论文](https://www.nature.com/articles/s41586-023-06180-8/figures/2) |
| [碳中和路径与系统成本](../skills/figure-gallery/examples/studies/figures/N256.png) | [N256.py](../skills/figure-gallery/examples/studies/N256.py) | C | [论文](https://www.nature.com/articles/s41586-023-06180-8/figures/3) |
| [区域能源流向与协同收益](../skills/figure-gallery/examples/studies/figures/N257.png) | [N257.py](../skills/figure-gallery/examples/studies/N257.py) | B | [论文](https://www.nature.com/articles/s41586-023-06180-8/figures/4) |
| [电力供给低谷与储能调节](../skills/figure-gallery/examples/studies/figures/N258.png) | [N258.py](../skills/figure-gallery/examples/studies/N258.py) | B | [论文](https://www.nature.com/articles/s41467-026-72681-5/figures/1) |
| [极端低谷与储能规模关联](../skills/figure-gallery/examples/studies/figures/N259.png) | [N259.py](../skills/figure-gallery/examples/studies/N259.py) | B | [论文](https://www.nature.com/articles/s41467-026-72681-5/figures/2) |
| [跨地区用电需求季节性](../skills/figure-gallery/examples/studies/figures/N260.png) | [N260.py](../skills/figure-gallery/examples/studies/N260.py) | A | [论文](https://www.nature.com/articles/s41467-026-72681-5/figures/3) |
| [最低成本储能规模的箱线比较](../skills/figure-gallery/examples/studies/figures/N261.png) | [N261.py](../skills/figure-gallery/examples/studies/N261.py) | A | [论文](https://www.nature.com/articles/s41467-026-72681-5/figures/4) |
| [住宅电费与可负担性的空间格局](../skills/figure-gallery/examples/studies/figures/N262.png) | [N262.py](../skills/figure-gallery/examples/studies/N262.py) | B | [论文](https://www.nature.com/articles/s41467-026-75104-7/figures/1) |
| [各国电价的分组小倍图](../skills/figure-gallery/examples/studies/figures/N263.png) | [N263.py](../skills/figure-gallery/examples/studies/N263.py) | C | [论文](https://www.nature.com/articles/s41467-026-75104-7/figures/2) |
| [收入门槛与分层用电负担](../skills/figure-gallery/examples/studies/figures/N264.png) | [N264.py](../skills/figure-gallery/examples/studies/N264.py) | B | [论文](https://www.nature.com/articles/s41467-026-75104-7/figures/3) |
| [理论用电能力与实际用电分层](../skills/figure-gallery/examples/studies/figures/N265.png) | [N265.py](../skills/figure-gallery/examples/studies/N265.py) | B | [论文](https://www.nature.com/articles/s41467-026-75104-7/figures/4) |
| [电力企业财务与住户负担](../skills/figure-gallery/examples/studies/figures/N266.png) | [N266.py](../skills/figure-gallery/examples/studies/N266.py) | C | [论文](https://www.nature.com/articles/s41467-026-75104-7/figures/5) |
| [三维多目标最优解集](../skills/figure-gallery/examples/studies/figures/N267.png) | [N267.py](../skills/figure-gallery/examples/studies/N267.py) | C | [论文](https://www.nature.com/articles/s41598-026-81911-1/figures/5) |
| [电力传输的全周期成本曲线](../skills/figure-gallery/examples/studies/figures/N268.png) | [N268.py](../skills/figure-gallery/examples/studies/N268.py) | B | [论文](https://www.nature.com/articles/s41467-026-71221-5/figures/1) |
| [三种隧道内场强的截面对比](../skills/figure-gallery/examples/studies/figures/N269.png) | [N269.py](../skills/figure-gallery/examples/studies/N269.py) | B | [论文](https://www.nature.com/articles/s41467-026-71221-5/figures/2) |
| [导体排布与响应曲面](../skills/figure-gallery/examples/studies/figures/N270.png) | [N270.py](../skills/figure-gallery/examples/studies/N270.py) | B | [论文](https://www.nature.com/articles/s41467-026-71221-5/figures/3) |
| [隧道通风与热场剖面](../skills/figure-gallery/examples/studies/figures/N271.png) | [N271.py](../skills/figure-gallery/examples/studies/N271.py) | C | [论文](https://www.nature.com/articles/s41467-026-71221-5/figures/4) |
| [分区能源情景的多指标差异](../skills/figure-gallery/examples/studies/figures/N272.png) | [N272.py](../skills/figure-gallery/examples/studies/N272.py) | C | [论文](https://www.nature.com/articles/s41467-026-73522-1/figures/2) · [分图脚本](https://github.com/NatasjaF/Cost_of_capital/blob/d59b0ca1ab5e2293132f5882fb62aa3018040402/figure_code/Figure_2.R) |
| [区域能源变化的正负堆叠](../skills/figure-gallery/examples/studies/figures/N273.png) | [N273.py](../skills/figure-gallery/examples/studies/N273.py) | C | [论文](https://www.nature.com/articles/s41467-026-73522-1/figures/3) · [分图脚本](https://github.com/NatasjaF/Cost_of_capital/blob/d59b0ca1ab5e2293132f5882fb62aa3018040402/figure_code/Figure_3.R) |
| [区域脱碳模型与地理分区](../skills/figure-gallery/examples/studies/figures/N274.png) | [N274.py](../skills/figure-gallery/examples/studies/N274.py) | C | [论文](https://www.nature.com/articles/s41467-026-73522-1/figures/5) · [分图脚本](https://github.com/NatasjaF/Cost_of_capital/blob/d59b0ca1ab5e2293132f5882fb62aa3018040402/figure_code/Figure_5b.R) |
| [两类电池的内部机理对照](../skills/figure-gallery/examples/studies/figures/N275.png) | [N275.py](../skills/figure-gallery/examples/studies/N275.py) | B | [论文](https://www.nature.com/articles/s41467-026-74015-x/figures/1) |
| [电池结构与性能的跨尺度验证](../skills/figure-gallery/examples/studies/figures/N276.png) | [N276.py](../skills/figure-gallery/examples/studies/N276.py) | C | [论文](https://www.nature.com/articles/s41467-026-74015-x/figures/2) |
| [溶剂化结构的二维信号与谱线](../skills/figure-gallery/examples/studies/figures/N277.png) | [N277.py](../skills/figure-gallery/examples/studies/N277.py) | B | [论文](https://www.nature.com/articles/s41467-026-74015-x/figures/4) |
| [次季节预报的计算步骤](../skills/figure-gallery/examples/studies/figures/N278.png) | [N278.py](../skills/figure-gallery/examples/studies/N278.py) | B | [论文](https://www.nature.com/articles/s41586-026-11126-x/figures/1) |
| [全球预报技巧的空间小倍图](../skills/figure-gallery/examples/studies/figures/N279.png) | [N279.py](../skills/figure-gallery/examples/studies/N279.py) | B | [论文](https://www.nature.com/articles/s41586-026-11126-x/figures/2) |
| [预测时效的分组技能评分](../skills/figure-gallery/examples/studies/figures/N280.png) | [N280.py](../skills/figure-gallery/examples/studies/N280.py) | B | [论文](https://www.nature.com/articles/s41586-026-11126-x/figures/3) |
| [全球气溶胶预测的模型架构](../skills/figure-gallery/examples/studies/figures/N281.png) | [N281.py](../skills/figure-gallery/examples/studies/N281.py) | C | [论文](https://www.nature.com/articles/s41586-026-10234-y/figures/1) |
| [气溶胶模型的误差曲线与地图](../skills/figure-gallery/examples/studies/figures/N282.png) | [N282.py](../skills/figure-gallery/examples/studies/N282.py) | B | [论文](https://www.nature.com/articles/s41586-026-10234-y/figures/2) |
| [气溶胶多组分误差热图](../skills/figure-gallery/examples/studies/figures/N283.png) | [N283.py](../skills/figure-gallery/examples/studies/N283.py) | C | [论文](https://www.nature.com/articles/s41586-026-10234-y/figures/3) |
| [空间预测案例的六行对读](../skills/figure-gallery/examples/studies/figures/N284.png) | [N284.py](../skills/figure-gallery/examples/studies/N284.py) | B | [论文](https://www.nature.com/articles/s41586-026-10234-y/figures/4) |
| [集中调度与分布式协作](../skills/figure-gallery/examples/studies/figures/N285.png) | [N285.py](../skills/figure-gallery/examples/studies/N285.py) | C | [论文](https://www.nature.com/articles/s41467-025-59231-1/figures/2) |
| [碳封存场地与地下结构](../skills/figure-gallery/examples/studies/figures/N286.png) | [N286.py](../skills/figure-gallery/examples/studies/N286.py) | C | [论文](https://www.nature.com/articles/s41586-026-10130-5/figures/1) |
| [残缺铭文的修复任务](../skills/figure-gallery/examples/studies/figures/N287.png) | [N287.py](../skills/figure-gallery/examples/studies/N287.py) | D | [论文](https://www.nature.com/articles/s41586-022-04448-z/figures/1) |
| [同一组出行记录的两种方向性](../skills/figure-gallery/examples/studies/figures/N288.png) | [N288.py](../skills/figure-gallery/examples/studies/N288.py) | C | [论文](https://www.nature.com/articles/s41467-024-48909-7/figures/1) |
| [城市路网中的三种路线形态](../skills/figure-gallery/examples/studies/figures/N289.png) | [N289.py](../skills/figure-gallery/examples/studies/N289.py) | B | [论文](https://www.nature.com/articles/s41467-017-02374-7/figures/1) |
| [导航干预前后的路径选择](../skills/figure-gallery/examples/studies/figures/N290.png) | [N290.py](../skills/figure-gallery/examples/studies/N290.py) | C | [论文](https://www.nature.com/articles/s44284-026-00443-x/figures/1) |
| [北极观测与地方知识的互补](../skills/figure-gallery/examples/studies/figures/N291.png) | [N291.py](../skills/figure-gallery/examples/studies/N291.py) | B | [论文](https://www.nature.com/articles/s43247-026-03899-w/figures/1) |
| [沙滩防洪作用的沿岸剖面](../skills/figure-gallery/examples/studies/figures/N292.png) | [N292.py](../skills/figure-gallery/examples/studies/N292.py) | D | [论文](https://www.nature.com/articles/s41467-023-39168-z/figures/1) |
| [三角洲应对洪水的六种方案](../skills/figure-gallery/examples/studies/figures/N293.png) | [N293.py](../skills/figure-gallery/examples/studies/N293.py) | B | [论文](https://www.nature.com/articles/s41467-026-69517-7/figures/1) |
| [海岸越浪与低地暴露](../skills/figure-gallery/examples/studies/figures/N294.png) | [N294.py](../skills/figure-gallery/examples/studies/N294.py) | C | [论文](https://www.nature.com/articles/s41467-021-24008-9/figures/1) |
| [从山地到河口的盐分来源](../skills/figure-gallery/examples/studies/figures/N295.png) | [N295.py](../skills/figure-gallery/examples/studies/N295.py) | C | [论文](https://www.nature.com/articles/s41467-021-24281-8/figures/1) · [绘图代码包](https://zenodo.org/records/4704824) |
| [机器人操作任务与物品归位](../skills/figure-gallery/examples/studies/figures/N296.png) | [N296.py](../skills/figure-gallery/examples/studies/N296.py) | D | [论文](https://www.nature.com/articles/s42256-023-00709-2/figures/1) |
| [人机竞速的场地与赛道](../skills/figure-gallery/examples/studies/figures/N297.png) | [N297.py](../skills/figure-gallery/examples/studies/N297.py) | D | [论文](https://www.nature.com/articles/s41586-023-06419-4/figures/1) |
| [增强现实设备的使用情境](../skills/figure-gallery/examples/studies/figures/N298.png) | [N298.py](../skills/figure-gallery/examples/studies/N298.py) | C | [论文](https://www.nature.com/articles/s41467-022-31893-1/figures/1) |
| [城市适应气候变化的生活场景](../skills/figure-gallery/examples/studies/figures/N299.png) | [N299.py](../skills/figure-gallery/examples/studies/N299.py) | C | [论文](https://www.nature.com/articles/s44284-025-00354-3/figures/2) |
| [微塑料从日常消费到资源回收](../skills/figure-gallery/examples/studies/figures/N300.png) | [N300.py](../skills/figure-gallery/examples/studies/N300.py) | C | [论文](https://www.nature.com/articles/s41467-024-53055-1/figures/1) |

| 图名与预览 | 源码 | 等级 | 来源 |
| --- | --- | --- | --- |
| [从塑料产品到城市再利用](../skills/figure-gallery/examples/studies/figures/N301.png) | [N301.py](../skills/figure-gallery/examples/studies/N301.py) | B | [论文](https://www.nature.com/articles/s41467-026-70325-2/figures/1) |
| [人驾与自动驾驶的混合车队](../skills/figure-gallery/examples/studies/figures/N302.png) | [N302.py](../skills/figure-gallery/examples/studies/N302.py) | B | [论文](https://www.nature.com/articles/s41467-025-62597-x/figures/1) |
| [两种土地利用下的流域水量平衡](../skills/figure-gallery/examples/studies/figures/N303.png) | [N303.py](../skills/figure-gallery/examples/studies/N303.py) | B | [论文](https://www.nature.com/articles/s43247-024-01891-w/figures/1) |
| [铅暴露的来源与人群影响](../skills/figure-gallery/examples/studies/figures/N304.png) | [N304.py](../skills/figure-gallery/examples/studies/N304.py) | C | [论文](https://www.nature.com/articles/s43247-025-02735-x/figures/1) |
| [红树林消浪的岸带分区](../skills/figure-gallery/examples/studies/figures/N305.png) | [N305.py](../skills/figure-gallery/examples/studies/N305.py) | B | [论文](https://www.nature.com/articles/s43247-025-02178-4/figures/1) |
| [盐沼消浪的实地尺度与模拟场地](../skills/figure-gallery/examples/studies/figures/N306.png) | [N306.py](../skills/figure-gallery/examples/studies/N306.py) | C | [论文](https://www.nature.com/articles/s41586-026-11145-8/figures/1) |
| [动作采集与触觉回传](../skills/figure-gallery/examples/studies/figures/N307.png) | [N307.py](../skills/figure-gallery/examples/studies/N307.py) | C | [论文](https://www.nature.com/articles/s41467-025-63644-3/figures/1) |
| [出行辅助设备的真实使用者](../skills/figure-gallery/examples/studies/figures/N308.png) | [N308.py](../skills/figure-gallery/examples/studies/N308.py) | B | [论文](https://www.nature.com/articles/s41467-025-67126-4/figures/1) |
| [步态采集的穿戴位置](../skills/figure-gallery/examples/studies/figures/N309.png) | [N309.py](../skills/figure-gallery/examples/studies/N309.py) | C | [论文](https://www.nature.com/articles/s41467-020-19424-2/figures/1) |
| [城市出行与电网调峰](../skills/figure-gallery/examples/studies/figures/N310.png) | [N310.py](../skills/figure-gallery/examples/studies/N310.py) | C | [论文](https://www.nature.com/articles/s41467-025-65073-8/figures/1) |
| [旁观者与参与者的信任博弈](../skills/figure-gallery/examples/studies/figures/N311.png) | [N311.py](../skills/figure-gallery/examples/studies/N311.py) | B | [论文](https://www.nature.com/articles/s41467-023-38592-5/figures/1) |
| [邻域半径与社区资源共享](../skills/figure-gallery/examples/studies/figures/N312.png) | [N312.py](../skills/figure-gallery/examples/studies/N312.py) | C | [论文](https://www.nature.com/articles/s41467-019-08935-2/figures/1) |
| [海葵式感光软体结构](../skills/figure-gallery/examples/studies/figures/N313.png) | [N313.py](../skills/figure-gallery/examples/studies/N313.py) | C | [论文](https://www.nature.com/articles/s41467-026-69611-w/figures/1) |
| [耦合谐振器中的信号传递](../skills/figure-gallery/examples/studies/figures/N314.png) | [N314.py](../skills/figure-gallery/examples/studies/N314.py) | B | [论文](https://www.nature.com/articles/s41377-024-01577-0/figures/1) |
| [吸附材料的状态变化](../skills/figure-gallery/examples/studies/figures/N315.png) | [N315.py](../skills/figure-gallery/examples/studies/N315.py) | C | [论文](https://www.nature.com/articles/s41586-024-07449-2/figures/1) |
| [太阳能驱动的分区转换](../skills/figure-gallery/examples/studies/figures/N316.png) | [N316.py](../skills/figure-gallery/examples/studies/N316.py) | C | [论文](https://www.nature.com/articles/s41467-025-56314-x/figures/1) |
| [双层薄膜的自组装](../skills/figure-gallery/examples/studies/figures/N317.png) | [N317.py](../skills/figure-gallery/examples/studies/N317.py) | C | [论文](https://www.nature.com/articles/s41586-024-07481-2/figures/1) |
| [光热分离的腔体与传递过程](../skills/figure-gallery/examples/studies/figures/N318.png) | [N318.py](../skills/figure-gallery/examples/studies/N318.py) | C | [论文](https://www.nature.com/articles/s44221-026-00700-2/figures/1) |
| [集光装置与能量传输回路](../skills/figure-gallery/examples/studies/figures/N319.png) | [N319.py](../skills/figure-gallery/examples/studies/N319.py) | C | [论文](https://www.nature.com/articles/s41560-023-01247-2/figures/1) |
| [太阳能结晶器的内部光路](../skills/figure-gallery/examples/studies/figures/N320.png) | [N320.py](../skills/figure-gallery/examples/studies/N320.py) | C | [论文](https://www.nature.com/articles/s41467-021-21124-4/figures/1) |
| [盐晶累积的阶段演化](../skills/figure-gallery/examples/studies/figures/N321.png) | [N321.py](../skills/figure-gallery/examples/studies/N321.py) | B | [论文](https://www.nature.com/articles/s41467-021-21124-4/figures/5) |
| [生态系统形成的多重驱动](../skills/figure-gallery/examples/studies/figures/N322.png) | [N322.py](../skills/figure-gallery/examples/studies/N322.py) | B | [论文](https://www.nature.com/articles/s41586-022-05318-4/figures/1) |
| [双部门经济与气候反馈](../skills/figure-gallery/examples/studies/figures/N323.png) | [N323.py](../skills/figure-gallery/examples/studies/N323.py) | B | [论文](https://www.nature.com/articles/s43247-023-01109-5/figures/1) |
| [章鱼触腕与分布式感知](../skills/figure-gallery/examples/studies/figures/N324.png) | [N324.py](../skills/figure-gallery/examples/studies/N324.py) | C | [论文](https://www.nature.com/articles/s42256-026-01230-y/figures/1) |
| [芯片元件的三种空间布置](../skills/figure-gallery/examples/studies/figures/N325.png) | [N325.py](../skills/figure-gallery/examples/studies/N325.py) | B | [论文](https://www.nature.com/articles/s41467-026-77493-1/figures/1) |
| [多层光子结构中的传播路径](../skills/figure-gallery/examples/studies/figures/N326.png) | [N326.py](../skills/figure-gallery/examples/studies/N326.py) | C | [论文](https://www.nature.com/articles/s41467-026-72316-9/figures/1) |
| [仿生相机的畸变校正](../skills/figure-gallery/examples/studies/figures/N327.png) | [N327.py](../skills/figure-gallery/examples/studies/N327.py) | C | [论文](https://www.nature.com/articles/s41467-024-50271-7/figures/1) |
| [光伏组件的昼夜散热](../skills/figure-gallery/examples/studies/figures/N328.png) | [N328.py](../skills/figure-gallery/examples/studies/N328.py) | B | [论文](https://www.nature.com/articles/s41467-023-38081-9/figures/1) |
| [热驱动制冷的机械联动](../skills/figure-gallery/examples/studies/figures/N329.png) | [N329.py](../skills/figure-gallery/examples/studies/N329.py) | C | [论文](https://www.nature.com/articles/s41560-026-02122-6/figures/1) |
| [空气取水与滴灌的衔接](../skills/figure-gallery/examples/studies/figures/N330.png) | [N330.py](../skills/figure-gallery/examples/studies/N330.py) | B | [论文](https://www.nature.com/articles/s41467-024-50715-0/figures/1) |
| [直接照射与聚光传热](../skills/figure-gallery/examples/studies/figures/N331.png) | [N331.py](../skills/figure-gallery/examples/studies/N331.py) | B | [论文](https://www.nature.com/articles/s41467-023-39190-1/figures/1) |
| [地下扰动的五种作用机制](../skills/figure-gallery/examples/studies/figures/N332.png) | [N332.py](../skills/figure-gallery/examples/studies/N332.py) | B | [论文](https://www.nature.com/articles/s41467-022-30903-6/figures/1) |
| [文化因素与土地利用反馈](../skills/figure-gallery/examples/studies/figures/N333.png) | [N333.py](../skills/figure-gallery/examples/studies/N333.py) | B | [论文](https://www.nature.com/articles/s41893-024-01381-z/figures/1) |
| [海洋物质循环与仿生电池](../skills/figure-gallery/examples/studies/figures/N334.png) | [N334.py](../skills/figure-gallery/examples/studies/N334.py) | B | [论文](https://www.nature.com/articles/s41467-022-33358-x/figures/1) |
| [微塑料捕集装置的运动循环](../skills/figure-gallery/examples/studies/figures/N335.png) | [N335.py](../skills/figure-gallery/examples/studies/N335.py) | C | [论文](https://www.nature.com/articles/s41467-025-61899-4/figures/1) |
| [陆海之间的氮氧化物循环](../skills/figure-gallery/examples/studies/figures/N336.png) | [N336.py](../skills/figure-gallery/examples/studies/N336.py) | B | [论文](https://www.nature.com/articles/s41467-023-43866-z/figures/1) |
| [两个历史时期的大气环流](../skills/figure-gallery/examples/studies/figures/N337.png) | [N337.py](../skills/figure-gallery/examples/studies/N337.py) | C | [论文](https://www.nature.com/articles/s41467-020-19021-3/figures/1) |
| [植物获取氮的多条路径](../skills/figure-gallery/examples/studies/figures/N338.png) | [N338.py](../skills/figure-gallery/examples/studies/N338.py) | B | [论文](https://www.nature.com/articles/s41467-026-75889-7/figures/2) |
| [发声辅助贴片的感知机制](../skills/figure-gallery/examples/studies/figures/N339.png) | [N339.py](../skills/figure-gallery/examples/studies/N339.py) | C | [论文](https://www.nature.com/articles/s41467-024-45915-7/figures/1) |
| [北极食物网与多重压力](../skills/figure-gallery/examples/studies/figures/N340.png) | [N340.py](../skills/figure-gallery/examples/studies/N340.py) | C | [论文](https://www.nature.com/articles/s41467-020-19899-z/figures/1) |
| [关联博弈与独立博弈](../skills/figure-gallery/examples/studies/figures/N341.png) | [N341.py](../skills/figure-gallery/examples/studies/N341.py) | B | [论文](https://www.nature.com/articles/s41467-020-17730-3/figures/1) |
| [自动化实验室的决策闭环](../skills/figure-gallery/examples/studies/figures/N342.png) | [N342.py](../skills/figure-gallery/examples/studies/N342.py) | B | [论文](https://www.nature.com/articles/s41467-025-59231-1/figures/1) |
| [论文到交互式助手的转换流程](../skills/figure-gallery/examples/studies/figures/N343.png) | [N343.py](../skills/figure-gallery/examples/studies/N343.py) | C | [论文](https://www.nature.com/articles/s41586-026-11044-y/figures/1) |
| [世界模型的训练与想象轨迹](../skills/figure-gallery/examples/studies/figures/N344.png) | [N344.py](../skills/figure-gallery/examples/studies/N344.py) | C | [论文](https://www.nature.com/articles/s41586-025-08744-2/figures/1) |
| [候选生成与评分反馈闭环](../skills/figure-gallery/examples/studies/figures/N345.png) | [N345.py](../skills/figure-gallery/examples/studies/N345.py) | B | [论文](https://www.nature.com/articles/s41586-023-06924-6/figures/1) |
| [语音与文本的多入口翻译流程](../skills/figure-gallery/examples/studies/figures/N346.png) | [N346.py](../skills/figure-gallery/examples/studies/N346.py) | C | [论文](https://www.nature.com/articles/s41586-024-08359-z/figures/1) |
| [语义分组与不确定性评估](../skills/figure-gallery/examples/studies/figures/N347.png) | [N347.py](../skills/figure-gallery/examples/studies/N347.py) | C | [论文](https://www.nature.com/articles/s41586-024-07421-0/figures/1) |
| [文献检索与回答评估框架](../skills/figure-gallery/examples/studies/figures/N348.png) | [N348.py](../skills/figure-gallery/examples/studies/N348.py) | C | [论文](https://www.nature.com/articles/s41586-025-10072-4/figures/1) |
| [自动化材料实验的计算与执行](../skills/figure-gallery/examples/studies/figures/N349.png) | [N349.py](../skills/figure-gallery/examples/studies/N349.py) | C | [论文](https://www.nature.com/articles/s41586-023-06734-w/figures/1) |
| [海洋碳氧循环的分层收支](../skills/figure-gallery/examples/studies/figures/N350.png) | [N350.py](../skills/figure-gallery/examples/studies/N350.py) | B | [论文](https://www.nature.com/articles/s41586-023-06772-4/figures/1) |
| [古文字修复的多任务网络](../skills/figure-gallery/examples/studies/figures/N351.png) | [N351.py](../skills/figure-gallery/examples/studies/N351.py) | B | [论文](https://www.nature.com/articles/s41586-022-04448-z/figures/2) |
| [城市腹地的空间划分步骤](../skills/figure-gallery/examples/studies/figures/N352.png) | [N352.py](../skills/figure-gallery/examples/studies/N352.py) | C | [论文](https://www.nature.com/articles/s44284-024-00083-z/figures/3) |
| [两类电动汽车的灵活性评估](../skills/figure-gallery/examples/studies/figures/N353.png) | [N353.py](../skills/figure-gallery/examples/studies/N353.py) | B | [论文](https://www.nature.com/articles/s41467-023-43884-x/figures/1) |
| [退役电池的梯次利用与循环](../skills/figure-gallery/examples/studies/figures/N354.png) | [N354.py](../skills/figure-gallery/examples/studies/N354.py) | C | [论文](https://www.nature.com/articles/s41467-024-49868-9/figures/1) |
| [图像降采样与模型评估](../skills/figure-gallery/examples/studies/figures/N355.png) | [N355.py](../skills/figure-gallery/examples/studies/N355.py) | C | [论文](https://www.nature.com/articles/s41467-024-45105-5/figures/1) |
| [机器人分层决策架构](../skills/figure-gallery/examples/studies/figures/N356.png) | [N356.py](../skills/figure-gallery/examples/studies/N356.py) | C | [论文](https://www.nature.com/articles/s42256-023-00709-2/figures/4) |
| [云端控制与混合车队](../skills/figure-gallery/examples/studies/figures/N357.png) | [N357.py](../skills/figure-gallery/examples/studies/N357.py) | B | [论文](https://www.nature.com/articles/s41467-025-62597-x/figures/2) |
| [结构设计到成品的图解步骤](../skills/figure-gallery/examples/studies/figures/N358.png) | [N358.py](../skills/figure-gallery/examples/studies/N358.py) | B | [论文](https://www.nature.com/articles/s41467-026-75175-6/figures/2) |
| [交互建模的分步操作矩阵](../skills/figure-gallery/examples/studies/figures/N359.png) | [N359.py](../skills/figure-gallery/examples/studies/N359.py) | B | [论文](https://www.nature.com/articles/s41467-026-75175-6/figures/3) |
| [城市活动记录与群体嵌入](../skills/figure-gallery/examples/studies/figures/N360.png) | [N360.py](../skills/figure-gallery/examples/studies/N360.py) | C | [论文](https://www.nature.com/articles/s44284-026-00477-1/figures/4) |

| 图名与预览 | 源码 | 等级 | 来源 |
| --- | --- | --- | --- |
| [城市绿地文献筛选双通道](../skills/figure-gallery/examples/studies/figures/N361.png) | [N361.py](../skills/figure-gallery/examples/studies/N361.py) | B | [论文](https://www.nature.com/articles/s44284-023-00020-6/figures/1) |
| [农业系统转型的实施路径](../skills/figure-gallery/examples/studies/figures/N362.png) | [N362.py](../skills/figure-gallery/examples/studies/N362.py) | B | [论文](https://www.nature.com/articles/s43247-023-00902-6/figures/2) |
| [级联停电的多源图层与模型](../skills/figure-gallery/examples/studies/figures/N363.png) | [N363.py](../skills/figure-gallery/examples/studies/N363.py) | B | [论文](https://www.nature.com/articles/s41467-025-57565-4/figures/1) |
| [车网互动中的出行与充电决策](../skills/figure-gallery/examples/studies/figures/N364.png) | [N364.py](../skills/figure-gallery/examples/studies/N364.py) | C | [论文](https://www.nature.com/articles/s41467-025-65073-8/figures/2) |
| [多部门气候影响的统一评估](../skills/figure-gallery/examples/studies/figures/N365.png) | [N365.py](../skills/figure-gallery/examples/studies/N365.py) | B | [论文](https://www.nature.com/articles/s41467-018-02984-9/figures/1) |
| [碳移除部署与气候模型衔接](../skills/figure-gallery/examples/studies/figures/N366.png) | [N366.py](../skills/figure-gallery/examples/studies/N366.py) | B | [论文](https://www.nature.com/articles/s41467-020-20437-0/figures/1) |
| [从交互事件到时变网络](../skills/figure-gallery/examples/studies/figures/N367.png) | [N367.py](../skills/figure-gallery/examples/studies/N367.py) | B | [论文](https://www.nature.com/articles/s41467-020-16088-w/figures/1) |
| [博弈选择与网络关系更新](../skills/figure-gallery/examples/studies/figures/N368.png) | [N368.py](../skills/figure-gallery/examples/studies/N368.py) | C | [论文](https://www.nature.com/articles/s41467-020-20436-1/figures/1) |
| [群体合作中的策略干预](../skills/figure-gallery/examples/studies/figures/N369.png) | [N369.py](../skills/figure-gallery/examples/studies/N369.py) | B | [论文](https://www.nature.com/articles/s41562-023-01686-7/figures/1) |
| [年龄分层散点与小提琴对照](../skills/figure-gallery/examples/studies/figures/N370.png) | [N370.py](../skills/figure-gallery/examples/studies/N370.py) | C | [论文](https://www.nature.com/articles/s43587-026-01238-4/figures/2) |
| [状态转移示意与高分位点云](../skills/figure-gallery/examples/studies/figures/N371.png) | [N371.py](../skills/figure-gallery/examples/studies/N371.py) | B | [论文](https://www.nature.com/articles/s43587-026-01238-4/figures/3) |
| [影像分级与百分比堆叠柱](../skills/figure-gallery/examples/studies/figures/N372.png) | [N372.py](../skills/figure-gallery/examples/studies/N372.py) | C | [论文](https://www.nature.com/articles/s43587-026-01238-4/figures/5) |
| [并行干预时间线与分面响应曲线](../skills/figure-gallery/examples/studies/figures/N373.png) | [N373.py](../skills/figure-gallery/examples/studies/N373.py) | C | [论文](https://www.nature.com/articles/s43587-026-01238-4/figures/6) |
| [个体轨迹与阶梯生存曲线](../skills/figure-gallery/examples/studies/figures/N374.png) | [N374.py](../skills/figure-gallery/examples/studies/N374.py) | B | [论文](https://www.nature.com/articles/s43587-026-01238-4/figures/8) |
| [多通道显微图与区域占比定量](../skills/figure-gallery/examples/studies/figures/N375.png) | [N375.py](../skills/figure-gallery/examples/studies/N375.py) | B | [论文](https://www.nature.com/articles/s43587-026-01238-4/figures/10) |
| [主成分散点与分组指标矩阵](../skills/figure-gallery/examples/studies/figures/N376.png) | [N376.py](../skills/figure-gallery/examples/studies/N376.py) | B | [论文](https://www.nature.com/articles/s43587-026-01238-4/figures/12) |
| [城市组织形态的网络原型](../skills/figure-gallery/examples/studies/figures/S01.png) | [S01.py](../skills/figure-gallery/examples/studies/S01.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13665940/figure/F1/) |
| [真实城市网络与模拟网络比较](../skills/figure-gallery/examples/studies/figures/S02.png) | [S02.py](../skills/figure-gallery/examples/studies/S02.py) | A | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13665940/figure/F2/) · [分图脚本](https://github.com/SergiLozanoP/urban_revolution_nets/blob/cb43d7f52182b595988034800dbb096741b63370/Uruk_nets_submission.R#L266) |
| [聚落联系网络的历史演化](../skills/figure-gallery/examples/studies/figures/S03.png) | [S03.py](../skills/figure-gallery/examples/studies/S03.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13665940/figure/F3/) |
| [聚落网络的社区演化](../skills/figure-gallery/examples/studies/figures/S04.png) | [S04.py](../skills/figure-gallery/examples/studies/S04.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13665940/figure/F4/) |
| [天气模型精度与计算成本](../skills/figure-gallery/examples/studies/figures/S05.png) | [S05.py](../skills/figure-gallery/examples/studies/S05.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13101865/figure/F1/) |
| [多气象变量的误差技巧对照](../skills/figure-gallery/examples/studies/figures/S06.png) | [S06.py](../skills/figure-gallery/examples/studies/S06.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13101865/figure/F2/) |
| [生成式天气预报的多指标验证](../skills/figure-gallery/examples/studies/figures/S07.png) | [S07.py](../skills/figure-gallery/examples/studies/S07.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13101865/figure/F4/) |
| [湿度场的多模型目视比较](../skills/figure-gallery/examples/studies/figures/S08.png) | [S08.py](../skills/figure-gallery/examples/studies/S08.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13101865/figure/F5/) |
| [三种注意力机制的空间范围](../skills/figure-gallery/examples/studies/figures/S09.png) | [S09.py](../skills/figure-gallery/examples/studies/S09.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13101865/figure/F6/) |
| [城市树木排放的来源与日周期](../skills/figure-gallery/examples/studies/figures/S10.png) | [S10.py](../skills/figure-gallery/examples/studies/S10.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13488892/figure/F1/) |
| [排放量与温度的非线性关联](../skills/figure-gallery/examples/studies/figures/S11.png) | [S11.py](../skills/figure-gallery/examples/studies/S11.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13488892/figure/F2/) |
| [不同树种的标准化排放排序](../skills/figure-gallery/examples/studies/figures/S12.png) | [S12.py](../skills/figure-gallery/examples/studies/S12.py) | A | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13488892/figure/F3/) |
| [树种排放估计与分布示意](../skills/figure-gallery/examples/studies/figures/S13.png) | [S13.py](../skills/figure-gallery/examples/studies/S13.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13488892/figure/F4/) |
| [树种排放潜力与相关性](../skills/figure-gallery/examples/studies/figures/S14.png) | [S14.py](../skills/figure-gallery/examples/studies/S14.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13488892/figure/F5/) |
| [野生动物贸易记录的来源构成](../skills/figure-gallery/examples/studies/figures/S15.png) | [S15.py](../skills/figure-gallery/examples/studies/S15.py) | A | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13721986/figure/F1/) |
| [多源物种记录的交集图](../skills/figure-gallery/examples/studies/figures/S16.png) | [S16.py](../skills/figure-gallery/examples/studies/S16.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13721986/figure/F2/) |
| [野生动物贸易的数据收集路径](../skills/figure-gallery/examples/studies/figures/S17.png) | [S17.py](../skills/figure-gallery/examples/studies/S17.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13721986/figure/F3/) |
| [气旋预报的配对误差箱线](../skills/figure-gallery/examples/studies/figures/S18.png) | [S18.py](../skills/figure-gallery/examples/studies/S18.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12577690/figure/F4/) |
| [温度预测的逐日地图与误差序列](../skills/figure-gallery/examples/studies/figures/S19.png) | [S19.py](../skills/figure-gallery/examples/studies/S19.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12577690/figure/F5/) |
| [集合预报的扰动与滚动推演](../skills/figure-gallery/examples/studies/figures/S20.png) | [S20.py](../skills/figure-gallery/examples/studies/S20.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12577690/figure/F6/) |
| [区域同步火险的时空演化](../skills/figure-gallery/examples/studies/figures/S21.png) | [S21.py](../skills/figure-gallery/examples/studies/S21.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12915598/figure/F1/) |
| [跨区火险同步的地理网络](../skills/figure-gallery/examples/studies/figures/S22.png) | [S22.py](../skills/figure-gallery/examples/studies/S22.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12915598/figure/F2/) |
| [国家间火险同步的跨洋连线](../skills/figure-gallery/examples/studies/figures/S23.png) | [S23.py](../skills/figure-gallery/examples/studies/S23.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12915598/figure/F3/) |
| [气候变量与同步火险的关联](../skills/figure-gallery/examples/studies/figures/S24.png) | [S24.py](../skills/figure-gallery/examples/studies/S24.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12915598/figure/F4/) |
| [多源影像数据分析路线](../skills/figure-gallery/examples/studies/figures/S25.png) | [S25.py](../skills/figure-gallery/examples/studies/S25.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13754032/figure/F1/) |
| [功能网络枢纽与空间指标关系](../skills/figure-gallery/examples/studies/figures/S26.png) | [S26.py](../skills/figure-gallery/examples/studies/S26.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13754032/figure/F3/) |
| [分组空间图与统计分布的纵向联排](../skills/figure-gallery/examples/studies/figures/S27.png) | [S27.py](../skills/figure-gallery/examples/studies/S27.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13754032/figure/F6/) |
| [热浪与污染重叠的空间变化](../skills/figure-gallery/examples/studies/figures/S28.png) | [S28.py](../skills/figure-gallery/examples/studies/S28.py) | A | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13666011/figure/F1/) |
| [全球与分洲双重暴露趋势](../skills/figure-gallery/examples/studies/figures/S29.png) | [S29.py](../skills/figure-gallery/examples/studies/S29.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13666011/figure/F2/) |
| [双重暴露天数及变化趋势](../skills/figure-gallery/examples/studies/figures/S30.png) | [S30.py](../skills/figure-gallery/examples/studies/S30.py) | A | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13666011/figure/F3/) |
| [逐年暴露人天数的区域构成](../skills/figure-gallery/examples/studies/figures/S31.png) | [S31.py](../skills/figure-gallery/examples/studies/S31.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13666011/figure/F4/) |
| [国家暴露水平与复合风险](../skills/figure-gallery/examples/studies/figures/S32.png) | [S32.py](../skills/figure-gallery/examples/studies/S32.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13666011/figure/F5/) |
| [海洋保护区与漂流装置的重叠](../skills/figure-gallery/examples/studies/figures/S33.png) | [S33.py](../skills/figure-gallery/examples/studies/S33.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13274597/figure/F1/) · [分图脚本](https://github.com/jcvdav/LSMPA_dFADs/blob/b63d8cc1ef0f858e03f406d835035fb883d96105/scripts/02_analysis_and_content/01_global_map_of_ps_and_mpas.R) |
| [保护区周边的捕捞压力](../skills/figure-gallery/examples/studies/figures/S34.png) | [S34.py](../skills/figure-gallery/examples/studies/S34.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13274597/figure/F2/) · [绘图代码包](https://github.com/jcvdav/LSMPA_dFADs/blob/b63d8cc1ef0f858e03f406d835035fb883d96105/scripts/02_analysis_and_content/04_dfad_gradient.R) |
| [保护措施与受影响物种](../skills/figure-gallery/examples/studies/figures/S35.png) | [S35.py](../skills/figure-gallery/examples/studies/S35.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13274597/figure/F3/) |
| [漂流装置影响与干预措施的桑基图](../skills/figure-gallery/examples/studies/figures/S36.png) | [S36.py](../skills/figure-gallery/examples/studies/S36.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13274597/figure/F4/) |
| [城市通行屏障的空间测量](../skills/figure-gallery/examples/studies/figures/S37.png) | [S37.py](../skills/figure-gallery/examples/studies/S37.py) | A | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13850554/figure/F1/) · [分图脚本](https://github.com/SUNLab-NetSI/invisible_barriers/blob/ce5c0227f2d53108b9ecd890b54efd8d2808157d/scripts/fig1_c.R) |
| [城市出行嵌入与隐性边界](../skills/figure-gallery/examples/studies/figures/S38.png) | [S38.py](../skills/figure-gallery/examples/studies/S38.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13850554/figure/F2/) · [分图脚本](https://github.com/SUNLab-NetSI/invisible_barriers/blob/ce5c0227f2d53108b9ecd890b54efd8d2808157d/scripts/fig2_a_c.ipynb) |
| [屏障因素的分层贡献](../skills/figure-gallery/examples/studies/figures/S39.png) | [S39.py](../skills/figure-gallery/examples/studies/S39.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13850554/figure/F3/) · [分图脚本](https://github.com/SUNLab-NetSI/invisible_barriers/blob/ce5c0227f2d53108b9ecd890b54efd8d2808157d/scripts/fig3_a.R) |
| [跨区域出行特征与概率差异](../skills/figure-gallery/examples/studies/figures/S40.png) | [S40.py](../skills/figure-gallery/examples/studies/S40.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13850554/figure/F4/) · [分图脚本](https://github.com/SUNLab-NetSI/invisible_barriers/blob/ce5c0227f2d53108b9ecd890b54efd8d2808157d/scripts/fig4.ipynb) |
| [行人与机器人交互的评估框架](../skills/figure-gallery/examples/studies/figures/S41.png) | [S41.py](../skills/figure-gallery/examples/studies/S41.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13440412/figure/F1/) |
| [人机交互的几何标注规则](../skills/figure-gallery/examples/studies/figures/S42.png) | [S42.py](../skills/figure-gallery/examples/studies/S42.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13440412/figure/F3/) |
| [行人交互下的运动分布与轨迹](../skills/figure-gallery/examples/studies/figures/S43.png) | [S43.py](../skills/figure-gallery/examples/studies/S43.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13440412/figure/F4/) |
| [速度变化分布与显著区域](../skills/figure-gallery/examples/studies/figures/S44.png) | [S44.py](../skills/figure-gallery/examples/studies/S44.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13440412/figure/F5/) |

| 图名与预览 | 源码 | 等级 | 来源 |
| --- | --- | --- | --- |
| [就业前景的跨期分布](../skills/figure-gallery/examples/studies/figures/S45.png) | [S45.py](../skills/figure-gallery/examples/studies/S45.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12965289/figure/F1/) |
| [职业流动的平均边际效应](../skills/figure-gallery/examples/studies/figures/S46.png) | [S46.py](../skills/figure-gallery/examples/studies/S46.py) | A | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12965289/figure/F3/) |
| [职业状态的转移与自循环](../skills/figure-gallery/examples/studies/figures/S47.png) | [S47.py](../skills/figure-gallery/examples/studies/S47.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12965289/figure/F4/) |
| [不同就业组的向上流动概率](../skills/figure-gallery/examples/studies/figures/S48.png) | [S48.py](../skills/figure-gallery/examples/studies/S48.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12965289/figure/F5/) |
| [可伸展机器人的仿生结构](../skills/figure-gallery/examples/studies/figures/S49.png) | [S49.py](../skills/figure-gallery/examples/studies/S49.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12829565/figure/F1/) |
| [机器人动作帧与性能验证](../skills/figure-gallery/examples/studies/figures/S50.png) | [S50.py](../skills/figure-gallery/examples/studies/S50.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12829565/figure/F4/) |
| [河道形态与水位变化](../skills/figure-gallery/examples/studies/figures/S51.png) | [S51.py](../skills/figure-gallery/examples/studies/S51.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12662209/figure/F1/) |
| [流量波动与河道迁移](../skills/figure-gallery/examples/studies/figures/S52.png) | [S52.py](../skills/figure-gallery/examples/studies/S52.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12662209/figure/F2/) · [分图脚本](https://github.com/ChenliangWuGeo/Lowermost-Mississippi-River-bank-erodibility-and-stage-variability/blob/a26f8c7b7a294cac739271e51e64c7b767ec9f5e/globalMigrationRate/plotMigRate.m) |
| [河道路径与沿程水位变化](../skills/figure-gallery/examples/studies/figures/S53.png) | [S53.py](../skills/figure-gallery/examples/studies/S53.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12662209/figure/F3/) · [分图脚本](https://github.com/ChenliangWuGeo/Lowermost-Mississippi-River-bank-erodibility-and-stage-variability/blob/a26f8c7b7a294cac739271e51e64c7b767ec9f5e/mississippiBank/plotAll.m) |
| [媒体网络中的传播中心](../skills/figure-gallery/examples/studies/figures/S54.png) | [S54.py](../skills/figure-gallery/examples/studies/S54.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12175900/figure/F1/) · [绘图代码包](https://github.com/arash-am/How-Media-Competition-Fuels-the-Spread-of-Misinformation/tree/dfc7dde9f545fd31fe5e0d11515d1a7abe6284a2/codes-data) |
| [不同目标函数的形态比较](../skills/figure-gallery/examples/studies/figures/S55.png) | [S55.py](../skills/figure-gallery/examples/studies/S55.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12175900/figure/F3/) · [绘图代码包](https://github.com/arash-am/How-Media-Competition-Fuels-the-Spread-of-Misinformation/tree/dfc7dde9f545fd31fe5e0d11515d1a7abe6284a2/codes-data) |
| [意见极化的山脊分布](../skills/figure-gallery/examples/studies/figures/S56.png) | [S56.py](../skills/figure-gallery/examples/studies/S56.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12175900/figure/F4/) · [分图脚本](https://github.com/arash-am/How-Media-Competition-Fuels-the-Spread-of-Misinformation/blob/dfc7dde9f545fd31fe5e0d11515d1a7abe6284a2/codes-data/Limited%20Action%20Equilibrium%28Figure%204%29.ipynb) |
| [信息暴露与意见分布对读](../skills/figure-gallery/examples/studies/figures/S57.png) | [S57.py](../skills/figure-gallery/examples/studies/S57.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12175900/figure/F5/) · [分图脚本](https://github.com/arash-am/How-Media-Competition-Fuels-the-Spread-of-Misinformation/blob/dfc7dde9f545fd31fe5e0d11515d1a7abe6284a2/codes-data/Arm%20Race%28Figure%205%29.ipynb) |
| [竞技胜率函数的双参数敏感性](../skills/figure-gallery/examples/studies/figures/S58.png) | [S58.py](../skills/figure-gallery/examples/studies/S58.py) | A | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11540035/figure/F1/) |
| [竞技项目中运气与竞争深度的后验](../skills/figure-gallery/examples/studies/figures/S59.png) | [S59.py](../skills/figure-gallery/examples/studies/S59.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11540035/figure/F2/) |
| [排名模型在多项目上的误差比较](../skills/figure-gallery/examples/studies/figures/S60.png) | [S60.py](../skills/figure-gallery/examples/studies/S60.py) | A | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11540035/figure/F3/) |
| [实验示意与个体观测的联合排版](../skills/figure-gallery/examples/studies/figures/S61.png) | [S61.py](../skills/figure-gallery/examples/studies/S61.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7618107/figure/F1/) |
| [分组行为指标与空间成像对照](../skills/figure-gallery/examples/studies/figures/S62.png) | [S62.py](../skills/figure-gallery/examples/studies/S62.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7618107/figure/F4/) |
| [隐状态推断的行为与模型验证](../skills/figure-gallery/examples/studies/figures/S63.png) | [S63.py](../skills/figure-gallery/examples/studies/S63.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7618349/figure/F1/) |
| [事件对齐的时序响应与热图](../skills/figure-gallery/examples/studies/figures/S64.png) | [S64.py](../skills/figure-gallery/examples/studies/S64.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7618349/figure/F2/) |
| [群体活动的多尺度关联](../skills/figure-gallery/examples/studies/figures/S65.png) | [S65.py](../skills/figure-gallery/examples/studies/S65.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7616439/figure/F2/) |
| [空间图像与组间效应的组合](../skills/figure-gallery/examples/studies/figures/S66.png) | [S66.py](../skills/figure-gallery/examples/studies/S66.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7616439/figure/F4/) |
| [三轨网络架构与性能排名](../skills/figure-gallery/examples/studies/figures/S67.png) | [S67.py](../skills/figure-gallery/examples/studies/S67.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7612213/figure/F1/) |
| [三维结构的叠合与多视角对读](../skills/figure-gallery/examples/studies/figures/S68.png) | [S68.py](../skills/figure-gallery/examples/studies/S68.py) | D | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7612213/figure/F2/) |
| [结构全貌与局部接触细节](../skills/figure-gallery/examples/studies/figures/S69.png) | [S69.py](../skills/figure-gallery/examples/studies/S69.py) | D | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7612213/figure/F3/) |
| [降雨变化的海陆驱动](../skills/figure-gallery/examples/studies/figures/S70.png) | [S70.py](../skills/figure-gallery/examples/studies/S70.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13644793/figure/F5/) |
| [仿生隔热层的界面传热](../skills/figure-gallery/examples/studies/figures/S71.png) | [S71.py](../skills/figure-gallery/examples/studies/S71.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12356254/figure/F1/) |
| [沉积剖面与示踪预测](../skills/figure-gallery/examples/studies/figures/S72.png) | [S72.py](../skills/figure-gallery/examples/studies/S72.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC9159699/figure/F1/) |
| [羽片结构与仿生飞行动作](../skills/figure-gallery/examples/studies/figures/S73.png) | [S73.py](../skills/figure-gallery/examples/studies/S73.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13394483/figure/F1/) |
| [甲虫机器人的抓取与控制](../skills/figure-gallery/examples/studies/figures/S74.png) | [S74.py](../skills/figure-gallery/examples/studies/S74.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13488934/figure/F1/) |
| [贸易路线与运输排放估计](../skills/figure-gallery/examples/studies/figures/S75.png) | [S75.py](../skills/figure-gallery/examples/studies/S75.py) | C | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13048254/figure/F1/) |
| [海岸洪涝风险建模与解释](../skills/figure-gallery/examples/studies/figures/S76.png) | [S76.py](../skills/figure-gallery/examples/studies/S76.py) | B | [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13101877/figure/F2/) |
