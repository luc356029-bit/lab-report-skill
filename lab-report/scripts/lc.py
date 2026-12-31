"""Read single-peak, paired-channel LC printouts. Keep the original tagged vector figures."""
import argparse
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
import json
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import fitz
import numpy as np
from lc_fonts import load_fonts

W,H=595.276,841.89
M=52
L=W-2*M
DRAFT=dict(title="",purpose=[""],principle=[""],materials=[""],steps=[""],
           intro=["","",""],captions=["","",""],discussion=[""],example="",
           zoom=dict(ids=["",""],range=[None,None]))

def check(ok,why):
    if not ok:
        raise ValueError(why)

def ratio(a,b):
    return str((Decimal(a)/Decimal(b)).quantize(Decimal('.001'),rounding=ROUND_HALF_UP))

def aligned(values):
    return len(values)>1 and all(math.isclose(v, values[0]+i*(values[1]-values[0]),abs_tol=1e-6)
                                 for i,v in enumerate(values))

def text_lines(pg):
    # A single PDF text line can interleave Chinese and Latin spans. Keep the
    # source text operators for numeric fields and the glyph order for IDs.
    lines=defaultdict(list)
    for s in pg.get_texttrace():
        chars=s['chars']
        if chars:
            lines[round(chars[0][2][1],2)].append(chars)
    for y,groups in sorted(lines.items()):
        fields=[''.join(chr(c[0]) for c in cs).strip() for cs in sorted(groups,key=lambda g:g[0][2][0])]
        text=''.join(chr(c[0]) for c in sorted(sum((list(g) for g in groups),[]),key=lambda c:c[2][0]))
        yield y,fields,text.replace(' ','')

def figure(src,pieces,idx,obj,blank=False):
    if blank:
        obj=re.sub(rb'\bBT\b.*?\bET\b',b'',obj,flags=re.S)
    pieces.insert_pdf(src,from_page=idx,to_page=idx)
    x=pieces.get_new_xref()
    pieces.update_object(x,'<< >>')
    pieces.update_stream(x,b'0.1 w\nq\n'+obj+b'\nQ\n')
    pieces[-1].set_contents(x)
    return pieces[-1]

def read_plot(pg):
    lines=list(text_lines(pg))
    def one(pattern):
        hits=[m for _,_,s in lines if (m:=re.search(pattern,s))]
        check(len(hits)==1,'图内字段缺失或重复 '+pattern)
        return hits[0]
    full=one(r'样品ID[:：](.+)').group(1)
    match=one(r'Ch(\d+)(\d{3})nm')
    channel,nm=map(int,match.groups())
    check(channel in [1,2],'通道编号不匹配')
    top=next(y for y,f,_ in lines if 'mV' in f)
    axes=[f[:-1] for y,f,t in lines if f[-1]=='min']
    check(len(axes)==1,'缺少 min 时间轴')
    xs=list(map(float,axes[0]))
    check(aligned(xs) and xs[1]>xs[0],'时间刻度不等距')
    limits=[xs[0],round(xs[-1]+xs[1]-xs[0],8)]
    paths=pg.get_drawings()
    curves=[d for d in paths if len(d['items'])>30]
    check(len(curves)==1,'未识别单条原谱曲线')
    rect=curves[0]['rect']
    x0=rect.x0
    # The graph frame and labeled time ticks must agree about the plotted span.
    check(390<rect.width<416 and top-.5<rect.y0 and rect.y1<top+19,'原图大小或曲线位置异常')
    ticks=sorted([r.y0 for d in paths if 1<(r:=d['rect']).width<1.2 and r.height==0
                  and abs(r.x1-x0)<.15 and top<r.y0<top+19],reverse=True)
    check(2<=len(ticks)<=8 and abs(ticks[0]-top-17)<2,'无法定位信号主刻度')
    # Read x labels by their centers independently of the curve width.
    xt=[(s['bbox'][0]+s['bbox'][2])/2 for s in pg.get_texttrace()
        if s['chars'] and abs(s['chars'][0][2][1]-top-20)<.35 and chr(s['chars'][0][0]).isdigit()]
    check(len(xt)==len(xs) and all(abs(x-x0-rect.width*i/len(xs))<.5 for i,x in enumerate(xt)),
          '时间轴与原图坐标不一致')
    ys=[]
    for tick in ticks:
        vals=[int(t) for y,f,t in lines if abs(y-tick-.5)<.23 and t.isdigit()]
        ys.append(vals[0] if len(vals)==1 else None)
    return dict(full=full,nm=nm,channel=channel,top=top,ticks=ticks,x0=x0,span=rect.width,
                time=limits,signal=ys)

