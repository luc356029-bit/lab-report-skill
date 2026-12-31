# 双通道液相原谱

限含可分离矢量图、样品 ID、单峰行和总计的中文仪器导出 PDF。适用 2～7 组同前缀短编号，依次为两通道，时间轴一致，信号刻度自零等距。仅当任务适合比较保留时间、峰面积、峰高及两种通道比，并需要两组峰形放大时用整套排版。另需定量、思考题或其他对象时可单取数据，走通用流程。

```sh
python -B scripts/lc.py inspect records.pdf > readings.json
python -B scripts/lc.py build records.pdf draft.json outdir
```

先看 readings.json。rows 按原图顺序每通道一行，依次为编号字符串、波长（nm）、保留时间字符串（min）、面积整数、高度整数、纵轴主刻度数组（mV）。按文字操作符分开连写数，以总计核对。对照 source 页码、原图和表头，核实通道配对、峰归属、刻度、单位及异常值。table 末两列按通道一除以二，分别给面积比和高度比，保留三位小数。不要把积分数值直接标作 mV。

取 draft 对象单独写 draft.json。title 为原题，purpose、principle、materials、steps、discussion 各填段落字符串数组，步骤每项一条，自动编号。可用 headings 覆盖六个带编号的小标题。intro 依次填引入图 1、表 1、图 2 的三个完整段落，含用途和引用。captions 同序填三个题名，编号自动加。example 填示算编号。zoom.ids 填两个编号，zoom.range 填能覆盖所选四峰的起止分钟，窗口宜占全程 3.5%～5%，按三等分可简洁标数。放大图共用等比倍率。若分列或刻度缺失，可在核实原件后加完整 rows，仍须逐行核对，原表冲突不强填。

成功生成 report.pdf 三页、figures.pdf 两页及内部 audit.json。首张写目的至步骤，第二张排全谱，第三张排表、示算、局部和讨论。溢出时核对提示，优先清除重复内容，确需更多篇幅就换版。失败时勿使用旧输出。最后按交付核验查看两份成品。
