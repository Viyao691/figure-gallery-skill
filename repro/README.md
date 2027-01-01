# 绘图例馆 · 逐图源码与提示词 4.0

[下载源码包](https://github.com/Viyao691/figure-gallery-skill/releases/download/repro-v4.0.0/figure-gallery-repro-v4-public.zip) · [下载离线提示词册](https://github.com/Viyao691/figure-gallery-skill/releases/download/repro-v4.0.0/prompt-book.html) · [按图号找脚本](INDEX.md) · [在浏览器里看第三版图例](https://gallery.viyao.cn/)

想画一张双层箱线图，可以从 [N31](files/N31/) 开始。想把逐月水位和河流流量画成带拟合线的散点图，可以看 [M07945](files/M07945/)。每张图有一份讲数据、统计口径和绘图程序的源码提示词，还有一份讲阅读顺序、版式、色板和标注的视觉提示词。

| 图例 | 数量 | 如何准备输入 |
|---|---:|---|
| 期刊独立重绘 | 452 | 脚本自行生成演示输入，可替换数据或单独导出面板 |
| 美赛附件计算 | 55 | 将获准使用的原附件放在本机，用相应图号的程序处理 |
| 美赛图面读数 | 2 | 按下方格式自行核对并录入数值和名称 |
| 美赛模拟情景 | 7 | 程序生成模拟输入 |

## 找到图例

下载后打开 `prompt-book.html`，输入图号、变量或图型，选择「源码提示词」或「视觉提示词」。全文检索和复制可以离线使用，查看 GitHub 源码或论文出处需要联网。ZIP 内还有 `prompts.csv` 和 `prompts.jsonl`，每行对应一张图。

浏览仓库时，从 [索引](INDEX.md) 进入 `files/图号/`，可直接查看绘图程序、`prompt-code.txt` 和 `prompt-visual.txt`。图号保留前导零。网页 3.0 的美赛图目里只有一部分配有程序，逐图版的 64 份美赛脚本另行编排。

## 运行与换数

建议使用 Python 3.11 或更新版本。在解压后的目录或仓库的 `repro` 目录打开终端。以下命令会在 `figures/图号/` 生成文件。默认导出 SVG、PDF 和 300 dpi PNG。再次运行会更新同名图，保留不同版本时用不同的 `--out` 目录。

~~~sh
python -m pip install -r requirements.txt
python run.py N31 --save-input n31-example.json
python run.py N31 --data n31-example.json --panel a --out panels
python run.py M09195 --format svg
~~~

`--save-input` 只写新文件。复制输入后再改数据，核对单位、分母、缺失、误差含义和坐标范围。期刊图的 `_style` 控制画布、面板和基础色板。素材路径相对于输入文件。仅在全部替换为自己的研究输入后才把 `_demo` 设为 false。正式写作请保留数据来源，并在图注交代示意对象或近似处理。

### 自备赛题附件

下表按年份和题号列出所需的原文件名。仅需准备所选图号对应的文件。把它放入任意目录，在命令中用该目录替换 `inputs`。ZIP 直接读取，保留文件名和内部结构。程序不联网。

| 年份与题号 | 文件名 |
|---|---|
| 2020 MCM C | `Problem_C_Data.zip` |
| 2020 ICM D | `2020_Problem_D_DATA.zip` |
| 2022 MCM C | `2022_Problem_C_DATA.zip` |
| 2023 MCM C | `Problem_C_Data_Wordle.xlsx` |
| 2024 MCM C | `Wimbledon_featured_matches.csv` |
| 2024 ICM D | `Problem_D_Great_Lakes.xlsx` |
| 2025 MCM C | `2025_Problem_C_Data.zip` |
| 2026 MCM C | `2026_MCM_Problem_C_Data.csv` |

~~~sh
python run.py M07945 --root inputs --save-input lake-input.json
python run.py M07945 --data lake-input.json --out redraw
~~~

每个美赛目录的 `prepare.py` 都可以单独运行。比如进入 `files/M07945/`，先执行 `python prepare.py --root 你的附件目录 --out data.json`，再执行 `python draw.py`。期刊目录可直接运行同号脚本，例如 `python N31.py`。若要先导出可编辑输入，运行 `python N31.py --write-example data.json`。生成输入前请先确认目标文件名尚未占用。

### 自备图面读数

请用 UTF-8 保存 JSON 对象，同组数组按下标一一对应。运行 `python run.py M09013 --root inputs` 或 `python run.py M09031 --root inputs`。

- [M09013](files/M09013/) 读取 `inputs/M09013.json`。字段 `names`、`low`、`high` 各有 6 项，依次为名称、低参数与高参数下的续航秒数。`baseline` 为参考秒数，`baseline_note` 说明基线依据和不确定性。原图没有直接标出基线。
- [M09031](files/M09031/) 读取 `inputs/M09031.json`。字段 `names`、`estimate`、`halfwidth` 各有 5 项，依次为名称、一阶效应、非负误差半宽。请对照图注核实名称与条形的顺序。误差定义未知时不要标成置信区间。

## 来源与适用范围

[目录表](catalog.csv) 逐图记录出处、绘图文件和所需输入。程序为独立编写，期刊画法分级仅描述视觉接近程度。期刊图里有 51 份正式出图需补素材。队号与图号用于定位参考，未核定论文奖项或复现作者模型。脚本输出的数值取决于读者实际提供的输入。

本版不提供论文原图、作者程序、原赛题附件、比赛数据表或图面读数。软件按 [MIT](LICENSE.txt) 发布。第三方数据、字体、论文及插图保留各自的使用条件。部分期刊脚本使用 [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) 底图信息，出处见相应脚本。

## 从仓库构建下载包

在本目录执行 `python build.py --out dist`，使用尚不存在的输出目录。只需 Python 标准库。构建器按图号清单读取程序和两份文本，生成源码 ZIP、离线提示词册与 SHA-256 校验文件。读者在本地放入的附件、输入 JSON 和生成的图不会打入压缩包。