def extract(src,pieces,manual):
    streams=[]
    blocks=[]
    for pg in src:
        check(not pg.rotation,'不支持旋转页')
        streams.extend((pg.number,o) for o in re.findall(rb'/Figure\b.*?\bBDC\b(.*?)\bEMC\b',pg.read_contents(),re.S))
        for y,f,t in text_lines(pg):
            if re.match(r'样品ID[:：]',t):
                blocks.append([])
            if blocks:
                blocks[-1].append((pg.number+1,f,t))
    check(len(streams)==len(blocks) and 4<=len(streams)<=14 and len(streams)%2==0,
          '需要 2 至 7 组双通道矢量原谱，按图一一对应样品 ID')
    plots=[read_plot(figure(src,pieces,*arg)) for arg in streams]
    matches=[re.fullmatch(r'(.*?)(\d+)',p['full']) for p in plots]
    check(all(matches) and len({m[1] for m in matches})==1,'样品前缀不统一或缺编号')
    waves=[p['nm'] for p in plots[:2]]
    check(len(set(waves))==2,'两通道波长重复')
    if manual is not None:
        check(len(manual)==len(plots),'rows 应按原谱顺序逐通道填写')
    rows=[]
    audit=[]
    for i,(plot,b,m) in enumerate(zip(plots,blocks,matches)):
        sid=m[2]
        check(1<=len(sid)<=4 and plot['channel']==1+i%2 and plot['nm']==waves[i%2]
              and plot['time']==plots[0]['time'] and b[0][2].endswith(plot['full'])
              and b[0][0]==streams[i][0]+1,'原图顺序、通道、编号或横轴范围不符')
        if i%2:
            check(sid==rows[-1][0],'两通道样品不一致')
        else:
            check(sid not in [r[0] for r in rows],'样品编号重复')
        heads=[j for j,(_,f,t) in enumerate(b) if '峰号保留时间面积高度' in t]
        totals=[j for j,(_,f,t) in enumerate(b) if t.startswith('总计')]
        check(len(heads)==len(totals)==1 and heads[0]<totals[0],'积分表或总计缺失')
        peaks=[j for j in range(heads[0]+1,totals[0]) if len(b[j][1])>=3 and b[j][1][0].isdigit()]
        check(len(peaks)==1 and b[peaks[0]][1][0]=='1','非单峰积分表')
        pg,peak,_=b[peaks[0]]
        total=b[totals[0]][1]
        vals=peak[1:4]
        ok=len(vals)==3 and vals[1:]==total[1:3] and all(v.isdigit() for v in vals[1:])
        signal=plot['signal']
        if manual is not None:
            code,nm,rt,a,h,scale=manual[i]
            check(code==sid and nm==plot['nm'],'手录样品或波长与原记录不符')
            check(len(scale)==len(signal) and all(x is None or x==y for x,y in zip(signal,scale)),
                  '手录刻度与原图不符')
            check(float(rt)==float(vals[0]) and all(''.join(v for v in f if v.isdigit())==str(a)+str(h)
                  for f in (peak[2:],total[1:])), '手录数字与原始行或总计不符')
            check(not ok or [str(a),str(h)]==vals[1:],'手录分列与原始列不符')
            signal=plot['signal']=scale
        else:
            check(ok,'本行与总计无法确认分列，请按文档提供 rows 或改用通用流程')
            rt,a,h=vals
        check(None not in signal and aligned(signal) and signal[0]==0 and 0<signal[-1]<10000,
              '需确认零起点的等距信号刻度，检查 rows')
        check(plot['time'][0]<=float(rt)<=plot['time'][1] and re.fullmatch(r'\d+(\.\d{1,5})?',str(rt))
              and all(re.fullmatch(r'[1-9]\d{0,8}',str(n)) for n in (a,h)),'时间或峰值范围异常')
        rt,a,h=vals[0],int(a),int(h)
        rows.append([sid,plot['nm'],rt,a,h,signal])
        audit.append(dict(sample=plot['full'],plot_page=streams[i][0]+1,peak_page=pg,
                          total_page=b[totals[0]][0],peak=peak,total=total,channel=plot['channel']))
    table=[]
    for first,second in zip(rows[::2],rows[1::2]):
        table.append([first[0],*first[2:5],*second[2:5],ratio(first[3],second[3]),ratio(first[4],second[4])])
    evidence=dict(waves_nm=waves, time_min=plots[0]['time'],rows=rows,table=table,source=audit,
                  columns='编号，两波长各自的保留时间、面积、高度，面积比，高度比。比值均为第一通道除以第二通道。')
    return evidence,plots,streams

