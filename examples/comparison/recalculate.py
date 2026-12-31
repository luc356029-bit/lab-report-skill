"""Independent arithmetic check for the published 630 nm example (Python 3.10+)."""
import csv
from pathlib import Path
from statistics import fmean, linear_regression, stdev

RECORDS = Path(__file__).with_name("readings.csv")
DILUTION = 25.00 / 5.00  # handout.md, step 1


def calculate(path=RECORDS):
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    by_name = {row["样品"]: row for row in rows}
    standards = [f"标准液{i}" for i in range(1, 6)]
    first, initial, repeat, third = samples = [
        "稀释液第1次", "稀释液第2次", "稀释液第2次复读", "稀释液第3次"
    ]
    if len(by_name) != len(rows) or set(by_name) != set(standards + samples):
        raise ValueError("请核对五份标准液和四条样品记录的编号")
    if (by_name[initial]["记录"] != "读数后发现透光面有水滴"
            or by_name[repeat]["记录"] != "擦干透光面后原皿复读，未换液"):
        raise ValueError("复读条件有变，请重新判断哪些读数可用")

    a = {name: float(row["吸光度"]) for name, row in by_name.items()}
    x = [float(by_name[name]["标准液质量浓度(mg/L)"]) for name in standards]
    slope, intercept = linear_regression(x, [a[name] for name in standards])

    def concentration(mean):
        diluted = (mean - intercept) / slope
        if not min(x) <= diluted <= max(x):
            raise ValueError("样品超出校准区间")
        return diluted * DILUTION

    # Same cell, same filling. Replace the second reading only in the calculation.
    selected = (a[first], a[repeat], a[third])
    mean = fmean(selected)
    other_mean = fmean((a[first], a[initial], a[third]))
    result, other = concentration(mean), concentration(other_mean)
    return dict(slope=slope, intercept=intercept, mean=mean, result=result,
                rsd=100 * stdev(selected) / mean, other=other,
                delta=other - result, percent=100 * (other - result) / result)


if __name__ == "__main__":
    print(("拟合方程  A = {slope:.5f}c {intercept:+.5f}\n"
           "采用复读  平均吸光度 {mean:.3f}，原液 {result:.5f} mg/L，三次装样 RSD {rsd:.2f}%\n"
           "采用初读  原液 {other:.5f} mg/L\n"
           "两者之差  {delta:+.5f} mg/L（{percent:+.2f}%）").format(**calculate()))
