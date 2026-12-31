"""Small, composable tools for undergraduate lab work. No implicit filtering or unit conversion."""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, localcontext
from math import fsum, sqrt, hypot, isfinite
from pathlib import Path
from statistics import fmean, stdev
import csv


def table(path, *, sheet=None, sep=None, encoding='utf-8-sig', skip=0, header=True,
          page=None, index=None):
    """Return rows (dicts or lists). PDF page/table numbers start at 1. Preserve source strings."""
    p = Path(path)
    if skip < 0:
        raise ValueError('skip must be nonnegative')
    if p.suffix.lower() in ('.xlsx', '.xlsm'):
        import openpyxl
        book = openpyxl.load_workbook(p, read_only=True, data_only=False)
        try:
            if sheet is None and len(book.sheetnames) != 1:
                raise ValueError(f'指定工作表 {book.sheetnames}')
            ws = book[sheet] if sheet is not None else book.worksheets[0]
            rows = []
            for i, row in enumerate(ws.rows):
                if i < skip:
                    continue
                for c in row:
                    if c.data_type in ('e', 'f'):
                        raise ValueError(f'{ws.title}!{c.coordinate} 含公式或错误，先独立复算')
                rows.append([c.value for c in row])
        finally:
            book.close()
    elif p.suffix.lower() == '.pdf':
        import fitz
        with fitz.open(p) as doc:
            if not page or not 1 <= page <= len(doc):
                raise ValueError('指定有效页码 page（从 1 开始）')
            pg = doc[page-1]
            tables = pg.find_tables().tables
            if not tables or (index is None and len(tables)!=1) or (index is not None and not 1<=index<=len(tables)):
                raise ValueError(f'第 {page} 页识别到 {len(tables)} 张表，指定有效 index 或回查原图')
            rows = tables[(index or 1)-1].extract()[skip:]
    else:
        with p.open(encoding=encoding, newline='') as f:
            for _ in range(skip):
                next(f,None)
            if sep == 'space':
                rows = [line.split() for line in f]
            else:
                delimiter = sep or ('\t' if p.suffix.lower()=='.tsv' else ',')
                rows = list(csv.reader(f, delimiter=delimiter, strict=True))
    while rows and not any(c is not None and c!='' for c in rows[-1]):
        rows.pop()
    if len(rows)<=int(header) or not rows[0]:
        raise ValueError('表格无数据')
    for n, row in enumerate(rows, skip+1):
        if len(row)!=len(rows[0]) or not any(c is not None and str(c).strip() for c in row):
            raise ValueError(f'第 {n} 行空白或列数不一致，核对分隔符、分组及空行')
    if not header:
        return rows
    head = ['' if c is None else str(c).strip() for c in rows[0]]
    if '' in head or len(set(head))!=len(head) or len(head)<2 and sep is None and p.suffix.lower() in ('.txt','.csv','.tsv'):
        raise ValueError(f'核对表头、分隔符或多级标题 {head}')
    return [dict(zip(head, row)) for row in rows[1:]]


def num(x):
    if x is None or isinstance(x, bool) or not isfinite(v:=float(x)):
        raise ValueError(f'缺测或无效数值 {x!r}')
    return v


def sig(x, digits=3):
    """Fixed-point display at given significant digits; do not feed back into calculations."""
    if digits < 1:
        raise ValueError('digits must be positive')
    num(x)
    v = Decimal(str(x))
    if not v:
        return '0'
    with localcontext() as ctx:
        ctx.prec = max(digits+2,28)
        e = v.adjusted()-digits+1
        y = v.quantize(Decimal(1).scaleb(e),rounding=ROUND_HALF_UP)
        return format(y, f'.{max(0,digits-1-y.adjusted())}f')


@dataclass(frozen=True)
class Sample:
    n: int
    mean: float
    sd: float
    ua: float
    ub: float | None
    u: float | None


def sample(values, *, limit=None, ub=None):
    """Independent repeats. limit is a rectangular half-width applicable to the mean."""
    x = list(map(num,values))
    if len(x)<2 or (limit is not None and ub is not None):
        raise ValueError('至少两次重复，limit 与 ub 不能并用')
    sd = stdev(x)
    a = sd/sqrt(len(x))
    b = num(limit)/sqrt(3) if limit is not None else (None if ub is None else num(ub))
    if b is not None and b<0:
        raise ValueError('负不确定度')
    return Sample(len(x),fmean(x),sd,a,b,None if b is None else hypot(a,b))


def combine(*terms):
    """Independent inputs only. Each term is (sensitivity, standard uncertainty)."""
    if not terms or any(num(u)<0 for _,u in terms):
        raise ValueError('需要非负标准不确定度')
    return hypot(*(num(c)*num(u) for c,u in terms))


@dataclass(frozen=True)
class Line:
    slope: float
    intercept: float
    r2: float | None
    lo: float
    hi: float
    n: int

    def inverse(self,y, *, extrapolate=False):
        if not self.slope:
            raise ValueError('零斜率')
        x = num((num(y)-self.intercept)/self.slope)
        if not extrapolate and not self.lo <= x <= self.hi:
            raise ValueError(f'反算值 {x} 超出 [{self.lo}, {self.hi}]，回查量程与适用条件')
        return x


def fit(x,y):
    """Ordinary least squares with intercept. Zero variance in y has no defined R²."""
    x,y = list(map(num,x)),list(map(num,y))
    if len(x)!=len(y) or len(set(x))<2:
        raise ValueError('检查配对和不同横坐标的个数')
    a,b = fmean(x),fmean(y)
    xx = fsum((t-a)**2 for t in x)
    xy = fsum((t-a)*(v-b) for t,v in zip(x,y))
    yy = fsum((v-b)**2 for v in y)
    m = xy/xx
    r2 = None if not yy else 1-fsum(((v-b)-m*(t-a))**2 for t,v in zip(x,y))/yy
    return Line(m,b-m*a,r2,min(x),max(x),len(x))


def interp(x,y,at):
    """Piecewise linear, monotone x in either direction, no clamping or sorting."""
    x,y = list(map(num,x)),list(map(num,y))
    t = num(at)
    if len(x)!=len(y) or len(x)<2:
        raise ValueError('插值点未配对或不足')
    if x[0]>x[-1]:
        x.reverse()
        y.reverse()
    if any(b<=a for a,b in zip(x,x[1:])) or not x[0]<=t<=x[-1]:
        raise ValueError('横坐标非严格单调或待求点越界')
    for i,b in enumerate(x[1:]):
        if t<=b:
            return y[i]+(t-x[i])/(b-x[i])*(y[i+1]-y[i])


def build(title, blocks, out='out', *, root='.', front=None, prelab=False):
    """Compose, check and preview in the same process. Use a fresh output directory per task."""
    from compose import Builder
    from proof import check
    out = Path(out)
    if front and Path(front).resolve()==(out/'report.pdf').resolve():
        raise ValueError('保留原预习稿，请另选输出文件夹')
    Builder(dict(title=title,blocks=blocks),Path(root)).save(out,prelab=prelab,front=front)
    if check(out,prelab=prelab):
        raise ValueError('复核 proof/checks.json')
    if front:
        from check_continuation import check as compare
        compare(front,out/'report.pdf')
