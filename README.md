<p align="center">
  <a href="https://gallery.viyao.cn/"><img src="docs/figure-gallery.svg" width="100%" alt="绘图例馆 · Figure Gallery"></a>
</p>

<p align="center">
  <strong>科研与数学建模绘图库</strong><br>
  516 份 Python 绘图源码 · 1,032 份中文提示词
</p>

<p align="center">
  <a href="https://gallery.viyao.cn/#repro"><strong>在线选图</strong></a> ·
  <a href="https://gallery.viyao.cn/prompt-book.html">提示词册</a> ·
  <a href="https://github.com/Viyao691/figure-gallery-skill/releases/download/repro-v4.0.0/figure-gallery-repro-v4-public.zip">下载源码</a> ·
  <a href="#安装-skill">安装&nbsp;Skill</a>
</p>

<table>
  <tr>
    <td width="33%" align="center"><a href="repro/files/N47/"><img src="docs/N47.png" width="100%" alt="全球城市分布、纬度剖面与雨云图"></a></td>
    <td width="34%" align="center"><a href="repro/files/M09116/"><img src="docs/M09116.png" width="100%" alt="工期与投入的二维响应面和等值线"></a></td>
    <td width="33%" align="center"><a href="repro/files/N58/"><img src="docs/N58.png" width="100%" alt="足球传球网络与邻接矩阵"></a></td>
  </tr>
  <tr>
    <td align="center"><a href="repro/files/N47/">城市分布</a></td>
    <td align="center"><a href="repro/files/M09116/">响应面</a></td>
    <td align="center"><a href="repro/files/N58/">传球网络</a></td>
  </tr>
</table>

点击图例查看源码。以响应面为例，一份提示词讲[如何计算和绘制等值线](repro/files/M09116/prompt-code.txt)，另一份讲[如何安排色标和标注](repro/files/M09116/prompt-visual.txt)。

## 快速开始

在源码包解压目录或仓库的 [`repro/`](repro/) 下运行，用模拟数据画出[响应面](https://gallery.viyao.cn/#M09116)。建议使用 Python 3.11+。

```sh
python -m pip install -r requirements.txt
python run.py M09116 --save-input demo.json
```

图表保存在 `figures/M09116/`，包含 SVG、PDF 和 300 dpi PNG。将 `demo.json` 的 `threshold` 从 `0.78` 改为 `0.6`，重画后对比虚线位置。

```sh
python run.py M09116 --data demo.json --out redraw
```

[全部 516 个示例](repro/INDEX.md)中，459 个可直接运行，55 个需自备赛题附件，2 个需自备图面读数。[如何换用自己的数据 →](repro/README.md#运行与换数)

## 安装 Skill

把 [`skills/figure-gallery`](skills/figure-gallery/) 复制到项目的 `.agents/skills/` 或个人的 `~/.agents/skills/` 下。重新打开项目后，就可以在 Codex 里直接选图。

> $figure-gallery 我在相同时段测了三个站点的等待时间。请找三种能突出站点差异的画法，展示图例和源码。

[本地工作台](docs/local.md)可离线对比最多 4 张图，打包导出源码和绘图要求。

---

[English](docs/README.en.md) · [离线提示词册](https://github.com/Viyao691/figure-gallery-skill/releases/download/repro-v4.0.0/prompt-book.html) · [第三版离线网站](web/) · [来源与使用范围](NOTICE.md) · [MIT 许可](LICENSE)
