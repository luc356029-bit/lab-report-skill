# 从预习稿续写到完整报告

这个示例用同一组模拟数据生成两份正式报告。一份接在预习稿后面，另一份从头排版。你可以检查已经手抄的内容是否原样保留，也可以核对裁贴图表与正文是否一致。

[run.py](run.py) 里已经写好正文，运行时只调用 V8.3 的 Python 工具。要看模型实际写出的两份报告，请看[报告对比](../comparison/)。

## 运行

以下命令适用于装有 Python 3.12 的 Ubuntu 环境。已安装字体和依赖时，直接在仓库根目录执行最后两条命令。

```bash
git clone https://github.com/luc356029-bit/lab-report-skill.git
cd lab-report-skill
sudo apt-get update
sudo apt-get install -y python3-venv fonts-noto-cjk fonts-dejavu-core fonts-liberation
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -B examples/offline/run.py
python -B -m unittest discover -s tests -v
```

## 核对输出

文件都在 `examples/offline/out/` 下。

| 文件 | 打开后看哪里 |
|---|---|
| `prelab/prelab.pdf` | 预习稿写到操作步骤，未提前写入样品读数 |
| `continued/report.pdf` | 首页沿用预习稿，数据处理另起一页。[预览第 2 页](calibration.png) |
| `direct/report.pdf` | 从头排版，数据处理紧接实验步骤，计算结果与续写稿相同 |
| 两个正式稿目录下的 `figures.pdf` | 单独打印的表格和标准曲线对应正文中的表 1 和图 1 |

每个目录的 `proof/overview.png` 显示全稿分页。`proof/checks.json` 记录错误和待复查项，正式稿中的 `matched_blocks` 列出两份 PDF 渲染后相符的图表。

## 复算浓度

[样液记录](sample.json)给出移取体积 5.00 mL、定容体积 25.00 mL 和吸光度 0.406。用[标准液记录](standards.csv)分别做两次估算，看看选点会不会改变最终报告值。

| 方法 | 稀释液浓度（mg/L） | 换算至原液（mg/L） |
|---|---|---:|
| 五点拟合 | (0.406 − 0.0028) / 0.08005 ≈ 5.0369 | 25.1843 |
| 相邻两点内插 | 4 + 2 × (0.406 − 0.325) / (0.481 − 0.325) ≈ 5.0385 | 25.1923 |

分别用未修约的结果乘 25.00 / 5.00，保留三位有效数字均为 **25.2 mg/L**。两种算法共用同一瓶样液和同一组标准液，配液时引入的共同偏差仍会保留。

[通用工具说明](../../physical-chemistry-lab-report-v8/references/tools.md) · [测试代码](../../tests/test_report.py) · [项目首页](../../README.md)