def width(t,s,f='ct'):return fonts[f][0].text_length(str(t),fontsize=s)
def put(x,y,t,s=11.8,f='ct',ali='l',k=0):
 t=str(t)
 if not t:return x
 w=width(t,s,f);x-={'c':.5,'r':1,'l':0}[ali]*w
 for c in t:
  check(fonts[f][0].has_glyph(ord(c)) or c==' ','字体缺字 '+c)
 check(x>=M-6 and x+w<=W-M+6 and (y<793 or y==814 and s==10),f'第 {p.number+1} 页溢出，检查 {t[:20]} ({x:.1f}, {y:.1f})')
 shape.insert_text((x,y),t,fontsize=s,fontname=f,fontfile=fonts[f][1],color=(k,k,k))
 return x+w
def line(x,y,u,v,h=.6,k=0):
 shape.draw_line((x,y),(u,v))
 shape.finish(width=h,color=(k,k,k))
def unit(t,s=12.1,b='ct',a='la'):
 tokens=[]
 for w in re.findall(r'[A-Za-z0-9]+(?:[.～][A-Za-z0-9]+)*(?: [a-zA-Z]+)?|.',t):
  f=a if w.isascii() else b
  if w==' ':f=a
  tokens.append((w,f,width(w,s,f)))
 return tokens
def row(x,y,t,s=12.1,b='ct',a='la',ali='l',k=0):
 tokens=unit(t,s,b,a)
 x-=sum(r[2] for r in tokens)*dict(l=0,c=.5,r=1)[ali]
 f0='';buf=''
 for w,f,wid in tokens:
  if f!=f0 and buf:x=put(x,y,buf,s,f0,k=k);buf=''
  f0=f;buf+=w
 return put(x,y,buf,s,f0,k=k)
def para(y,t,sz=12.1,sp=22.3,step='',indent=True,limit=L,margin=M):
 ix=margin;first=2*sz if indent else 0
 if step:
  put(margin+sz*.1,y,step+'.',sz,'sb')
  ix+=sz*1.62;first=0;limit-=sz*1.62
 tokens=unit(t,sz)
 count=0
 while tokens:
  it=[];ww=0
  while tokens and (ww+tokens[0][2]<=limit-first+.001 or tokens[0][0] in '，。、；）！》”？：'):
   a=tokens.pop(0); ww+=a[2];it.append(a)
  check(it,'不间断长串超出版心')
  if it[-1][0] in '（《“':
   a=it.pop();ww-=a[2];tokens.insert(0,a)
  while it and it[-1][0]==' ':it.pop()
  while tokens and tokens[0][0]==' ':tokens.pop(0)
  check(it,'段首含空白或长串')
  extra=(limit-first-sum(r[2] for r in it))/max(1,len(it)-1) if tokens or ww>limit-first else 0
  if extra>1.4:extra=0
  check(extra>-1.5,'行末标点过密，调整措辞')
  x=ix+first
  for w,f,wid in it:x=put(x,y,w,sz,f)+extra
  first=0;y+=sp;count+=1
 return y
def head(y,t):
 put(M,y,t,14.5,'cb')
 return y+25
def page(n,fig=False):
 global p,shape
 if len(D): shape.commit()
 p=D.new_page(width=W,height=H)
 shape=p.new_shape()
 if fig:
  put(W/2,42,title,12.2,'cb','c')
  line(M,53,W-M,53,.55,.40)
 put(W/2,814,n,10,'sa','c',.35)

