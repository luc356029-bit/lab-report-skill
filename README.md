## 功能与设计理念

根据实验讲义和实验数据生成中文实验报告，支持预习、续写和完整报告。适用于分析化学、仪器分析、物理化学和大学物理等实验课程。

### 为什么做这个 Skill

让agent直接生成的实验报告常不如预期，需要花时间纠正，且总是在类似的地方反复出现问题，长期以往会重复消耗大量时间和精力。


本人设计该实验报告skill的初衷在于：依靠agent的帮助，花较短时间、尽可能少的人工投入成本，完成高质量、老师高评价的实验报告。


着重针对生成实验报告的输出形式和语言风格进行了处理。

## 效果展示

**实验一《晶体结构分析》**（兰州大学，[实验讲义](https://github.com/LZUSHihangZhang/experiment/blob/ab56b1738d0c47f57d4d8ec30f739c82e5d0e7ed/%E8%BF%91%E4%BB%A3%E7%89%A9%E7%90%86%E5%AE%9E%E9%AA%8C/XRD/%E6%8A%A5%E5%91%8A%E6%BA%90%E7%A0%81/%E5%8F%82%E8%80%83%E8%AE%B2%E4%B9%89/X%E5%B0%84%E7%BA%BF%E8%A1%8D%E5%B0%84%E5%AE%9E%E9%AA%8C%E8%AE%B2%E4%B9%89%EF%BC%8817%E5%B9%B48%E6%9C%88%E5%88%9D%E4%BF%AE%E6%94%B9%EF%BC%89%281%29.doc) · [实验数据](https://github.com/LZUSHihangZhang/experiment/blob/ab56b1738d0c47f57d4d8ec30f739c82e5d0e7ed/%E8%BF%91%E4%BB%A3%E7%89%A9%E7%90%86%E5%AE%9E%E9%AA%8C/XRD/%E4%BB%A3%E7%A0%81%E4%B8%8E%E6%95%B0%E6%8D%AE/XRD.xlsx)）

- 模型：两组相同；具体型号及推理档位未记录。
- 条件：相同材料、独立上下文，仅一组启用 Skill V8.3。
- 提示词：根据讲义和实验数据，写一份实验一《晶体结构分析》的完整实验报告，输出 PDF。

### 直接生成（[完整报告 PDF](examples/xrd/direct.pdf)）

[![直接生成：误差来源与结果检验、结论](examples/xrd/direct-discussion.png)](https://raw.githubusercontent.com/luc356029-bit/lab-report-skill/main/examples/xrd/direct-discussion.png)

### 使用 Skill（[完整报告 PDF](examples/xrd/skill.pdf)）

[![使用 Skill：结果与讨论](examples/xrd/skill-discussion.png)](https://raw.githubusercontent.com/luc356029-bit/lab-report-skill/main/examples/xrd/skill-discussion.png)

*点击图片可查看原尺寸。*

Skill 版更接近学生写给老师的实验报告：结合弱峰强度、峰位和角度残差解释结果；直接生成版的定量误差分析更深入。

## 实现方法

### 语言风格

- **写作思路分流**：由 Python 随机选取讨论的侧重点。异常数据侧重原因、影响或指标取舍；正常数据侧重测定结果、变化规律或理论检验。每类只将抽中的一种思路交给作者，不规定句式、段落顺序和结尾，避免套用固定框架。
- **实测数据驱动**：先比较本次有意义的读数，再引入能解释现象的原理。不按样品逐个填模板，也不机械罗列通用误差来源。例如，将“同一液体的沸点应当接近”具体化为“同一气压下，前三次测得的沸点只相差 0.2 ℃，换液后低了 3.1 ℃”。
- **句间承接**：上句提出实测现象，下句紧接着分析；减少插入式理论、抽象判断、强行过渡和段末重复总结。
- **控制表达分寸与篇幅**：实测事实直接写，只有原因不确定时才作限定。去除过度辩解、假想反驳和表格复读；每种计算示算一组，保留必要的实测依据。

### 输出形式

采用适合手抄和打印的实验报告版式。Python 工具处理计算、绘图、排版与文件核验，正式稿另附可裁贴的图表 PDF。图、表、算式使用同一批数据。

### 审查与迭代

由独立审读者以老师的视角检查语言和实验事实。优化过程中采用匿名对照和独立评审（包括 Gemini）；发现共性问题后修改 Skill，由新的作者使用相同原始材料重新生成，而非仅修改旧报告。

[详细设计](docs/design.md) · [讨论写作规则](physical-chemistry-lab-report-v8/references/discussion.md) · [Skill 源文件](physical-chemistry-lab-report-v8/SKILL.md)

## 安装与使用

把这句话发给支持安装 Skill 和运行 Python 的 Agent 即可

```text
请按 https://raw.githubusercontent.com/luc356029-bit/lab-report-skill/main/docs/install.md 安装实验报告 Skill。
```

附上材料后，报告生成主要有三种形式：

1. 直接根据讲义生成预习报告
2. 在预习报告不变的基础上，提供实验数据，生成实验报告
3. 提供讲义和实验数据，直接生成实验报告

正式稿默认附一份可剪下贴进实验本的图表 PDF。内置排版工具在 Linux 和 Python 3.12 下验证
