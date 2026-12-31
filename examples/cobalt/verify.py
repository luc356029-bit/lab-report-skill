"""Recalculate the Purdue Co(II) example from the tables given to both writers."""
import hashlib
import json
import re
from math import fsum, isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def tables(path):
    blocks = re.findall(r"(?m)(?:^\|[^\n]+\|\n?)+", path.read_text(encoding="utf-8"))
    data = [[[float(x) for x in row.strip("|").split("|")]
             for row in block.splitlines()[2:]] for block in blocks]
    if [len(rows) for rows in data] != [9, 5, 5]:
        raise ValueError("请核对三张表格的行数")
    for rows, n in zip(data, (2, 4, 3)):
        if any(len(row) != n or not all(isfinite(x) for x in row) for row in rows):
            raise ValueError("列数或数据异常")
    return data


def calculate(path=ROOT / "records.md"):
    scan, calibration, dilution = tables(path)
    wavelength, peak = max(scan, key=lambda pair: pair[1])
    if any(abs(c - 0.150 * (6 - i) / 5) > 1e-10 for i, c, _, _ in calibration):
        raise ValueError("标准液浓度与配制体积不符")
    # The handout requires a straight line constrained to pass through zero.
    ca = fsum(c * a for _, c, a, _ in calibration)
    cc = fsum(c * c for _, c, _, _ in calibration)
    slope = ca / cc
    if slope <= 0:
        raise ValueError("斜率异常")
    eligible = [(v, water, a) for v, water, a in dilution
                if v > 0 and water >= 0 and v + water >= 3 and 0.3 <= a <= 0.5]
    if len(eligible) != 1:
        raise ValueError("需单独判断满足讲义条件的配液记录")
    v, water, absorbance = eligible[0]
    factor = (v + water) / v
    volumes = [stock + added for stock, added, _ in dilution]
    av = [total * row[2] for total, row in zip(volumes, dilution)]
    predicted_second = av[0] / volumes[1]
    residuals = [a - c * slope for _, c, a, _ in calibration]
    mean_a = fsum(row[2] for row in calibration) / len(calibration)
    r2 = 1 - fsum(x**2 for x in residuals) / fsum((row[2] - mean_a)**2 for row in calibration)
    return dict(wavelength=wavelength, peak=peak, slope=slope, sum_ca=ca, sum_cc=cc,
                residuals=residuals, r2=r2, av=av, predicted_second=predicted_second,
                transmission=[100 * 10 ** (-a) for _, _, a, _ in calibration],
                dilution_transmission=[100 * 10 ** (-a) for _, _, a in dilution],
                absorbance=absorbance, factor=factor, diluted=absorbance / slope,
                original=absorbance / slope * factor)


def verify_files():
    record = json.loads((ROOT / "run.json").read_text(encoding="utf-8"))
    for name, digest in record["sha256"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"文件已变化 {name}")


if __name__ == "__main__":
    verify_files()
    result = calculate()
    print(("扫描最高点  {wavelength:.0f} nm，A = {peak:.3f}\n"
           "过原点斜率  {sum_ca:.5f} / {sum_cc:.5f} = {slope:.7f} L/mol\n"
           "以均值为基准的 R²  {r2:.6f}\n"
           "从首次读数推算的第二次吸光度  {predicted_second:.3f}\n"
           "入选读数  A = {absorbance:.3f}，稀释倍数 {factor:.6f}\n"
           "稀释液  {diluted:.7f} mol/L，原液估计值 {original:.7f} mol/L").format(**result))
    for field, label in (("av", "各次 AV / mL"), ("residuals", "标准液残差"), ("transmission", "标准液透光率 / %"),
                         ("dilution_transmission", "试稀释透光率 / %")):
        print(label, *(f"{x:.5f}" for x in result[field]))
