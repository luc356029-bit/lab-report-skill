"""Render both PDFs and check deterministic publication errors. Do not score the prose."""
import argparse, hashlib, json, re
from pathlib import Path
import fitz

def verify_peak_table(root, result):
    """Read back the printed table and recompute ratios. Still check the extraction against the original."""
    from decimal import Decimal, ROUND_HALF_UP
    evidence=json.loads((root/'audit.json').read_text())
    if not all(k in evidence for k in ('rows','waves_nm','zoom')): return
    rows=evidence['rows']
    expected={}
    for a,b in zip(rows[::2],rows[1::2]):
        def div(i):
            return str((Decimal(a[i])/Decimal(b[i])).quantize(Decimal('0.001'),rounding=ROUND_HALF_UP))
        expected[a[0]]=list(map(str,[*a[2:5],*b[2:5],div(3),div(4)]))
    for name,facts in result['files'].items():
        found=[]
        with fitz.open(root/(name+'.pdf')) as pdf:
            for p in pdf:
                for block in p.get_text('dict',flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)['blocks']:
                    vals=[s['text'].strip() for line in block['lines'] for s in line['spans'] if s['size']>=7]
                    if len(vals)!=9 or vals[0] not in expected: continue
                    if vals[1:]!=expected[vals[0]] or vals[0] in found:
                        result['errors'].append([name,'表内数值或行重复 '+vals[0]])
                    else: found.append(vals[0])
        if list(expected)!=found:
            result['inspect'].append([name,'回读未逐行匹配，查版面或漏行 '+str(found)])
        facts['verified_rows']=found
        print(name,'与取数记录和重算结果相符的行数',len(found),'/',len(expected))

