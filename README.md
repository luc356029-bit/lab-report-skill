根据实验讲义和原始数据生成中文实验报告，支持预习报告、续写和完整报告。正式报告附带单独的图表 PDF，便于打印后贴进实验本。

---

## 效果展示

**实验一《晶体结构分析》**

选用兰州大学物理实验教学中心《X 射线衍射实验》中的真实实验讲义及对应的 2751 个测量数据点。

- [原始讲义](https://github.com/LZUSHihangZhang/experiment/blob/ab56b1738d0c47f57d4d8ec30f739c82e5d0e7ed/%E8%BF%91%E4%BB%A3%E7%89%A9%E7%90%86%E5%AE%9E%E9%AA%8C/XRD/%E6%8A%A5%E5%91%8A%E6%BA%90%E7%A0%81/%E5%8F%82%E8%80%83%E8%AE%B2%E4%B9%89/X%E5%B0%84%E7%BA%BF%E8%A1%8D%E5%B0%84%E5%AE%9E%E9%AA%8C%E8%AE%B2%E4%B9%89%EF%BC%8817%E5%B9%B48%E6%9C%88%E5%88%9D%E4%BF%AE%E6%94%B9%EF%BC%89%281%29.doc)
- [原始实验数据（XRD.xlsx）](https://github.com/LZUSHihangZhang/experiment/blob/ab56b1738d0c47f57d4d8ec30f739c82e5d0e7ed/%E8%BF%91%E4%BB%A3%E7%89%A9%E7%90%86%E5%AE%9E%E9%AA%8C/XRD/%E4%BB%A3%E7%A0%81%E4%B8%8E%E6%95%B0%E6%8D%AE/XRD.xlsx)

讲义要求从粉末衍射谱确定六方晶体的晶胞参数和各衍射线的晶面指数。

两组使用相同的模型和实验材料，分别在独立上下文中生成报告，仅一组使用 Skill V8.3。用户提示词相同：

> 根据讲义和实验数据，写一份实验一《晶体结构分析》的完整实验报告，输出 PDF。

| 直接生成 | 使用 Skill |
| :---: | :---: |
| [完整实验报告（PDF，3 页）](examples/xrd/direct.pdf) | [完整实验报告（PDF，4 页）](examples/xrd/skill.pdf) |

### 数据处理

| 直接生成 | 使用 Skill |
| :---: | :---: |
| [![直接生成的数据处理](examples/xrd/direct-data.png)](examples/xrd/direct.pdf) | [![Skill 生成的数据处理](examples/xrd/skill-data.png)](examples/xrd/skill.pdf) |

两份报告均完成 21 组衍射峰的指标化与晶胞参数计算。直接生成版增加了共同角偏移拟合及残差分析，数据分析更深入；Skill 版将原始峰位、晶面间距、拟合和代入过程按实验报告的形式呈现，便于手写和复算。

### 结果与讨论

| 直接生成 | 使用 Skill |
| :---: | :---: |
| [![直接生成的误差分析与结论](examples/xrd/direct-discussion.png)](examples/xrd/direct.pdf) | [![Skill 生成的结果与讨论](examples/xrd/skill-discussion.png)](examples/xrd/skill.pdf) |

直接生成版用删除弱峰、重新拟合的方式检验结果稳定性。Skill 版围绕弱峰是否应保留、低角与高角残差为何不同展开讨论，语言更接近学生书写的实验报告。

[查看完整对照条件与实验材料](examples/xrd/)

---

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

## 为什么做这个 Skill

让agent直接生成的实验报告常不如预期，需要花时间纠正，且总是在类似的地方反复出现问题，长期以往会重复消耗大量时间和精力。


本人设计该实验报告skill的初衷在于：依靠agent的帮助，花较短时间、尽可能少的人工投入成本，完成高质量、老师高评价的实验报告。


着重针对生成实验报告的输出形式和语言风格进行了处理。


[设计与代码](docs/design.md) · [实验示例](examples/) · [如何评估返工量](docs/evaluation.md) · [Skill 源文件](physical-chemistry-lab-report-v8/SKILL.md)
