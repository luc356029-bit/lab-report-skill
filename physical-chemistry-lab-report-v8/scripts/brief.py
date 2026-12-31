"""Read only the relevant instructions and choose discussion focus in one call."""
from pathlib import Path
import argparse
from route import draws, specialize
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('topics', nargs='*',help='Optional: physics course plots instruments lc continue bounds links compose review')
a = ap.parse_args()
refs = Path(__file__).resolve().parents[1]/'references'
for name in dict.fromkeys(['quant','output','tools','discussion',*a.topics]):
    if name not in {'quant','output','tools','discussion','physics','course','plots','instruments','lc','continue','bounds','links','compose','review'}:
        ap.error('未知主题 '+name)
    body = (refs/(name+'.md')).read_text(encoding='utf-8')
    if name=='discussion':
        body = specialize(body,next(draws()))
    print(body)
