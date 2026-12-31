"""Draw writing preferences without replacement. Never select the evidence or a conclusion."""
import random
ABNORMAL=('因','效','判')
NORMAL=('值','律','验')

def draws(count=1,rng=None):
    if not 1<=count<=3:
        raise ValueError('每组独立抽取一至三份不同的写法')
    rnd=rng or random.SystemRandom()
    a=rnd.sample(ABNORMAL,3)
    n=rnd.sample(NORMAL,3)
    for i in range(count):
        yield '异常 '+' '.join(a[i:]+a[:i])+'\n正常 '+' '.join(n[i:]+n[:i])+'\n'

if __name__=='__main__':
    print(next(draws()),end='')

def specialize(text,route):
    """Keep a single focus per case so sibling routes cannot prime the writer."""
    selected=[]
    for line,pool in zip(route.splitlines(),(ABNORMAL,NORMAL)):
        parts=line.split()[1:]
        if len(parts)!=3 or set(parts)!=set(pool):raise ValueError("写法编号无效")
        selected.append(parts[0])
    if len(selected)!=2:raise ValueError("缺少分流结果")
    found=[];out=[]
    for row in text.splitlines(keepends=True):
        if row.startswith('- ') and row[2:3] in ABNORMAL+NORMAL and row[3:4]=='　':
            if row[2] not in selected:continue
            found.append(row[2])
        out.append(row)
    if found!=selected:raise ValueError('写作要求与分流编号不一致')
    return ''.join(out)
