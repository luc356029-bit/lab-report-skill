"""Simulated calibration. All prose is fixed so the PDF and calculation can be tested offline."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "physical-chemistry-lab-report-v8" / "scripts"))

from lab import build, fit, interp, num, sig, table
from labplot import plot

TITLE = "分光光度法测定样液浓度（模拟实验）"
FRONT = [
    dict(h="一、实验目的"),
    "用标准曲线测定样液中待测物的质量浓度。",
    dict(h="二、实验原理"),
    "在一定浓度范围内，波长和光程固定时，溶液的吸光度与待测物的质量浓度成正比。"
    "用系列标准液的读数拟合直线 $A=kc+b$，由稀释液的吸光度求出浓度，再按稀释倍数换算原液浓度。"
    "其中 $k$ 为斜率，$b$ 为截距。",
    dict(h="三、仪器与试剂"),
    "分光光度计、1 cm 比色皿、5 mL 单标线移液管、25 mL 容量瓶。已配好的系列标准液、样液和水。",
    dict(h="四、实验步骤"),
    dict(steps=[
        "将波长调至 510 nm，以水为参比调零。按浓度由低到高依次测定各标准液的吸光度，"
        "换液时用下一份溶液润洗比色皿，擦净透光面，保持放入方向一致。",
        "用移液管移取 5.00 mL 样液至 25 mL 容量瓶，加水定容，摇匀。在相同条件下测定并记录稀释液的吸光度。",
    ]),
]


def run(out):
    out = Path(out).resolve()
    build(TITLE, FRONT, out / "prelab", prelab=True)
    records = table(HERE / "standards.csv")
    x = [num(r["c_mg_L"]) for r in records]
    y = [num(r["A"]) for r in records]
    sample = json.loads((HERE / "sample.json").read_text(encoding="utf-8"))
    a = num(sample["absorbance"])
    v, total = num(sample["aliquot_mL"]), num(sample["final_mL"])
    if not 0 < v <= total:
        raise ValueError("核对移取体积和定容体积")
    line = fit(x, y)
    diluted = line.inverse(a)
    original = diluted * total / v
    plot(out / "curve.pdf", r"质量浓度 $c$ / (mg·L$^{-1}$)", "吸光度 $A$",
         [dict(x=x, y=y)], fit=line, xy=("c", "A"), r2=True, size=(145, 76))
    k, b = line.slope, line.intercept
    local = interp(y, x, a)
    i = next(i for i in range(len(x)-1) if y[i] <= a <= y[i+1])
    difference = abs(diluted - local)
    if sig(original, 3) != sig(local * total / v, 3):
        raise ValueError("两种算法的差异已影响报告值，需重新分析模拟数据")
    back = [
        dict(h="五、数据处理"),
        dict(text="将表 1 中的吸光度对质量浓度作图，用最小二乘法拟合直线（图 1）。", keep=True),
        dict(table="标准液的吸光度", head=[r"质量浓度 $c$ / (mg·L$^{-1}$)", "吸光度 $A$"],
             rows=[[r["c_mg_L"], r["A"]] for r in records]),
        dict(fig="标准曲线", src="curve.pdf", width_mm=136),
        f"拟合方程为 $A={k:.5g}c{b:+.5g}$。稀释液的吸光度为 {a:.3f}，代入得",
        dict(eq=rf"c=\frac{{{a:.3f}-({b:.5g})}}{{{k:.5g}}}={diluted:.4f}\ \mathrm{{mg/L}}"),
        "按定容体积和移取体积之比换算，原液的质量浓度为",
        dict(eq=rf"c_0=c\times\frac{{{total:.2f}}}{{{v:.2f}}}={sig(original,3)}\ \mathrm{{mg/L}}"),
        dict(h="六、结果与讨论"),
        f"稀释液的吸光度介于 {x[i]:.2f} 和 {x[i+1]:.2f} mg/L 两份标准液之间。"
        f"用这两点作线性内插，得到 {local:.4f} mg/L，与全部标准点的拟合结果相差 {difference:.4f} mg/L。"
        f"按三位有效数字计，两种方法所得原液浓度均为 {sig(original,3)} mg/L。",
    ]
    build(TITLE, back, out / "continued", root=out, front=out / "prelab/prelab.pdf")
    build(TITLE, FRONT + back, out / "direct", root=out)
    print(f"c = {diluted:.6f} mg/L, c0 = {original:.6f} mg/L")
    return original


if __name__ == "__main__":
    run(HERE / "out")
