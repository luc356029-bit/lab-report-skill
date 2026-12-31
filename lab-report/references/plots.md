# 矢量作图

把技能的 scripts 加入 Python 搜索路径，图与草稿放同一目录。按讲义选坐标、单位、测点和误差定义。例中 f 是由同一组 x、y 算出的直线拟合结果。

~~~python
from labplot import plot
plot('curve.pdf', r'浓度 $c$ / (mg·L$^{-1}$)', '吸光度 $A$',
     [dict(x=x, y=y, label='标准液')], fit=f, xy=('c','A'), digits=5, r2=True)
# 在 blocks 加入 {"fig":"标准曲线","src":"curve.pdf","width_mm":155}
~~~

- 每组必填 x、y。可加 label、xerr、yerr（误差棒半长）、mode（默认 points，连续曲线用 line，折线带点用 both，按输入顺序连线）。多组放在同一列表。连续曲线保留每个采样点。用 xticks、yticks 分别指定刻度序列，保留全范围。图例在坐标轴下方，可传 legend_cols=1。
- 无拟合省略 fit。顶层 fit 仅用于首组，亦可每组单传 fit 和 xy。对象提供 slope、intercept，方程用 xy 指定的横、纵符号（MathText，不包美元号），digits 控制系数有效数字上限。仅在本组横坐标范围画线。可用 r2=True 追加决定系数，多组长方程可设 legend_cols=1。正文用同一系数和倍率。
- 需标每点坐标时加 coords=('.2f','.3f')，分别指定横纵格式。多组密集坐标先用 size=(170,150) 留出引线位置，按实际精度设置坐标小数位。图中坐标可适度修约，保留表中核算精度。推荐先用 coords=('.3g','.3f') 试排，长标签优先加大画布并检查印刷字号。若挤压，组内传 offsets={0:(15,-20)}（点序从零，向右、向上为正，单位 pt），或传 size=(170,115) 调整画布毫米数。逐图看标注、引线、误差棒、轴与图例，再按印刷要求复核。过密或需特殊坐标时自行绘图，保留全部要求。
