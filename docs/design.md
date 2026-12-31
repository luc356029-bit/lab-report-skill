# 一份报告是怎样生成的

有一次改色谱报告，正文刚算完一个样品的响应比，后面就放了峰顶放大图。图下却接着讲外标法。读者知道怎么算响应比，依旧不知道为什么要看这个峰顶。

给正文补一句“见图 8”很容易。更有用的修改，是把放大图移到比较两条曲线峰形的地方，说明全谱中看不清的差异如何影响判断。再遇到类似问题，就可以把检查分成两步。程序查图号，审读者结合原图判断这幅图有没有帮读者理解结果。

这个分工贯穿整套 Skill。**需要理解实验情境的地方由模型判断，能明确写出计算关系和检查条件的地方交给程序**。两者都要能回到讲义和原始记录说明依据。

## 从材料到成品

```mermaid
flowchart TD
    A["讲义、课程要求、实验记录"] --> B{"这次要写哪一部分？"}
    B -->|预习| C["写到操作步骤"]
    C --> D["检查预习 PDF"]
    B -->|已有预习稿| E["保留原稿，核对新增记录"]
    B -->|从头写| F["整理实验方法和测量条件"]
    E --> G["匹配样品和读数，选计算方法"]
    F --> G
    G --> H["计算、绘图，结合结果写讨论"]
    H --> I["排出报告和裁贴图表"]
    I --> J["程序比对两份成品"]
    I --> K["对照原件复算和审读"]
    J --> L{"发现实质问题？"}
    K --> L
    L -->|有| M["定位并修正受影响的部分，再复核"]
    M --> I
    L -->|无| N["交付成品，必要时说明缺失的记录"]
```

这是 Agent 按 [SKILL.md](../physical-chemistry-lab-report-v8/SKILL.md) 执行的工作流程。实际计算方法取决于每次实验。仓库里的 Python 工具可以分开调用，例如只用它们保留预习原页或检查已有报告。

## 哪些规则会在这次用到

预习时按讲义整理操作方法，写到步骤就结束。续写时先匹配课程、题名和批次。若实际测量多用了一个波长，就在第一次用到这个通道的数据时说明，已经抄好的内容可以保留。

正式稿按实验选择额外说明。例如分光光度法报告要拟合曲线、引用多张图表，可以在仓库根目录运行

```bash
python -B physical-chemistry-lab-report-v8/scripts/brief.py plots links
```

[brief.py](../physical-chemistry-lab-report-v8/scripts/brief.py) 汇集取值、排版、工具和讨论要求，再添上本次需要的绘图与图文衔接规则。它输出给 Agent 阅读的文字。换成大学物理的不确定度计算，可选 `physics`。物理化学的 `course` 保留了原课程的编号和作图约定，使用时以自己的课程要求为准。

## 跟着一条读数走一遍

以[饮料色素实验](../examples/comparison/)为例。表里有四条样品记录，第三条写着“擦干透光面后原皿复读，未换液”。只看吸光度一列，会漏掉决定如何平均的关键信息。

| 环节 | 本例中要作的判断 | 相应的规则或工具 |
|---|---|---|
| 取数 | 同一次装样有两条记录。保留原值，计算时采用擦干后的读数 | [取值依据](../physical-chemistry-lab-report-v8/references/quant.md)、[读取表格](../physical-chemistry-lab-report-v8/scripts/lab.py) |
| 计算 | 标准液用于拟合，样品用于反算。先求稀释液浓度，最后乘稀释倍数 | [fit、inverse 与有效数字](../physical-chemistry-lab-report-v8/scripts/lab.py) |
| 绘图 | 标出标准点和拟合直线，正文引用这条线解释怎样反算 | [labplot.py](../physical-chemistry-lab-report-v8/scripts/labplot.py)、[图文衔接](../physical-chemistry-lab-report-v8/references/links.md) |
| 讨论 | 同一皿溶液擦干前后相差 0.041，这个差异会使最终结果偏高多少？ | [讨论写法](../physical-chemistry-lab-report-v8/references/discussion.md) |
| 复核 | 回看记录中的“未换液”，独立选取三个读数，再核对计算和两份成品 | [审读要求](../physical-chemistry-lab-report-v8/references/review.md)、[本例独立复算](../examples/comparison/recalculate.py) |

如果记录里只有四个数，缺少装样和复读说明，最高的那个数也不能仅凭大小就剔除。此时可以先完成标准曲线，等装样关系明确后再汇报浓度。这类缺项在交付时单列，方便一次补齐。

## 讨论为什么没有固定句式

同一条实验记录可以支持不同的问题。想追查水滴的影响，最有用的对照是同一皿溶液擦干前后的两次读数。想判断偏差大小，就要把读数差沿着平均值、回归方程和稀释倍数算到原液浓度。

[route.py](../physical-chemistry-lab-report-v8/scripts/route.py) 给正常和异常情况各抽取一个写作侧重点。[brief.py](../physical-chemistry-lab-report-v8/scripts/brief.py) 只展示抽中的两项。遇到异常可以追查原因、估计影响，或者判断哪项观察更有说服力。正常结果可以解释测定值、变化规律或验证关系。材料能支持什么结论，仍由实测证据决定。

## 为什么要做两种复核

[compose.py](../physical-chemistry-lab-report-v8/scripts/compose.py) 用同一组图、表和题注排出报告和裁贴版，把各自的位置写入 `layout.json`。两份文件页码可以不同。[proof.py](../physical-chemistry-lab-report-v8/scripts/proof.py) 按位置取出相应区域，渲染后比较。续写独立预习页时，[check_continuation.py](../physical-chemistry-lab-report-v8/scripts/check_continuation.py) 还会比较文字、页面尺寸和 150 dpi 页面图像。

同一组数据用错了，两份图表仍可能完全一致。审读时从原始文件重新找回样品编号、浓度和读数，独立复算，再看讨论有没有解释这次实验。发现问题后只改受影响的部分。例如变更读数要追到表格、算式和结论，修正题注则重点复查图号和分页。

[查看改稿效果怎样评估](evaluation.md) · [运行离线示例](../examples/offline/) · [返回首页](../README.md)
