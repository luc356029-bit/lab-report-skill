# 安装理化实验报告 Skill

供接到安装请求的 Agent 使用。只需安装 [physical-chemistry-lab-report-v8](https://github.com/luc356029-bit/lab-report-skill/tree/main/physical-chemistry-lab-report-v8) 这一个目录。当前版本为 V8.3。

## 1. 安装到当前 Agent

优先用宿主自带的 Skill 安装器，指定以下来源。

- 仓库 `https://github.com/luc356029-bit/lab-report-skill.git`
- 分支 `main`
- 子目录 `physical-chemistry-lab-report-v8`

若安装器只能接受本地目录，可在临时目录中浅克隆仓库，将上述子目录完整复制到宿主识别的用户技能目录。保留目录名和内部结构，确认 `SKILL.md` 位于该子目录的第一层。已有同名安装时先比较内容，保留本地修改。宿主不支持持久安装时，说明可用范围。

## 2. 检查运行环境

在**安装后的技能目录**运行以下命令。使用 Agent 执行任务时可复用的 Python 环境，已满足依赖时跳过第一条。仓库在 Linux 和 Python 3.12 下验证。

```bash
python -m pip install -r requirements.txt
python -B scripts/check_install.py
```

检查程序只用临时模拟数据。它绘制一条曲线，生成一份中文报告和一份裁贴图表，再核对图表和中文题注。临时文件随检查结束清理。

内置排版程序按 Linux 路径查找字体。Ubuntu 可通过 `fonts-noto-cjk` 和 `fonts-dejavu-core` 提供所需字体，双通道液相专用排版还需要 `fonts-liberation`。检查失败时按报错补齐缺项，在同一环境重试。其他系统可使用带这些字体的 Linux 环境。

## 3. 确认能调用

检查宿主能否发现 `physical-chemistry-lab-report-v8`。向用户说明安装位置和中文 PDF 检查结果。若需开启新会话才能发现技能，说明这一步。若只能读到规则，无法运行 Python，也请说明。

可以用一句话试用，随附本次讲义和实验记录即可。

> 根据讲义和实验数据，写一份完整的实验报告，输出 PDF。

[返回项目首页](../README.md)
