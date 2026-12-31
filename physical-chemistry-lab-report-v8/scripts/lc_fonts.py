"""Embed only the used Simplified Chinese glyphs as TrueType for consistent PDF rendering."""
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
import fitz
import string
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
def convert(f,path):
 unitsPerEm=f['head'].unitsPerEm
 fb=FontBuilder(unitsPerEm,isTTF=True)
 fb.setupGlyphOrder(f.getGlyphOrder())
 fb.setupCharacterMap(f.getBestCmap())
 glyphs=f.getGlyphSet()
 ttf={}
 for k in f.getGlyphOrder():
  tt=TTGlyphPen(glyphs)
  pen=Cu2QuPen(tt,max_err=unitsPerEm/988.49,reverse_direction=True)
  glyphs[k].draw(pen)
  ttf[k]=tt.glyph()
 fb.setupGlyf(ttf)
 fb.setupHorizontalMetrics(f['hmtx'].metrics)
 fb.setupHorizontalHeader(ascent=f['hhea'].ascent,descent=f['hhea'].descent)
 fb.setupNameTable(dict(familyName=f['name'].getDebugName(1),styleName=f['name'].getDebugName(2),fullName=f['name'].getDebugName(4),psName=f['name'].getDebugName(6)))
 fb.setupOS2(sTypoAscender=f['OS/2'].sTypoAscender,sTypoDescender=f['OS/2'].sTypoDescender,usWinAscent=f['OS/2'].usWinAscent,usWinDescent=f['OS/2'].usWinDescent)
 fb.setupPost()
 fb.save(path)

def load_fonts(text, temp):
    fonts = {}
    for key, face in [('ct','Serif-Regular'), ('cb','Sans-Bold'), ('cs','Sans-Regular')]:
        name, weight = face.split('-')
        ttc = f'/usr/share/fonts/opentype/noto/Noto{name}CJK-{weight}.ttc'
        out = str(Path(temp) / f'{key}.ttf')
        with TTFont(ttc, fontNumber=2) as font:
            sub = subset.Subsetter(options=subset.Options(layout_features=[]))
            sub.populate(text=text + string.printable)
            sub.subset(font)
            convert(font, out)
        fonts[key] = fitz.Font(fontfile=out), out
    for key, face in [('la','Serif-Regular'),('li','Serif-Italic'),('sa','Sans-Regular'),('sb','Sans-Bold')]:
        out=f'/usr/share/fonts/truetype/liberation/Liberation{face}.ttf'
        fonts[key]=fitz.Font(fontfile=out),out
    return fonts