def start():
 page(1)
 size=min(18.2,L/width(title,1,'cb'))
 check(size>=15,'标题过长')
 put(W/2,64,title,size,'cb','c')
 y=103
 for n,key in enumerate(FRONT):
  y=head(y+(13 if n else 0),headings[n])
  for k,text in enumerate(draft[key]):
   if n==3:
    y=para(y,text,step=str(k+1))+6
   else:
    y=para(y+(2 if k and n==1 else 0),text)

def original(y):
 wid=406
 x0=133
 for j,plot in enumerate(plots):
  m=j//2
  dx=plot['x0']
  r=wid/plot['span']
  top=plot['top']
  ticks=plot['ticks']
  yy=y+m*87+(j%2)*34
  b=fitz.Rect(dx-6.8,top-10.5,dx+plot['span']+1.4,top+21)
  dest=fitz.Rect(x0+(b.x0-dx)*r,yy,x0+(b.x1-dx)*r,yy+b.height*r)
  p.show_pdf_page(dest,pieces,j,clip=b)
  for tick,n in [(ticks[-1],plot['signal'][-1]),(ticks[0],0)]:
   put(x0-8,yy+(tick-b.y0)*r+2.8,n,8.2,'sa','r')
  if not j%2:put(M+8,yy+40.7,table_rows[m][0],11.2,'sb','c')
  put(M+36,yy+21.3,plot['nm'],9.4,'sa','c')
  if j%2:
   axis(x0,yy+32.3,wid,plot['time'],10,8.6)
 row(W/2,y+len(table_rows)*87+12,captions[0],11.6,'cb','sb','c')

def axis(x,y,w,interval,n,size):
 low,high=interval
 step=(high-low)/n
 line(x,y,x+w,y,.56)
 digits=next((i for i in range(1,5) if all(abs(a-round(a,i))<1e-7 for a in [low,step])),3)
 for k in range(n+1):
  xx=x+w*k/n
  label=f'{low+step*k:.{digits}f}'
  check(width(label,size,'sa')<w/n-1,'时间标签过密，调整放大区间')
  line(xx,y,xx,y+2.6,.56)
  put(xx,y+12,label,size,'sa','c')
def page2(fig):
 page(1 if fig else 2,fig)
 if not fig:
  y=head(55,headings[4])
  y=para(y,draft['intro'][0],sz=11.9)
 else:y=80
 put(M+8,y+10,'编号',9.4,'cs','c')
 put(M+36,y+10,'波长',9.4,'cs','c')
 put(M+36,y+21,'nm',9.1,'sa','c')
 put(117,y+10,'信号',9.4,'cs','c')
 put(117,y+21,'mV',9.1,'sa','c')
 row(W/2+38,y+15,'保留时间 / min',10,'cs','sa','c')
 original(y+24)
def sym(x,y,v,n,s=11.2,ki=0):
 w1=width(v,s,'li');w2=width(str(n),s*.73,'la')
 a=put(x-(w1+w2)/2,y,v,s,'li');put(a,y+s*.25,n,s*.73,'la')
def table(y):
 row(W/2,y,captions[1],11.6,'cb','sb','c')
 y+=10;line(M,y,W-M,y,1.05)
 widths=[41,55,67,62,55,67,62,42,42]
 widths=np.array(widths)*L/sum(widths)
 xx=np.cumsum(widths)-widths/2+M
 put(xx[0],y+22,'编号',10.6,'ct','c')
 for j,w in [(1,waves[0]),(4,waves[1])]:
  a=(xx[j]-widths[j]/2+xx[j+2]+widths[j+2]/2)/2
  put(a,y+12.8,str(w)+' nm',11.3,'la','c')
  line(xx[j]-widths[j]/2+5,y+17,xx[j+2]+widths[j+2]/2-5,y+17,.45)
  sym(xx[j]-11,y+30,'t','R',11);put(xx[j]-4,y+30,'/ min',10.4,'la')
  put(xx[j+1],y+30,'峰面积',10.4,'ct','c');put(xx[j+2],y+30,'峰高',10.4,'ct','c')
 for j,v in [(7,'A'),(8,'h')]:
  sym(xx[j],y+12.8,v,waves[0]);line(xx[j]-12,y+18.6,xx[j]+12,y+18.6,.55);sym(xx[j],y+29.4,v,waves[1])
 y+=36;line(M,y,W-M,y,.6)
 for i,rw in enumerate(table_rows):

  for j,field in enumerate(rw):
   check(width(field,11.5,'la')<widths[j]-3,'表内数字过宽')
   put(xx[j],y+14.2,field,11.5,'la','c')
  y+=19.5
 line(M,y,W-M,y,1.05)
 row(M,y+15,'注　A 表示峰面积，h 表示峰高，数字下标表示检测波长（nm）。',9.8,'ct','la')
 return y+15

