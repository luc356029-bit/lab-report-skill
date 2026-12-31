"""Recalculate the three Purdue titrations from the shared table. Standard library only."""
import csv
import hashlib
import json
from math import isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COLUMNS = ("A_pH", "B_pH", "C_pH")


def read_curves(path=ROOT / "readings.csv"):
    curves = {column: {} for column in COLUMNS}
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            volume = int(row["NaOH_mL"])
            for column, curve in curves.items():
                if row[column] == "":
                    continue
                if volume in curve:
                    raise ValueError(f"重复体积 {column} {volume}")
                curve[volume] = row[column]
    if [sorted(c) for c in curves.values()] != [list(range(n)) for n in (31, 31, 36)]:
        raise ValueError("请核对三组滴定的体积和读数")
    return curves


def midpoint(column, curve):
    """Use only adjacent observations and the midpoint of the largest rise."""
    points = {}
    for volume, raw in curve.items():
        # Verbatim entry in the printed table on page 12. No imputation.
        if (column, volume, raw) == ("A_pH", 2, "1306"):
            continue
        value = float(raw)
        if not isfinite(value) or not 0 <= value <= 14:
            raise ValueError(f"请复核本实验的 pH 记录 {column} {volume} mL")
        points[volume] = value
    rises = {v: points[v+1] - ph for v, ph in points.items() if v+1 in points}
    v = max(rises, key=rises.get)
    if rises[v] <= 0 or list(rises.values()).count(rises[v]) != 1:
        raise ValueError("未找到唯一的最大上升区间")
    return v + 0.5, rises[v]


def calculate(a, b, c):
    """Volumes in mL. Use unrounded values throughout."""
    base = 0.150 * 20.0 / a
    mass = 0.660 / (base * b / 1000)
    fraction = 100 * base * c / 1000 * 60.0 / 5.50
    return base, mass, fraction, 100 * abs(mass/204 - 1), 100 * abs(fraction/5.00 - 1)


def implied_base(b, c):
    """NaOH molarities needed to reproduce the two reference values."""
    return 0.660 / 204 / (b / 1000), 5.50 * 0.0500 / 60.0 / (c / 1000)


def reference_volumes(a):
    """Hold A fixed. Return expected titrant volumes for the two references."""
    base = 0.150 * 20.0 / a
    return 1000 * 0.660 / (204 * base), 1000 * 5.50 * 0.0500 / (60.0 * base)


def check_archive():
    manifest = json.loads((ROOT / "run.json").read_text(encoding="utf-8"))
    for name, digest in manifest["sha256"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"文件与归档不符 {name}")


if __name__ == "__main__":
    check_archive()
    curves = read_curves()
    print("原表 A 组 2 mL 记录", curves["A_pH"][2])
    ends = []
    for column, curve in curves.items():
        ve, rise = midpoint(column, curve)
        ends.append(ve)
        print(f"{column}  {len(curve)} 条记录，最大相邻升幅 {rise:.2f}，中点 {ve:.1f} mL")
    a, b, c = ends
    cb, cc = implied_base(b, c)
    print(f"分别反推 NaOH 浓度 {cb:.7f}、{cc:.7f} mol/L")
    print(f"分别对应 A 组体积 {3/cb:.4f}、{3/cc:.4f} mL")
    for concentration in (cb, cc):
        _, mass, fraction, *_ = calculate(3.00 / concentration, b, c)
        print(f"代回两项结果  {concentration:.7f} mol/L  {mass:.2f} g/mol  {fraction:.2f}%")
    b_ref, c_ref = reference_volumes(a)
    print(f"固定 A 后反推 B、C 参考体积 {b_ref:.6f}、{c_ref:.6f} mL")
    print(f"B 距突跃区下限 {b - 0.5 - b_ref:.6f} mL")
    for label, low, high in (("B / (g/mol)", calculate(a-0.5, b+0.5, c)[1],
                              calculate(a+0.5, b-0.5, c)[1]),
                             ("C / %", calculate(a+0.5, b, c-0.5)[2],
                              calculate(a-0.5, b, c+0.5)[2])):
        print(f"允许标定和样品取点同时变化时 {label}  {low:.6f} – {high:.6f}")
    print("体积 / mL    NaOH / (mol/L)    酸 / (g/mol)    乙酸 / %    B、C 百分差 / %")
    for volumes in (ends, (18.6, 20.4, 28.5), (a-0.5, b, c), (a+0.5, b, c)):
        print(*volumes, *(f"{x:.6f}" for x in calculate(*volumes)))