def overview(preview, result):
    """Make a labelled contact sheet without changing the individual page renders."""
    from PIL import Image, ImageDraw, ImageFont
    labels = [f'{name}-{n+1}' for name, f in result['files'].items() for n in range(f['pages'])]
    cols = min(3, len(labels))
    if not cols:
        return
    rows = (len(labels) + cols - 1)//cols
    w = max(96, min(1584//cols, 6000//rows*2//3))
    h = round(w*1.42)+24
    sheet = Image.new('RGB', (cols*w, rows*h), '#dde2e8')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    for i,label in enumerate(labels):
        x,y = i%cols*w, i//cols*h
        draw.text((x+6,y+4),label,fill='#12314b',font=font)
        with Image.open(preview/(label+'.png')) as src:
            src.thumbnail((w-10,h-25),Image.Resampling.LANCZOS)
            sheet.paste(src,(x+(w-src.width)//2,y+20))
    sheet.save(preview/'overview.png')


def compare_blocks(root, items, result):
    """Compare final PDF regions in block-local coordinates, not the input assets."""
    from PIL import Image, ImageChops, ImageFilter
    def render(page, box):
        # Align origins before rasterizing. Skip boundary pixels affected by clipping.
        transform = fitz.Matrix(2,0,0,2,-2*box.x0,-2*box.y0)
        pix = page.get_pixmap(matrix=transform, clip=box, alpha=False)
        image = Image.frombytes('RGB', (pix.width,pix.height), pix.samples)
        return image.crop((1-pix.x,1-pix.y,round(2*box.width)-1-pix.x,round(2*box.height)-1-pix.y))

    def different(a,b):
        # Check local colour ranges in both directions; tolerate anti-aliasing and
        # a one-pixel displacement. Do not average a missing digit across the page.
        diff = ImageChops.difference(a,b)
        bbox = diff.point(([0]*48+[255]*208)*3).getbbox()
        if not bbox:
            return False
        x,y,r,t = bbox
        clip = (max(0,x-1),max(0,y-1),min(a.width,r+1),min(a.height,t+1))
        a,b = a.crop(clip),b.crop(clip)
        for first,second in ((a,b),(b,a)):
            delta = ImageChops.subtract(first,second.filter(ImageFilter.MaxFilter(3)))
            neg = ImageChops.subtract(second.filter(ImageFilter.MinFilter(3)),first)
            r,g,b2 = ImageChops.lighter(delta,neg).split()
            if sum(ImageChops.lighter(r,ImageChops.lighter(g,b2)).histogram()[48:]) >= 4:
                return True
        return False

    matched = result['matched_blocks'] = []
    with fitz.open(root/'report.pdf') as report, fitz.open(root/'figures.pdf') as figures:
        for item in items:
            cap = item['caption']
            parts = []
            for name,doc in (('report',report), ('figures',figures)):
                rec = item.get(name) or {}
                n = rec.get('page')
                if not isinstance(n,int) or not 1<=n<=len(doc):
                    result['errors'].append([name,'缺少排版记录或页码越界 '+cap])
                    break
                page = doc[n-1]
                pos = f'{name}-{n}'
                coords = rec.get('box')
                if not isinstance(coords,list) or len(coords)!=4 or not all(isinstance(c,(int,float)) for c in coords):
                    result['errors'].append([pos,'缺少有效图表框 '+cap])
                    break
                box = fitz.Rect(coords)
                if min(box.width,box.height)<3 or not page.rect.contains(box):
                    result['errors'].append([pos,'图表框无效或越界 '+cap])
                    break
                img = render(page,box)
                if all(lo>=250 for lo,hi in img.getextrema()):
                    result['errors'].append([pos,'图表区域空白 '+cap])
                    break
                parts.append((pos,img))
            else:
                (pa,a),(pb,b) = parts
                if a.size!=b.size or different(a,b):
                    result['errors'].append([pa+' / '+pb,'两版图表尺寸或印刷内容有差异，核对 '+cap])
                else:
                    matched.append(cap)
    print('实际渲染一致的图表',len(matched),'/',len(items))


def check(root,prelab=False):
    preview = root / 'proof'
    preview.mkdir(exist_ok=True)
    result = {'errors': [], 'inspect': [], 'files': {}}
    def flag(key, where, what):
        result[key].append([where, what])
    for name in (['prelab'] if prelab else ['report','figures']):
        pdf = root / (name+'.pdf')
        facts = result['files'][name] = dict(sha256=hashlib.sha256(pdf.read_bytes()).hexdigest(),
                                             pages=0, captions=[], mentions=[])
        with fitz.open(pdf) as doc:
            facts['pages'] = len(doc)
            fonts = set()
            for p in doc:
                at = f'{name}-{p.number+1}'
                a,b = sorted([p.rect.width,p.rect.height])
                if abs(a-595.28)>1 or abs(b-841.89)>1:
                    flag('errors',at,'纸张尺寸不是 A4')
                pix = p.get_pixmap(dpi=120,alpha=False)
                pix.save(preview/(at+'.png'))
                if pix.color_topusage()[0] > .9998:
                    flag('errors',at,'近乎空页')
                for f in p.get_fonts():
                    if f[0] not in fonts and not doc.extract_font(f[0])[3]:
                        flag('inspect',at,'字体未嵌入，检查原图和字形 '+f[3])
                    fonts.add(f[0])
                txt=p.get_text()
                if any(x in txt for x in ('\ufffd','\x00','□','TODO','{{','待填写','待补充','[占位]')):
                    flag('inspect',at,'检查缺字或未完成的文本')
                for s in txt.splitlines():
                    caption=re.match(r'^\s*([图表]) *(\d+)\s{1,}(.+)',s)
                    if caption and ('　' in s or re.match(r'^\s*[图表] *\d+  ',s)):
                        facts['captions'].append(caption[1]+caption[2]+' '+re.sub(r'\s+','',caption[3]))
                    else:
                        for cat,start,end in re.findall(r'([图表])\s*(\d+)(?:\s*[–—~～至-]\s*(?:图|表)?\s*(\d+))?',s):
                            end=int(end or start)
                            if int(start)<=end<int(start)+100:
                                facts['mentions'].extend(cat+str(i) for i in range(int(start),end+1))
    r=next(iter(result['files'].values()))
    if not prelab and (not r['captions'] or r['captions']!=result['files']['figures']['captions']):
        flag('inspect','pair','两份题注的识别或顺序有差异，逐项核对')
    for caption in r['captions']:
        if caption.split(' ')[0] not in r['mentions']:
            flag('inspect','prelab' if prelab else 'report','检查正文引用 '+caption)
    if not prelab and (root/'audit.json').is_file(): verify_peak_table(root,result)
    layout=root/'layout.json'
    if layout.is_file():
        items = [i for i in json.loads(layout.read_text()) if isinstance(i,dict) and 'caption' in i]
        if not prelab:
            if not items:
                flag('errors','pair','排版记录中缺少图表')
            else:
                if len({item['caption'] for item in items}) != len(items):
                    flag('errors','pair','排版记录包含重复的图表题注')
                if any(len(f['captions'])!=len(items) for f in result['files'].values()):
                    flag('inspect','pair','识别的图表数量与排版记录不符，核对遗漏或误读')
                compare_blocks(root,items,result)
        else:
            for item in items:
                if not 1<=item.get('prelab',{}).get('page',0)<=r['pages']:
                    flag('errors','prelab','缺少排版记录 '+str(item['caption']))
    overview(preview,result)
    (preview/'checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(' / '.join(f"{k} {v['pages']} 页" for k,v in result['files'].items()), '预览在',preview)
    for k in ('errors','inspect'):
        print(k,len(result[k]),*result[k][:12])
    return bool(result['errors'])

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('--prelab',action='store_true',help='核验单份预习 PDF')
    args=ap.parse_args()
    raise SystemExit(check(args.root,prelab=args.prelab))
