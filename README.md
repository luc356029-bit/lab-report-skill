# 理化实验报告 Skill

从实验讲义和原始记录生成中文实验报告。已有预习稿时保留原文，从数据处理接着写。图表另排一份 PDF，方便打印后贴进实验本。

[安装与使用](#安装与使用)　·　[两份报告对比](examples/cobalt/)　·　[工作原理](docs/design.md)　·　[离线示例](examples/offline/)

## 同一组实验数据，两份报告

用普渡大学公开的 [Co²⁺ 分光光度测定讲义](https://www.chem.purdue.edu/teacher/table_of_contents/Spectronic%20Educator/VISCO.pdf)及其配套数据，比较 **GPT-6.3 Astra · High** 直接生成和启用 V8.3 的结果。两个子代理各开独立会话，拿到相同的[讲义摘要](examples/cobalt/handout.md)、[数据表](examples/cobalt/records.md)和[提示词](examples/cobalt/prompt.txt)。

[直接生成 PDF](examples/cobalt/direct.pdf)　·　[使用 Skill PDF](examples/cobalt/skill.pdf)　·　[裁贴图表 PDF](examples/cobalt/figures.pdf)

两份报告都算出原液浓度约为 **0.481 mol/L**。区别出现在一次反常的稀释上。总体积从 5 mL 增至 6 mL，吸光度却只从 1.1340 降到 1.120。哪一次读数更值得复查？

![两份报告第 3 页的原文，分别用相邻两次和全部五次读数分析稀释异常](examples/cobalt/preview.webp)

**数据处理**　直接生成版在表 3 列出各次稀释倍数。Skill 版多算了吸光度与总体积的乘积 AV，同一份原液逐次加水，在线性范围内这个量应近似不变。

**结果与讨论**　直接生成版算出第二次的预期读数，指出两次测量不一致。Skill 版用后四次测量作参照，发现第一次的 AV 明显偏低。对另一条未标明样品的仪器读数，直接生成版更谨慎，先交代了比较成立的条件。

[第五、六节逐项对比与独立复算 →](examples/cobalt/)

## 安装与使用

把下面这句话发给支持安装 Skill 和运行 Python 的 Agent。

```text
请按 https://raw.githubusercontent.com/luc356029-bit/lab-report-skill/main/docs/install.md 安装理化实验报告 Skill，并运行自检。
```

上传附件后，按实验进度选一句即可。

| 附件 | 提示词 |
|---|---|
| 讲义 | 按讲义写预习报告，写到实验步骤。 |
| 预习稿、实测记录 | 保留预习稿原文，从数据处理开始续写。 |
| 讲义、实测记录 | 按附件写完整实验报告，输出 PDF。 |

课程有指定格式、评分细则或额外思考题时，一并附上。内置排版工具在 Linux 和 Python 3.12 下验证，字体与依赖见[安装说明](docs/install.md)。

## 为什么做这个 Skill

每次让大模型重写报告，都得从头核对改动。先前已经手抄的实验步骤有没有变？换了一个读数，表格、曲线和代入式有没有一起更新？讨论里说有误差，依据是哪次测量？

这些问题每次实验都会遇到。Skill 把能重复检查的部分交给程序，复用预习页，让图表和算式共用一组数据，再比对两份 PDF 的印刷内容。写讨论时，Agent 根据这次实验的测量条件选择对照，说明哪些读数会影响结论。

[设计与代码](docs/design.md) · [实验示例](examples/) · [如何评估返工量](docs/evaluation.md) · [Skill 源文件](physical-chemistry-lab-report-v8/SKILL.md)
