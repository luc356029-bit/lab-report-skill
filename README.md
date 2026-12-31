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

| [直接生成](examples/xrd/direct.pdf) | [使用 Skill](examples/xrd/skill.pdf) |
| :---: | :---: |
| [![直接生成的结果与讨论节选](examples/xrd/direct-discussion.png)](examples/xrd/direct.pdf) | [![Skill 生成的结果与讨论节选](examples/xrd/skill-discussion.png)](examples/xrd/skill.pdf) |

Skill 版更贴合学生实验报告的格式和语言风格；直接生成版的定量误差分析更深入。

## 实现方法

- **写作规则**：针对实验报告各部分制定写作要求，尤其是数据处理、结果与讨论的逻辑和语言风格。
- **Python 工具**：负责数据计算、绘图、报告排版和裁贴图表生成。
- **核验与迭代**：通过原始记录复算、独立审读和回归测试，发现问题后修改通用规则或工具。

[设计与代码](docs/design.md) · [Skill 源文件](physical-chemistry-lab-report-v8/SKILL.md)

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
