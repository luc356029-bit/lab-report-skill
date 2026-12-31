# 安装与验证

理化实验报告 V8.3 需要能读取附件、运行 Python 和访问本地字体的 Agent。以下步骤既可交给 Agent 执行，也可手动完成。

## 1. 安装 Skill

用当前 Agent 的 Skill 安装器选择以下仓库和子目录。

| 项目 | 值 |
|---|---|
| 仓库 | `https://github.com/luc356029-bit/lab-report-skill.git` |
| 分支 | `main` |
| 安装目录 | [physical-chemistry-lab-report-v8](../physical-chemistry-lab-report-v8/) |

手动安装时，先获取项目。

```bash
git clone --depth 1 https://github.com/luc356029-bit/lab-report-skill.git
```

将仓库中的 `physical-chemistry-lab-report-v8` 整个目录复制到 Agent 识别的技能目录，保持 [SKILL.md](../physical-chemistry-lab-report-v8/SKILL.md)、`references/` 和 `scripts/` 的相对位置。已有安装时先比较内容，保留本地修改。目录名中的 v8 是调用名，具体版本见入口文件。

## 2. 配置 PDF 环境

内置排版工具使用 Linux 字体路径，已在 Python 3.12 下验证。Ubuntu 缺少字体时可运行

```bash
sudo apt-get update
sudo apt-get install -y fonts-noto-cjk fonts-dejavu-core fonts-liberation
```

在**安装后的技能目录**打开 Agent 实际执行任务的 Python 环境，运行

```bash
python -m pip install -r requirements.txt
python -B scripts/check_install.py
```

自检用临时数据绘制曲线，生成中文报告和一份裁贴图表，并回读题注。输出“已生成并核对中文报告和独立图表 PDF”表示这条排版路径可用。使用双通道色谱专用工具还需要 Liberation 字体。

## 3. 试用

确认 Agent 能发现 `physical-chemistry-lab-report-v8`。需要重启会话或只能临时调用时，向使用者说明安装位置、生效范围和自检结果。

可以用公开的[模拟讲义](../examples/comparison/handout.md)和[测量记录](../examples/comparison/readings.csv)试写一次。把两个文件放进新会话，输入

```text
使用理化实验报告 Skill，根据附件写一份完整的实验报告，输出 PDF。
```

打开报告，确认曲线和计算式可读，再核对裁贴版是否包含相同的表格与图。只想测试 Python 程序时可运行[离线示例](../examples/offline/)。

[返回首页](../)
