# 03 · 可复现实验

**同一份稀释液，用相邻两份标准液内插和用全部五点拟合，所得浓度相差约 0.0016 mg/L。考虑稀释倍数后，这个差别会不会改变原液浓度的报告值**？

以下使用模拟数据。正文预先写在 [run.py](run.py) 里，运行时直接调用 V8.3 的取数、绘图、排版和核验程序，无需模型或 API 密钥。

## 1. 运行环境

在 Linux、Python 3.12 下验证。克隆后在仓库根目录执行，字体安装以 Ubuntu 为例。其他系统可在相同的 Linux 环境中运行。

```bash
git clone https://github.com/luc356029-bit/lab-report-skill.git
cd lab-report-skill
sudo apt-get update
sudo apt-get install -y python3-venv fonts-noto-cjk fonts-dejavu-core fonts-liberation
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -B examples/run.py
python -B -m unittest discover -s tests -v
```

[requirements.txt](../requirements.txt) 记录本次运行用到的直接依赖版本。中文排版从 `/usr/share/fonts/opentype/noto/` 读取 Noto CJK 字体集合。若中文缺字，先检查该目录下的宋体与黑体文件。双通道液相专用排版还会从 `/usr/share/fonts/truetype/liberation/` 读取西文字体。

## 2. 从读数复算

[标准液记录](standards.csv)中，质量浓度以 mg/L 计。由[样液记录](sample.json)可知，移取原液 5.00 mL，定容至 25.00 mL，测得吸光度 0.406。

| 计算 | 依据 | 稀释液浓度 |
|---|---|---:|
| 五点拟合 | 用全部标准液拟合，得到 A = 0.08005c + 0.0028 | (0.406 − 0.0028) / 0.08005 ≈ 5.0369 mg/L |
| 相邻两点内插 | 4.00 和 6.00 mg/L 对应的吸光度分别为 0.325 和 0.481 | 4 + 2 × (0.406 − 0.325) / (0.481 − 0.325) ≈ 5.0385 mg/L |

分别用未修约的结果乘 25.00 / 5.00，得到 25.1843 和 25.1923 mg/L，保留三位有效数字均为 **25.2 mg/L**。两种方法共用标准液，这一对照检验了选点对本次报告值的影响，样液配制中的共同偏差还需另查。

## 3. 看成品

| 目录 | 复核内容 |
|---|---|
| `examples/out/prelab/` | `prelab.pdf` 写到操作步骤，未提前写入样液吸光度 |
| `examples/out/continued/` | `report.pdf` 首页与预习稿一致，后文另起一页。[预览第 2 页](../docs/calibration.png) |
| `examples/out/direct/` | 从头排完整稿，按剩余版面接排数据处理。与续写稿共用计算结果 |

两份正式稿各有独立的 `figures.pdf`。打开各目录下的 `proof/overview.png` 查看分页，再看 `proof/checks.json` 中的错误和需要复看的项目。正式稿的 `matched_blocks` 列出实际渲染比对一致的图表。

示例只用于复现这组输入。换实验时，按[通用工具说明](../physical-chemistry-lab-report-v8/references/tools.md)另建工作目录，依据新讲义确定计算方法、步骤和讨论。示例中的取样体积、波长和结论只适用于本例。

[项目首页](../README.md) · [测试代码](../tests/test_report.py)
