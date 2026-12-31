# 理化实验报告 Skill

从实验讲义和原始记录生成中文实验报告。已有预习稿时保留原文，从数据处理接着写。图表另排一份 PDF，方便打印后贴进实验本。

[安装与使用](#安装与使用)　·　[两份报告对比](examples/titration/)　·　[工作原理](docs/design.md)　·　[离线示例](examples/offline/)

## 两项结果一高一低，原因都在标定吗？

同一瓶 NaOH，先用盐酸标定浓度（A），再测固体酸的摩尔质量（B）和食醋中乙酸的质量分数（C）。两份报告都算出固体酸的摩尔质量偏低 2.68%，乙酸的质量分数偏高 0.84%。**如果只改 NaOH 的标定浓度，两项结果能一起对上参考值吗？**

| [直接生成](examples/titration/direct.pdf) | [使用 Skill](examples/titration/skill.pdf) |
|---|---|
| ![三条滴定曲线叠在同一坐标系中](examples/titration/direct.png) | ![三组滴定共用横轴，逐组标出等量点](examples/titration/skill.png) |
| 第五节把三条曲线叠在一起，便于比较同一体积下的 pH。 | 第五节把曲线分开，沿同一体积轴对齐。三条曲线和 98 个读数另排成[一页裁贴稿](examples/titration/figures.pdf)。 |

**直接生成**　把三次滴定的取点误差都考虑进去，算出固体酸的摩尔质量可能在 188.6～209.0 g/mol 之间，乙酸质量分数在 4.82%～5.27% 之间。两个参考值都在各自的范围内。

**使用 Skill**　固定两份样品的等量点，反过来算。要使固体酸的摩尔质量与参考值吻合，碱浓度得是 **0.1578 mol/L**。要使乙酸含量与瓶签吻合，碱浓度得是 **0.1608 mol/L**。标定偏高能解释为什么一低一高，但只改这一个浓度，无法让两项结果同时吻合。

两名子代理使用 GPT-6.3 Astra · High，在独立会话中收到相同的[讲义摘要](examples/titration/handout.md)、[配套数据](examples/titration/readings.csv)和[六节提示词](examples/titration/prompt.txt)，仅一组启用 V8.3。材料来自普渡大学的 [Quantitative Titration](https://www.chem.purdue.edu/teacher/table_of_contents/pH%20meters/QU_TT.5.29.96.pdf)。

[第五、六节原文对比与复算过程](examples/titration/) · [另一个案例，Co²⁺ 分光光度测定](examples/cobalt/)

## 安装与使用

把这句话发给支持安装 Skill 和运行 Python 的 Agent 即可

```text
请按 https://raw.githubusercontent.com/luc356029-bit/lab-report-skill/main/docs/install.md 安装实验报告 Skill。
```

附上材料后，报告生成主要有三种形式：

1. 直接根据讲义生成预习报告
2. 在预习报告不变的基础上，提供实验数据，生成实验报告
3. 提供讲义和实验数据，直接生成实验报告

正式稿默认附一份可剪下贴进实验本的图表 PDF。内置排版工具在 Linux 和 Python 3.12 下验证，中文字体要求见[安装说明](docs/install.md)。

## 为什么做这个 Skill

让agent直接生成的实验报告常不如预期，需要花时间纠正，且总是在类似的地方反复出现问题，长期以往会重复消耗大量时间和精力。


本人设计该实验报告skill的初衷在于：依靠agent的帮助，花较短时间、尽可能少的人工投入成本，完成高质量、老师高评价的实验报告。


[设计与代码](docs/design.md) · [实验示例](examples/) · [如何评估返工量](docs/evaluation.md) · [Skill 源文件](physical-chemistry-lab-report-v8/SKILL.md)
