"""Check a finished continuation against its original, separately paginated prelab PDF."""
import argparse
import fitz


def check(prelab, report):
    with fitz.open(prelab) as before, fitz.open(report) as after:
        if not len(before) or len(after) <= len(before):
            raise SystemExit("需有独立预习页及后续正文页，混排稿请逐段核对。")
        for index, page in enumerate(before):
            other = after[index]
            a, b = page.get_text(), other.get_text()
            if not a.strip() or "\ufffd" in a:
                raise SystemExit(f"第 {index+1} 页文本层不可靠，请核对原页。")
            if a != b:
                offset = next((i for i, pair in enumerate(zip(a, b)) if pair[0] != pair[1]),
                              min(len(a), len(b)))
                raise SystemExit(f"第 {index+1} 页首个差异位于字符 {offset+1}。"
                                 f"原稿 {a[offset:offset+22]!r}，续稿 {b[offset:offset+22]!r}")
            if page.rect != other.rect or page.get_pixmap(dpi=150).samples != other.get_pixmap(dpi=150).samples:
                raise SystemExit(f"第 {index+1} 页打印图像不同，请核对图形、公式和版面。")
        print(f"前 {len(before)} 页文字与 150 dpi 打印图像均一致。")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("prelab")
    cli.add_argument("report")
    args = cli.parse_args()
    check(args.prelab, args.report)
