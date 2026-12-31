# 理化实验报告 Skill · V8.3

用讲义和实验记录生成中文实验报告，支持写预习稿、课后续写和单独打印图表。

我用大模型写实验报告时，最花时间的往往是改稿。图画出来了，正文却没说为什么要放大这段峰形。明明有一次读数偏高，讨论只写了句“可能存在操作误差”。换个实验，同样的问题还要再改一遍。

我把反复提过的修改意见写进了这个 Skill，希望**少花时间来回改稿，也能写出老师愿意给高分的报告**。比如，老师可以从原始读数一步步复算出结果，也能从讨论里看出哪组数据支持了对异常的解释。

[安装](#安装与使用) · [报告对比](examples/comparison/) · [工作原理](docs/design.md) · [评估方法](docs/evaluation.md)

## 安装与使用

把这句话发给支持安装 Skill 和运行 Python 的 Agent。

```text
请按 https://raw.githubusercontent.com/luc356029-bit/lab-report-skill/main/docs/install.md 安装实验报告 Skill。
```

附上材料后，按需要选一句。课程有指定格式或评分细则，可以一并附上。

| 手头的材料 | 发给 Agent 的话 |
|---|---|
| 实验讲义 | 按讲义写一份预习报告，写到实验步骤。 |
| 已有的预习稿和实验记录 | 保留预习稿原文，从数据处理开始续写。 |
| 实验讲义和实验记录 | 根据讲义和实验数据，写一份完整的实验报告，输出 PDF。 |

正式稿默认附一份可剪下贴进实验本的图表 PDF。内置排版工具在 Linux 和 Python 3.12 下验证，中文字体要求见[安装说明](docs/install.md)。

## 同一份实验，两份报告

实验三　分光光度法测定饮料中色素的含量

| 对比条件 | 两组设置 |
|---|---|
| 模型与环境 | GPT-6，两个独立的 Codex 会话。原记录未注明更细的模型版本 |
| 输入文件 | 同一份[实验讲义](examples/comparison/handout.md)和[模拟测量记录](examples/comparison/readings.csv) |
| 用户提示词（原文） | `根据讲义和实验数据，写一份完整的实验报告，输出 PDF。` |
| 分组 | 左侧直接生成，右侧启用理化实验报告 Skill V8.3 |

| [直接生成 · 完整 PDF](examples/comparison/direct.pdf) | [启用 Skill · 完整 PDF](examples/comparison/skill.pdf) |
|:---:|:---:|
| [![直接生成版第 2 页](examples/comparison/direct.png)](examples/comparison/direct.pdf) | [![Skill 版第 2 页](examples/comparison/skill.png)](examples/comparison/skill.pdf) |

**装样三次，为什么有四条读数？** 第二次读完才发现比色皿上有水滴。擦干后没换液，吸光度从 0.448 降到 0.407。两份报告都保留了初读记录，用复读值计算，得到 **25.2 mg/L**。

直接生成版还讨论了三次装样的重复性，以及为什么这三次读数无法反映配液误差。Skill 版把重点放在水滴对结果的影响上，算出用初读值会高出约 0.85 mg/L，另附[一页裁贴图表](examples/comparison/figures.pdf)。如果要交手写报告，这一页可以直接打印。

[查看逐项对比与复算过程](examples/comparison/) · [怎样衡量实际省了多少时间](docs/evaluation.md)

## 工作原理

这次实验里，**“擦干后原皿复读，未换液”决定了哪三个数可以求平均**。判断这句话的含义要看实验记录。选好读数之后，拟合、反算和排版都可以交给程序。

1. **确定这次要写什么。** [SKILL.md](physical-chemistry-lab-report-v8/SKILL.md) 区分预习、续写和完整报告。已有预习稿时，保留已经写过的部分。
2. **根据实验选择规则。** Agent 按[分项说明](physical-chemistry-lab-report-v8/references/)核对样品、单位和测量条件，判断哪些读数可比、哪些现象值得讨论。
3. **计算一次，表、图和正文共用结果。** [Python 工具](physical-chemistry-lab-report-v8/scripts/)负责计算、绘图和排版，再比对报告和裁贴版中的图表。
4. **回到原件复核。** 从原始记录重新取数，检查讨论有没有解释本次实验。若漏看了“未换液”，即使两份 PDF 完全一致，也可能一起算错。

[设计与代码导读](docs/design.md) · [离线运行示例](examples/offline/) · [回归测试](tests/)
