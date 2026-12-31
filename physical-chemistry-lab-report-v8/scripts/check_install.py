"""Smoke-test the standalone skill in a temporary folder, without user data."""
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def main():
    for name in ("SKILL.md", "references/quant.md", "references/discussion.md",
                 "references/output.md", "references/tools.md", "scripts/brief.py"):
        if not (ROOT / name).is_file():
            raise SystemExit(f"技能目录不完整，缺少 {name}")
    try:
        import fitz
        import openpyxl
        import PIL.Image
        from lab import build, fit
        from labplot import plot
    except ImportError as error:
        raise SystemExit(f"{error}。请在当前 Python 环境安装 {ROOT / 'requirements.txt'}") from error

    fonts = Path("/usr/share/fonts")
    required = [fonts / "opentype/noto" / f"Noto{face}.ttc" for face in
                ("SerifCJK-Regular", "SansCJK-Regular", "SansCJK-Bold")]
    required.append(fonts / "truetype/dejavu/DejaVuSerif.ttf")
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise SystemExit("缺少中文排版所需的字体文件\n" + "\n".join(missing))

    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        x, y = [0, 1, 2], [0, 0.2, 0.4]
        plot(root / "curve.pdf", "浓度", "吸光度", [dict(x=x, y=y)], fit=fit(x, y))
        title = "实验报告安装检查"
        build(title, ["图 1 为模拟数据的拟合结果。", dict(fig="模拟标准曲线", src="curve.pdf", width_mm=130)],
              root / "out", root=root)
        for name in ("report.pdf", "figures.pdf"):
            with fitz.open(root / "out" / name) as pdf:
                if "模拟标准曲线" not in "".join(page.get_text() for page in pdf):
                    raise SystemExit(f"{name} 中文题注回读失败")
    print("通过：已生成并核对中文报告和独立图表 PDF。")


if __name__ == "__main__":
    main()
