# 理化实验报告 Skill

**把讲义和数据交给 Agent，少花时间来回改稿**。

我用大模型写实验报告时，经常要为同样的问题改好几轮。比如，图已经画好了，正文却没提这张图说明了什么。某次读数明显偏高，讨论里只写了“可能存在操作误差”。这次改好了，下次换个实验，还得从头提醒。

于是我把这些反复提的要求写成了一个 Skill。希望每次只用一句话，就能拿到一份值得老师给高分的报告。比如，老师可以从原始读数一步步复算出结果，也能从讨论里看出哪组数据支持了对异常现象的解释。

## 安装与使用

把下面这句话发给支持安装 Skill 和运行 Python 的 Agent。

```text
请按 https://raw.githubusercontent.com/luc356029-bit/lab-report-skill/main/docs/install.md 安装实验报告 Skill。
```

安装后，附上讲义和实验数据，用下方示例里的提示词即可。只写预习报告时，给讲义就够了。已有预习稿也可以一起上传，Agent 会保留前文，从数据处理接着写。

## 同一份实验，两份报告

**实验三　分光光度法测定饮料中色素的含量**　·　[实验讲义](examples/comparison/handout.md)　·　[实验数据（模拟）](examples/comparison/readings.csv)

两份报告均由 GPT-6 在独立的 Codex 会话中生成，使用相同的讲义、数据和提示词。

> 根据讲义和实验数据，写一份完整的实验报告，输出 PDF。

| 直接生成 · 第 2 页 | 使用实验报告 Skill V8.3 · 第 2 页 |
| :---: | :---: |
| [![直接生成的报告第 2 页，含标准曲线、浓度计算和讨论](examples/comparison/direct.png)](examples/comparison/direct.pdf) | [![启用 Skill 的报告第 2 页，含标准曲线、浓度计算和讨论](examples/comparison/skill.png)](examples/comparison/skill.pdf) |
| [完整报告 PDF](examples/comparison/direct.pdf) | [完整报告 PDF](examples/comparison/skill.pdf) · [裁贴图表 PDF](examples/comparison/figures.pdf) |

<details>
<summary>安装说明与项目文档</summary>

- [安装和环境检查](docs/install.md) · [Skill 源文件](physical-chemistry-lab-report-v8/SKILL.md)
- [计算、绘图和排版](docs/01-automation.md) · [如何检验改稿效果](docs/02-evaluation.md)
- [离线运行示例与测试](examples/README.md)

</details>
