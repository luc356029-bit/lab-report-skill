# 工作原理

[SKILL.md](../physical-chemistry-lab-report-v8/SKILL.md) 是入口，规定实验报告的写法、材料使用和交付要求。Agent 根据本次讲义和原始记录组织内容，Python 负责可重复的计算、作图、排版与文件核验。

## 报告生成

- 只有讲义：按课程要求写至实验步骤，生成预习报告。
- 讲义与数据：完成数据处理及结果与讨论，并生成完整报告。
- 已有预习报告：保留前文，从数据处理接续，不要求重新抄写。

取数时先确认样品、批次、测量条件与原始记录的对应关系。原始数据不完整时只写能够复核的部分，不虚构结果。每种计算保留一组具体代入；讨论优先围绕实际现象和数据展开，而不是机械套用误差分析段落。

## 图表与核验

图表、公式和题注使用相同的数据来源。正文图表与单独裁贴版共用内容块，生成后检查两份 PDF 的对应关系。[续写检查](../physical-chemistry-lab-report-v8/scripts/check_continuation.py)还会核对预习稿原页是否被改动。

| 功能 | 文件 |
| --- | --- |
| 写作规则 | [SKILL.md](../physical-chemistry-lab-report-v8/SKILL.md) · [references/](../physical-chemistry-lab-report-v8/references/) |
| 计算与绘图 | [lab.py](../physical-chemistry-lab-report-v8/scripts/lab.py) · [labplot.py](../physical-chemistry-lab-report-v8/scripts/labplot.py) |
| 排版与检查 | [compose.py](../physical-chemistry-lab-report-v8/scripts/compose.py) · [proof.py](../physical-chemistry-lab-report-v8/scripts/proof.py) |
| 运行验证 | [安装自检](install.md) · [回归测试](../tests/) |

[实验报告对照](../examples/xrd/) · [返回项目首页](../)
