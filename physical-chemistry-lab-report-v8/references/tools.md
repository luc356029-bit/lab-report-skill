# 从原件到两份 PDF

优先在独立工作目录写一份短 Python 稿，以 `PYTHONPATH="技能绝对路径/scripts" python -B make.py` 运行。按需要导入，简单记录可直接读。读数先按原件核对，派生值只算一次，表、图、算例和正文引用同一变量。以下是接口示例，按题选择，非固定报告结构。

```python
from lab import table, num, fit, sample, combine, sig, interp, build
from labplot import plot
rows = table('data.csv')
x = [num(r['x']) for r in rows]
y = [num(r['y']) for r in rows]
f = fit(x,y)
plot('line.pdf','横轴量 / 单位','纵轴量 / 单位',[dict(x=x,y=y)],fit=f)
blocks = [dict(h='一、目的'),'……',dict(steps=['……']),
          dict(h='五、数据处理'),'……',
          dict(table='读数',head=['横轴量 / 单位','纵轴量 / 单位'],
               rows=[[str(r['x']),str(r['y'])] for r in rows]),
          dict(fig='关系曲线',src='line.pdf',width_mm=155),
          dict(eq=rf'y={f.slope:.5g}x{f.intercept:+.5g}'),
          dict(qa=['题目','回答'])]
build('讲义原题',blocks)
```

- table 返回字典行，header=False 返回列表行。CSV 默认逗号，TSV 默认制表符，可指定 sep='space'（多空格，不能有空字段）、encoding、skip 跳过前几行。xlsx 多表指定 sheet='表名'，公式和错误值须回原件复算，补查格式中的单位、百分数和编号前导零。PDF 表用 page=页码、index=该页表序，均从 1 计，逐格核实错列和连字。扫描件、混合记录、合并单元格或复杂版式另行读取。空缺不按零，num 只读有限数字。
- fit(x,y) 为带截距等权最小二乘，返回 slope、intercept、r2、n、lo、hi。f.inverse(响应) 按横轴范围检查反算，仍需查实际响应范围、残差、单位和适用条件。interp(x,y,目标横坐标) 在严格单调横坐标上分段线性插值，拒绝越界。作图看 [plots.md](plots.md)。
- sample(独立重复值) 返回 n、mean、sd、ua。传 limit=矩形分布半宽或 ub=已知标准不确定度时另有 ub、u。combine((灵敏系数,标准不确定度),...) 只合成独立分量。sig(值,有效位数) 返回定点显示文本，整数末零有歧义时另用科学记数，零值按分辨力标位数。修约不参与后续运算。
- build 默认从当前目录取图，生成 out/report.pdf 和 out/figures.pdf，自动核验并输出 out/proof/overview.png 和逐页图，不重复运行 proof。预习加 prelab=True。续写仅当前稿为独立正文页、无须在图表册重复收录的前置图表时传 front='原预习.pdf'，标题仍填原题，blocks 只给后文，自动接页及核对前文。复杂图表、公式、版面选项见 [compose.md](compose.md)。
