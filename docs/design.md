# 从原始记录到实验报告

[理化实验报告](../)的入口是 [SKILL.md](../physical-chemistry-lab-report-v8/SKILL.md)。Agent 读讲义和记录，决定哪些数据能一起计算、怎样解释结果。Python 负责取数、运算、排版和文件比对。两者之间传递的是带有样品编号和测量条件的数据。

## 哪些工作可以复用

```mermaid
flowchart TD
    A["实验讲义与课程要求"] --> B{"写到哪一步？"}
    B -->|预习| C["整理目的、原理、仪器与步骤"]
    C --> D["预习 PDF"]
    B -->|完整报告| E["确定实验方法与计算任务"]
    D -->|课后续写，保留原页| E
    F["仪器文件与实验记录"] --> G["按样品、通道和条件匹配读数"]
    E --> G
    G --> H["计算与作图"]
    H --> I["结合实测结果撰写讨论"]
    H --> J["图表与题注"]
    I --> K["报告 PDF"]
    J --> K
    J --> L["裁贴图表 PDF"]
    K --> M["比对两版图表"]
    L --> M
    K --> N["回到原件复算并审读"]
    F --> N
```

提交预习稿时流程到第四节为止。课后续写时，已誊写的部分保持原样。若实际多测了一个波长，报告在首次使用这组数据时交代测量条件。

## 同一个波长，为什么有两个吸光度？

[普渡大学的示例记录](../examples/cobalt/records.md)里，0.150 mol/L 氯化钴溶液在 500 nm 处出现了两次。扫描表记为 0.740，标准系列的第 1 管记为 0.724。前者用于选波长，后者与其余四支标准液一起作图。只按浓度和波长合并记录，很容易把两个数当成一个。

处理这类数据时，Agent 先根据讲义辨认每张表的用途，保留操作阶段和样品编号。判断定量方法时也要读原题。本例要求直线通过原点，通用计算库 [lab.py](../physical-chemistry-lab-report-v8/scripts/lab.py) 的 `fit` 默认估计截距，直接套用就会换掉模型。可在[独立复算脚本](../examples/cobalt/verify.py)里查看过原点的算法。

## 模型怎样组织讨论

讲义要求先试稀释，再取新样一次配制。记录只给出一张体积表。即使算对了稀释倍数，也还要分辨哪一步有独立的测量记录，哪一步只是讲义规定的操作。

[讨论规则](../physical-chemistry-lab-report-v8/references/discussion.md)区分预期变化和异常。正常数据可以解释测得的值、变化规律或理论关系。遇到异常，可以比较原因、估计影响，或根据实测对照决定哪项读数更有参考价值。

[route.py](../physical-chemistry-lab-report-v8/scripts/route.py) 在每类里随机选一个写作角度，减少不同实验沿用同一段落结构的情况。这个选择不参与取数或筛选数据。如果材料不足以回答选中的问题，仍按证据能支持的范围写。

## 一处修改如何影响两份 PDF

通用排版工具把图、表和题注分别组织成可复用的内容块。正文按阅读顺序穿插图表，裁贴稿把相同的图表集中排版。改了曲线单位后，重新生成两份文件即可。

[compose.py](../physical-chemistry-lab-report-v8/scripts/compose.py) 将页码与位置写入 `layout.json`。[proof.py](../physical-chemistry-lab-report-v8/scripts/proof.py) 渲染两份文件中的相应区域并比较。若预习稿独立分页，[续写检查](../physical-chemistry-lab-report-v8/scripts/check_continuation.py)还会逐页核对文字、页面尺寸和 150 dpi 渲染图。

程序可以查出一版表格少了半行，却发现不了两份表格共用了错误的浓度。最后的[审读](../physical-chemistry-lab-report-v8/references/review.md)要回到仪器记录和配制记录，独立核对代表性计算及其解释。

## 从哪里改起

| 任务 | 入口 |
|---|---|
| 更换课程的章节、计算和作图要求 | [物理化学](../physical-chemistry-lab-report-v8/references/course.md) · [大学物理](../physical-chemistry-lab-report-v8/references/physics.md) |
| 接入新表格或计算方法 | [读数与定量](../physical-chemistry-lab-report-v8/references/quant.md) · [计算接口](../physical-chemistry-lab-report-v8/references/tools.md) |
| 调整图表与排版 | [绘图](../physical-chemistry-lab-report-v8/references/plots.md) · [排版](../physical-chemistry-lab-report-v8/references/compose.md) |
| 验证修改是否生效 | [离线示例](../examples/offline/) · [评估方法](evaluation.md) · [回归测试](../tests/) |

正式稿通过 [brief.py](../physical-chemistry-lab-report-v8/scripts/brief.py) 按任务组合规则。下面的命令在仓库根目录运行，输出含绘图和多图引用要求的写作说明。

```bash
python -B physical-chemistry-lab-report-v8/scripts/brief.py plots links
```