def calc(y):
 sid,_,a,h,_,b,g,ar,hr=example
 row(M+24,y,f'以 {sid} 为例，',12)
 for j,(v,a,b,ans) in enumerate([('A',a,b,ar),('h',h,g,hr)]):
  check(width(ans,12.4,'la')<33,'示算结果过长')
  x=M+124+189*j
  sym(x,y-8.5,v,waves[0],12.4);sym(x,y+9.2,v,waves[1],12.4)
  line(x-13.5,y-4,x+13.5,y-4)
  put(x+24,y-.5,'=',13,'la','c')
  put(x+62,y-8.5,a,12.4,'la','c');put(x+62,y+9.2,b,12.4,'la','c')
  line(x+34,y-4,x+90,y-4)
  put(x+99,y-.5,'=',13,'la','c')
  put(x+111,y-.5,ans,12.4,'la')
  put(x+144,y,'，' if j==0 else '。',12,'ct')

def zoom(y):
 low,high=draft['zoom']['range']
 for j,idx in enumerate(selected):
  plot=plots[idx]
  ticks=plot['ticks']
  t0,t1=plot['time']
  sx=plot['span']/(t1-t0)
  dx=plot['x0']
  x0=M+30+j*123.8
  x1=x0+scale*sx*(high-low)
  b=fitz.Rect(dx+(low-t0)*sx,plot['top']-.35,dx+(high-t0)*sx,ticks[0]+.35)
  rect=fitz.Rect(x0,y,x1,y+b.height*scale)
  p.show_pdf_page(rect,pieces,j+len(plots),clip=b)
  yl=y+(ticks[0]-b.y0)*scale
  line(x0,y,x0,yl,.7)
  for n,yt in enumerate(ticks):
   yy=y+(yt-b.y0)*scale
   line(x0-3,yy,x0,yy,.7)
   put(x0-5,yy+3,plot['signal'][n],8.8,'sa','r')
  axis(x0,yl,x1-x0,[low,high],3,8.8)
  row((x0+x1)*.5,y-10,f"{table_rows[idx//2][0]} · {plot['nm']} nm",10.4,'cs','sb','c')
 row(M+13,y-13,'信号',9.0,'cs','sa','c')
 row(M+13,y-2,'mV',9.0,'cs','sa','c')
 row(W/2,y+128,'保留时间 / min',10.6,'cs','sa','c')
 row(W/2,y+149,captions[2],11.6,'cb','sb','c')
 return y+149
def page3(fig):
 page(2 if fig else 3,fig)
 if fig:
  y=table(92)
  zoom(y+82)
  return

 y=para(53,draft['intro'][1],sz=11.9,sp=19)
 y=table(y+7)+35
 calc(y)
 y=para(y+37,draft['intro'][2],sz=11.9,sp=19)
 y=zoom(y+20)
 y=head(y+29,headings[5])
 for k,t in enumerate(draft['discussion']):
  y=para(y+(3 if k else 0),t,sz=11.9,sp=19)

def valid(t):
    return isinstance(t,str) and t.strip() and not re.search(r'[\r\n\t]',t)

HEADINGS=['一、实验目的','二、实验原理','三、实验仪器与试剂','四、实验步骤','五、数据处理','六、结果与讨论']
FRONT=('purpose','principle','materials','steps')

def verify_draft(front_only=False):
    global title, headings
    count=4 if front_only else 6
    title=draft['title']
    headings=draft.get('headings',HEADINGS[:count])
    check(valid(title) and isinstance(headings,list) and len(headings)==count and all(map(valid,headings)),
          f'核对标题与 {count} 个小标题')
    for key in FRONT if front_only else (*FRONT,'discussion','intro','captions'):
        v=draft[key]
        check(isinstance(v,list) and v and all(map(valid,v)),key+' 需要非空字符串列表')

