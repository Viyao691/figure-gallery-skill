# 绘图例馆 · Figure Gallery

从美赛论文、期刊重绘和原创模板中找画法，选择图例，下载 Python 源码，再用自己的数据绘图。

**[在线浏览](https://gallery.viyao.cn/) · [第四版逐图源码](repro/) · [下载源码与提示词 ZIP](https://github.com/Viyao691/figure-gallery-skill/releases/download/repro-v4.0.0/figure-gallery-repro-v4-public.zip) · [下载离线提示词册](https://github.com/Viyao691/figure-gallery-skill/releases/download/repro-v4.0.0/prompt-book.html)**

第四版收录 **516 份绘图源码和 1,032 份中文提示词**。可从 [N31 双层箱线图](repro/files/N31/) 或 [M07945 水位差与流量](repro/files/M07945/) 开始，也可查阅[逐图索引](repro/INDEX.md)。452 份期刊脚本自行生成演示输入。64 份美赛脚本中，55 份用自备赛题附件计算，2 份需自行提供图面读数，7 份生成模拟数据。网页继续提供第三版的图例检索和单图下载。

**[下载网页版 ZIP](https://github.com/Viyao691/figure-gallery-skill/releases/download/web-v3.0.0/figure-gallery-web-v3.zip)** · [网页源码与构建](web/) · [部署说明](web/deploy/README.md) · [安装本地 Skill](#安装-skill)

![绘图例馆网页，展示传球网络、全球分布图和山脊图](docs/web-gallery.png)

## 使用网页版

下载并解压上方 ZIP，打开 `www/index.html`。也可以在仓库根目录运行 `python web/build.py`，打开 `output/figure-gallery-web-v3/www/index.html`。

- **美赛优秀绘图** · 9,499 条历年图目，可按年份、题号、图型和用途筛选。930 条有同类模板，其中 9 条提供独立绘图示范，例如 [传球网络](web/src/mcm/M03885/) 和 [用水分配](web/src/mcm/M05886/)。
- **期刊科研绘图** · 22 种期刊的 452 份独立重绘，附出处和画法接近程度。
- **原创绘图模板** · 165 个可改的 SVG 示例，覆盖统计、地图、网络和模型验证等场景。

网页版共提供 **626 份可下载源码包**。美赛图目只作来源定位。公开版保留自编示例和模拟数据，未收录原论文图片、作者程序或比赛数据。

## 使用本地 Skill

本地 Skill 含 617 张可运行图例，支持命令行、导入自有图稿、比较版本和保存绘图偏好。其使用方法和验收说明见下文。

[按图找源码](docs/catalog.md) · [预测区间](skills/figure-gallery/examples/figures/forecast.svg) · [双层箱线图](skills/figure-gallery/examples/studies/figures/N31.png) · [安装 Skill](#安装-skill) · [复验](#复验)

![本机绘图例馆，含预测区间、置信区间、成本敏感性、残差、热图和验证流程](docs/gallery.png)

### 启动本地工作台

安装 Python 3.10 或更新版本，下载并解压本仓库，或用 Git 克隆。以下命令在仓库根目录运行。macOS 和 Linux 可将 `python` 换成 `python3`。

```sh
git clone https://github.com/Viyao691/figure-gallery-skill.git
cd figure-gallery-skill
python skills/figure-gallery/scripts/gallery.py serve
```

打开终端打印的 [本机网址](http://127.0.0.1:8769/)，按 Ctrl+C 关闭。端口占用时给 `serve` 加 `--port 0`。网页无需联网，打开论文或作者链接时才访问外部网站。

1. 搜索「预测区间」「桑基图」或编号 `N31`。点预览可放大、下载源码、查看复现命令。
2. 选 1–4 张图，点「对比与交接」。例如借图一的配色、图二的布局，跳过其余项。
3. 点「保存交接」后下载 ZIP。每张图独占一个文件夹，`brief.json` 记录借鉴维度、文件清单和复现命令。脚本仍会绘出完整示例，按选定部分改图由人或绘图助手完成。

## 本地 Skill 的两种源码

| 类型 | 数量 | 内容 |
| --- | ---: | --- |
| 原创 SVG 模板 | 165 | 8 组 Python 标准库程序。各组共享 `draw.py` 和 `data.json`，按图号可单独生成。覆盖统计、趋势、地图、网络、机理、优化及组合排版。 |
| 期刊风格重绘 | 452 | 每张一份独立脚本，内置合成数据生成器和参考文献链接。可导出 JSON、SVG、PDF 和 PNG。 |

### 试画一张预测区间图

```sh
python skills/figure-gallery/scripts/gallery.py search "预测区间" --limit 3
python skills/figure-gallery/scripts/gallery.py brief forecast --parts 配色 排版布局 --out handoff
cd handoff/forecast
python draw.py --only forecast --out output
```

打开 `output/forecast.svg`。改 `data.json` 中的 `forecast` 字段再运行即可。改图时检查单位、轴范围、区间嵌套、标签和样本量。`--out` 要求使用新交接目录。省略图号和 `--parts` 可读取网页刚保存的交接。

### 试画期刊风格的双层箱线图

回到仓库根目录。建议在独立虚拟环境中安装此类图的依赖。

```sh
python -m pip install -r skills/figure-gallery/requirements.txt
python skills/figure-gallery/scripts/gallery.py brief N31 --out study
cd study/N31
python N31.py --write-example demo.json
python N31.py --data demo.json --out output --format svg pdf png
```

示例数据保留 `_demo: true`。N31 的 `a`、`b` 分别表示精确率和召回率。每个 `series` 的 `samples` 按 `categories` 给出每组原始样本，取值在 0–1 之间。确认所有面板、标签和数据均已换好后，才把 `_demo` 设为 `false`。其他图按各自的数据结构和单位检查。素材示意类还需准备相应图像或结构文件。

**重绘等级只描述画法。** 根据构图、配色、字体、线条、标注与信息密度的视觉对照分级。示例均由项目独立实现，演示值不能用于推断论文数据、复算作者结论或报告实验结果。

| 等级 | 数量 | 适用范围 |
| --- | ---: | --- |
| A 风格接近 | 37 | 可以先换数据试画，仍需核对细节 |
| B 部分接近 | 236 | 取用相符的面板或画法 |
| C 构图参考 | 173 | 主要看分面、留白和阅读顺序 |
| D 素材示意 | 6 | 看版位和叠合，需自行提供科学素材 |

[图例目录](docs/catalog.md)另列 57 条作者分图或分面程序线索和 30 条相关代码包线索。外链内容由原作者维护，未在本仓库分发或执行。具体来源与使用范围见[说明](NOTICE.md)。

## 安装 Skill

复制整个 [skills/figure-gallery](skills/figure-gallery) 文件夹到项目的 `.agents/skills/` 或个人 `~/.agents/skills/` 下，保留目录名。已有同名安装时，先核对本地修改。重新打开项目后可试用下面这条请求。

> $figure-gallery 我想比较三个站点的平均等待时间，手里有配对测量和置信区间。请找三种能突出差值的画法，给我看图和源码，先不要替我选。

项目内的 [SKILL.md](skills/figure-gallery/SKILL.md) 包含调用说明。仓库也提供 [Agent Plugins 清单](plugin.json)。安装路径和插件格式参见 [Codex Skills](https://developers.openai.com/codex/skills/) 与 [Build plugins](https://developers.openai.com/codex/plugins/build/)。

## 使用自己的图稿

- 网页可导入图片、源码和数据，每次合计上限 16 MiB。导入的附件不会自动执行。对新版本沿用相同系列名。全部图例合并字节一致的导入预览，自有图稿保留各版。
- 六个偏好维度是整体风格、配色、排版布局、字体、线条细节和插画元素。明确选择喜欢、避开，或勾选记住退回意见才会改变长期偏好。未勾选的退回意见只随本系列交接。收藏和本次交接不改变偏好。
- 普通收录进入「本队作品」，另行标为精品才进入「本队精品」。偏好可以修改或撤销。
- 网页只监听 `127.0.0.1`。项目图稿、交接选择与团队偏好保存在启动目录的 `.figure-gallery/gallery.sqlite3`。共用同一个库的队员共用一份偏好。可用 `gallery.py --library "目录" serve` 另选位置。没有跨设备同步、远程登录或访问控制，适合受信任的本机环境。收藏只保存在当前浏览器和端口。
- 导出包可能包含团队意见或私有附件。分享前请检查内容。数据库、交接包和真实数据应留在私有项目中。

## 复验

```sh
python -m unittest discover -s tests
python tests/reproduce.py
python skills/figure-gallery/scripts/render_studies.py --jobs 3 --out output/studies
```

第一条验证目录、偏好、交接、版本和本机接口。第二条用独立目录分别批量和逐张重绘 165 张 SVG，比较随附文件。第三条需安装期刊重绘依赖，重建 452 张预览，同时检查可编辑 SVG 和 PDF 导出。也可传 `--only N31` 只查一张。字体、平台和库版本会影响像素。首版复验使用 Windows、Python 3.14、NumPy 2.4.2、Matplotlib 3.10.8 与 Pillow 12.3。

## English

The [static web edition](web/) indexes 9,499 competition figures and offers 626 runnable examples. [Download the website ZIP](https://github.com/Viyao691/figure-gallery-skill/releases/download/web-v3.0.0/figure-gallery-web-v3.zip) and open www/index.html. The local Codex skill provides 617 examples. Use it to search, compare up to four references and export a ZIP with source files and a design brief. Run `python skills/figure-gallery/scripts/gallery.py serve` to browse. The UI and most descriptions are in Chinese. The 165 SVG templates require only Python. The 452 journal-style studies use synthetic data and illustrate varying degrees of visual similarity. They do not reproduce research findings.

[MIT License](LICENSE)
