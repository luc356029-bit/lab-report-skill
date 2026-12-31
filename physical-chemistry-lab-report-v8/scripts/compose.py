"""Compose A4 reports and detachable figure sheets from one UTF-8 draft."""
import argparse
import hashlib
import json
import re
import string
from functools import lru_cache
from io import BytesIO
from pathlib import Path

import fitz
from fontTools import subset
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

W, H = fitz.paper_size("a4")
M, TOP, BOTTOM = 50, 44, 48
LINE = W - 2*M


def font_data(name, chars):
    # A compact TrueType subset avoids the CID/GID mismatch in CJK CFF collections.
    path = Path("/usr/share/fonts/opentype/noto") / f"Noto{name}.ttc"
    font = TTFont(path, fontNumber=2) if path.exists() else TTFont(
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf")
    if "CFF " in font:
        # Draw just the glyphs we need. The layout engine places runs itself,
        # so the CJK collection's unrelated language and shaping tables are unused.
        cmap = font.getBestCmap()
        keep = {ord(c):cmap[ord(c)] for c in sorted(set(chars+string.printable)) if ord(c) in cmap}
        order = list(dict.fromkeys([".notdef", *keep.values()]))
        glyphs, out = font.getGlyphSet(), {}
        for g in order:
            pen = TTGlyphPen(glyphs)
            glyphs[g].draw(Cu2QuPen(pen, 1.0, reverse_direction=True))
            out[g] = pen.glyph()
        tt = FontBuilder(font["head"].unitsPerEm)
        tt.setupGlyphOrder(order)
        tt.setupCharacterMap(keep)
        tt.setupGlyf(out)
        metrics = font["hmtx"].metrics
        tt.setupHorizontalMetrics({g:metrics[g] for g in order})
        tt.setupHorizontalHeader(ascent=font["hhea"].ascent, descent=font["hhea"].descent)
        tt.setupNameTable({k:font["name"].getDebugName(i) for k, i in
                           zip(("familyName","styleName","fullName","psName"), (1,2,4,6))})
        tt.setupOS2()
        tt.setupPost()
        font.close()
        font = tt
    else:
        opt = subset.Options()
        opt.layout_features = []
        opt.drop_tables.append("FFTM")
        sub = subset.Subsetter(options=opt)
        sub.populate(text=chars+string.printable)
        sub.subset(font)
    buf = BytesIO()
    font.save(buf)
    return buf.getvalue()


@lru_cache(None)
def math_pdf(expr, size):
    from matplotlib import rc_context
    from matplotlib.font_manager import FontProperties
    from matplotlib.mathtext import math_to_image
    if not expr.strip() or "$" in expr or re.search(r"[\u3400-\u9fff]", expr):
        raise ValueError(f"公式内请用 MathText，中文放到公式外：{expr!r}")
    buf = BytesIO()
    with rc_context({"mathtext.fontset":"stix", "pdf.fonttype":42}):
        depth = math_to_image(f"${expr}$", buf, prop=FontProperties(size=size), format="pdf")
    return fitz.open("pdf", buf.getvalue()), depth


class Builder:
    def __init__(self, data, root):
        self.root, self.parts, self.items = root, fitz.open(), []
        self.count = {"fig":0, "table":0}
        chars = json.dumps(data, ensure_ascii=False) + "图表0123456789.　 "
        self.fonts = {}
        for k, name in (("Song","SerifCJK-Regular"),("Hei","SansCJK-Bold"),("Alt","Fallback")):
            b = font_data(name, chars)
            self.fonts[k] = fitz.Font(fontbuffer=b), b
        self.title = self.text(data["title"], 18, bold=True, center=True)
        self.header = self.text(data["title"], 12, bold=True, center=True)
        self.block("title", self.title, keep=True)
        for i, block in enumerate(data["blocks"], 1):
            try:
                self.add(block)
            except Exception as e:
                raise ValueError(f"第 {i} 块 {str(block)[:60]} → {e}") from e

    def page(self):
        p = self.parts.new_page(width=LINE, height=H)
        for k, (_, b) in self.fonts.items():
            p.insert_font(fontname=k, fontbuffer=b)
        return p

    def text(self, s, size=12, width=LINE, bold=False, center=False, indent=0, hang=0):
        """Measure first. Return (height, drawing function) for delayed placement."""
        rows = []
        if not str(s).strip():
            raise ValueError("空白文本或单元格，缺测值请写 — 并注明含义")
        for para in str(s).splitlines():
            if para.count("$") % 2:
                raise ValueError(f"公式的 $ 未配对：{para}")
            tokens = []
            for word in re.findall(r"\$[^$]*\$|[+−-]?[A-Za-z0-9]+(?:[.·-][A-Za-z0-9]+)*|.", para):
                if word.startswith("$"):
                    pdf, d = math_pdf(word[1:-1], size+1)
                    r = pdf[0].rect
                    t = [pdf, "", r.width+3, r.height-d, d]
                else:
                    key = "Hei" if bold else "Song"
                    if not self.fonts[key][0].has_glyph(ord(word[0])):
                        key = "Alt"
                    f = self.fonts[key][0]
                    if not all(f.has_glyph(ord(c)) for c in word):
                        raise ValueError(f"缺字 {word!r}，检查字体或改用公式")
                    t = [word, key, f.text_length(word, fontsize=size), .86*size, .23*size]
                tokens.append(t)
            left = indent
            while tokens:
                row, used = [], 0
                while tokens and used + tokens[0][2] <= width-left+.01:
                    used += tokens[0][2]
                    row.append(tokens.pop(0))
                if not row:
                    raise ValueError(f"单项超出可用宽度 {width-left:.1f} pt，请分行或调整列宽")
                while tokens and len(row)>1 and (str(tokens[0][0]) in "，。；！？、）】》”％："
                        or str(row[-1][0]) in "（【《“"):
                    used -= row[-1][2]
                    tokens.insert(0, row.pop())
                while tokens and tokens[0][0]==" ":
                    tokens.pop(0)
                asc, desc = max(t[3] for t in row), max(t[4] for t in row)
                rows.append((row, (width-used)/2 if center else left, asc, desc))
                left = hang
        space = .50*size if size>=12 else .33*size
        def draw(page, x, y):
            for row, dx, a, d in rows:
                pos, y = x+dx, y+a+space/2
                # Batch contiguous text, preserving the measured positions of math.
                runs = []
                for v, key, w, _, dep in row:
                    if key and runs and runs[-1][1]==key:
                        runs[-1][0] += v
                        runs[-1][2] += w
                    else:
                        runs.append([v,key,w,dep])
                for v, key, w, dep in runs:
                    if key:
                        page.insert_text((pos,y), v, fontname=key, fontsize=size)
                    else:
                        page.show_pdf_page(v[0].rect + (pos+1.5,y+dep-v[0].rect.height)*2, v)
                    pos += w
                y += d+space/2
        return sum(a+d+space for _, _, a,d in rows), draw

    def block(self, kind, part, keep=False, meta=None):
        height, draw = part
        if height > H-TOP-BOTTOM:
            raise ValueError(f"{kind} 高 {height:.1f} pt，超出一页，调整内容分组或图宽")
        p = self.page()
        draw(p,0,0)
        self.items.append(dict(kind=kind, id=p.number, height=height, keep=keep, **(meta or {})))

    def table(self, b):
        head, rows = b["head"], b["rows"]
        n = len(head)
        ws = b.get("widths", [1]*n)
        if not n or not rows or len(ws)!=n or min(ws)<=0 or any(len(row)!=n for row in rows):
            raise ValueError("检查表头、数据行、正数列宽权重的列数")
        ws = [LINE*w/sum(ws) for w in ws]
        cells = []
        for i,row in enumerate([head]+rows):
            if any(t is None for t in row):
                raise ValueError("缺测值请写 — 并注明含义")
            line = [self.text(t,10.5,w-8,bold=i==0,center=True) for w,t in zip(ws,row)]
            cells.append((max(h for h,_ in line)+7,line))
        def draw(p,x,y):
            p.draw_line((x,y),(LINE,y),width=1)
            for i,(height,row) in enumerate(cells):
                x = 0
                for (h,put),w in zip(row,ws):
                    put(p,x+4,y+(height-h)/2)
                    x += w
                y += height
                if i==0 or i==len(cells)-1:
                    p.draw_line((0,y),(LINE,y),width=.55 if i==0 else 1)
        return sum(h for h,_ in cells), draw

    def figure(self, b, available, info):
        path = self.root / b["src"]
        raw = path.read_bytes()
        info.update(src=b["src"], sha256=hashlib.sha256(raw).hexdigest())
        pdf = path.suffix.lower()==".pdf"
        if pdf:
            src, pg = fitz.open("pdf",raw), b.get("page",1)-1
            if not 0<=pg<len(src):
                raise ValueError("PDF 页码从 1 开始且不能越界")
            if src[pg].rotation:
                src[pg].remove_rotation()
            r = fitz.Rect(b.get("clip",src[pg].rect))
            if r.is_empty or not src[pg].rect.contains(r):
                raise ValueError(f"裁切框须在 {src[pg].rect} 内")
            info.update(page=pg+1,clip=list(r))
        else:
            if "clip" in b or "page" in b:
                raise ValueError("仅 PDF 支持 page 和 clip")
            pix = fitz.Pixmap(raw)
            r = fitz.Rect(0,0,pix.width,pix.height)
        w = b.get("width_mm",LINE*25.4/72)*72/25.4
        if not 0<w<=LINE+.01 or available<30:
            raise ValueError("图宽应在 0 至 174.6 mm 之间，检查图题和注释长度")
        w = min(w, available*r.width/r.height)
        h = w*r.height/r.width
        info["width_mm"] = round(w*25.4/72,2)
        if not pdf:
            info["dpi"] = round(72*r.width/w,2)
            if b.get("generated") and info["dpi"]<300:
                raise ValueError("自制位图不足 300 dpi，请提高分辨率或改用矢量 PDF")
        def draw(p,x,y):
            x = (LINE-w)/2
            dest = fitz.Rect(x,y,x+w,y+h)
            if pdf:
                p.show_pdf_page(dest,src,pg,clip=r)
            else:
                p.insert_image(dest,stream=raw)
        return h, draw

    def add(self,b):
        if isinstance(b,str):
            return self.block("text",self.text(b,indent=24))
        kind, = set(b) & {"steps","h","eq","table","fig","text","qa"}
        v = b[kind]
        if kind=="steps":
            if not isinstance(v,list) or not v:
                raise ValueError("steps 应为非空数组")
            for i,t in enumerate(v,1):
                self.block("step",self.text(f"{i}.  {t}",hang=19))
        elif kind=="h":
            self.block(kind,self.text(v,14,bold=True),keep=True)
        elif kind=="eq":
            self.block(kind,self.text(f"${v}$",14,center=True))
        elif kind=="text":
            self.block(kind,self.text(v,indent=24),keep=b.get("keep",False))
        elif kind=="qa":
            q,a = v
            self.block(kind,self.text(q,bold=True),keep=True)
            self.block("answer",self.text(a,indent=24))
        else:
            self.count[kind] += 1
            label = ("表" if kind=="table" else "图")+f" {self.count[kind]}　{v}"
            info = dict(caption=label)
            cap = self.text(label,11.5,center=True,bold=True)
            note = [self.text(b["note"],10)] if b.get("note") else []
            available = H-TOP-BOTTOM-self.header[0]-cap[0]-sum(h+5 for h,_ in note)-34
            parts = [cap,self.table(b)] if kind=="table" else [self.figure(b,available,info),cap]
            parts.extend(note)
            def draw(p,x,y):
                for h,put in parts:
                    put(p,0,y+3)
                    y += h+5
            self.block(kind,(sum(h+5 for h,_ in parts),draw),meta=info)

    def save(self,out,prelab=False,front=None):
        if front and prelab:
            raise ValueError("续写与预习不能同时启用")
        out.mkdir(exist_ok=True,parents=True)
        figures = [it for it in self.items if "caption" in it]
        if not prelab and not figures:
            raise ValueError("没有图表，无法生成裁贴版，请检查输入")
        jobs = [("prelab",self.items)] if prelab else [("report",self.items),("figures",figures)]
        for name, items in jobs:
            doc = fitz.open()
            if front and name=="report":
                with fitz.open(front) as before:
                    doc.insert_pdf(before)
                items = items[1:]   # title already present on the front pages
            y = H
            for i,it in enumerate(items):
                j = i
                while items[j]["keep"]:
                    j += 1
                    if j==len(items):
                        raise ValueError("标题或 keep 后缺少正文")
                gap = 13 if name=="figures" else 7
                need = sum(t["height"]+gap for t in items[i:j+1])-gap
                if y+need > H-BOTTOM:
                    p = doc.new_page(width=W,height=H)
                    y = TOP
                    if name=="figures":
                        for key, (_, font) in self.fonts.items():
                            p.insert_font(fontname=key, fontbuffer=font)
                        self.header[1](p,M,TOP-10)
                        y += self.header[0]+10
                        p.draw_line((M,y-10),(W-M,y-10),width=.5)
                    p.insert_font(fontname="Song",fontbuffer=self.fonts["Song"][1])
                    p.insert_textbox((M,H-34,W-M,H-10),str(len(doc)),fontsize=10,fontname="Song",align=1)
                if y+need > H-BOTTOM:
                    raise ValueError(f"{name} 第 {i+1} 块及相邻内容放不下一页，请分段或调整尺寸")
                clip = fitz.Rect(0,0,LINE,it["height"])
                p.show_pdf_page(clip+(M,y,M,y),self.parts,it["id"],clip=clip)
                it[name] = dict(page=len(doc),box=list(clip+(M,y,M,y)))
                y += it["height"]+gap
            doc.save(out/f"{name}.pdf",garbage=4,deflate=True)
        (out/"layout.json").write_text(json.dumps(self.items,ensure_ascii=False,indent=2),encoding="utf-8")


if __name__=="__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("draft",type=Path)
    ap.add_argument("outdir",type=Path)
    ap.add_argument("--prelab",action="store_true",help="只排预习正文，无需图表")
    ap.add_argument("--front",type=Path,help="续写直接复制原预习页，草稿 blocks 只给后文")
    args = ap.parse_args()
    try:
        Builder(json.loads(args.draft.read_text(encoding="utf-8")),args.draft.parent).save(args.outdir,prelab=args.prelab,front=args.front)
    except Exception as exc:
        ap.error(f"{type(exc).__name__}：{exc}")