def prelab(out):
    """Print the same first page without loading measurement data or later sections."""
    global D, fonts
    verify_draft(front_only=True)
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp:
        fonts=load_fonts(json.dumps([draft,headings],ensure_ascii=False)+Path(__file__).read_text(),tmp)
        target=Path(tmp)/'prelab.pdf'
        with fitz.open() as D:
            D.set_metadata({'title':title+'　预习报告'})
            start()
            shape.commit()
            D.save(target,garbage=4,deflate=True)
        with fitz.open(target) as proof:
            check(len(proof)==1 and '\ufffd' not in proof[0].get_text(),'请核对预习稿文字')
        print(target.replace(out/target.name))

def main():
    global scale, D, draft, plots, pieces, fonts, table_rows, title, headings, captions, selected, example, waves
    cli=argparse.ArgumentParser(description=__doc__)
    cmd=cli.add_subparsers(required=True,dest='cmd')
    cmd.add_parser('inspect').add_argument('records')
    front=cmd.add_parser('prelab',help='只排目的至步骤，同正式稿首页')
    front.add_argument('draft')
    front.add_argument('outdir')
    build=cmd.add_parser('build')
    for k in ['records','draft','outdir']:
        build.add_argument(k)
    args=cli.parse_args()
    draft={} if args.cmd=='inspect' else json.loads(Path(args.draft).read_text())
    if args.cmd=='prelab':
        return prelab(args.outdir)
    src=fitz.open(args.records)
    pieces=fitz.open()
    evidence,plots,streams=extract(src,pieces,draft.get('rows'))
    if args.cmd=='inspect':
        print(json.dumps(dict(**evidence,draft=DRAFT),ensure_ascii=False))
        return
    verify_draft()
    check(len(draft['intro'])==len(draft['captions'])==3,'需要按图、表、图顺序各填三项')
    captions=[f'{label}　{t}' for label,t in zip(['图 1','表 1','图 2'],draft['captions'])]
    waves=evidence['waves_nm']
    table_rows=evidence['table']
    ids=[r[0] for r in table_rows]
    example=table_rows[ids.index(draft['example'])]
    choices=draft['zoom']['ids']
    check(len(choices)==len(set(choices))==2,'选择两个不同编号')
    selected=[2*ids.index(code)+j for code in choices for j in range(2)]
    lo,hi=draft['zoom']['range']
    for i in selected:
        check(plots[i]['time'][0]<=lo<float(evidence['rows'][i][2])<hi<=plots[i]['time'][1],
              '放大区间应在时间轴内且包含所选峰')
        figure(src,pieces,*streams[i],blank=True)
    sizes=[(hi-lo)*plots[i]['span']/(plots[i]['time'][1]-plots[i]['time'][0]) for i in selected]
    scale=min(82.2/max(sizes),96/max(plots[i]['ticks'][0]-plots[i]['top']+.7 for i in selected))
    check(min(sizes)*scale>=70 and scale>=3.65,'放大范围不适合四幅等比例图，建议窗口占全时间轴的 3.5% 至 5%')
    evidence.update(example=example[0],zoom=draft['zoom'],scale=scale)
    out=Path(args.outdir)
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp:
        fonts=load_fonts(json.dumps([draft,headings],ensure_ascii=False)+Path(__file__).read_text(),tmp)
        for fig in [False,True]:
            D=fitz.open()
            D.set_metadata({'title':title+('　图表汇总' if fig else '　实验报告')})
            if not fig:
                start()
            page2(fig)
            page3(fig)
            shape.commit()
            target=Path(tmp)/('figures.pdf' if fig else 'report.pdf')
            D.save(target,garbage=4,deflate=True)
            D.close()
            with fitz.open(target) as proof:
                for pg in proof:
                    check('\ufffd' not in pg.get_text(),'字符异常')
                check(len(proof[-2].get_xobjects())>=len(plots) and len(proof[-1].get_xobjects())>=len(selected),
                      '原谱嵌入失败')
        (Path(tmp)/'audit.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2))
        for name in ('report.pdf','figures.pdf','audit.json'):
            (Path(tmp)/name).replace(out/name)
            print(out/name)

if __name__=='__main__':
    try:
        main()
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,StopIteration,OSError) as err:
        raise SystemExit(f'生成中止，请核对输入或改用通用流程。{err}')
