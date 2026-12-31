"""Position measurement labels without moving data. All geometry is in display pixels."""
from matplotlib.path import Path
from matplotlib.transforms import Bbox
import numpy as np


def place(ax,notes,points,renderer):
    scale=ax.figure.dpi/72
    pos=ax.transData.transform
    occupied=[Bbox.from_bounds(a-6,b-6,12,12) for a,b in pos(points)] if points else []
    curves=[ln.get_path().transformed(ln.get_transform()) for ln in ax.lines
            if ln.get_linestyle()!='None']
    for bars in ax.collections:
        curves.extend(segment.transformed(bars.get_transform()) for segment in bars.get_paths())
    leaders=[]
    ordered=sorted(notes,key=lambda v: (v[2] is None, v[0][0], v[0][1]))
    for p,text,offset in ordered:
        origin=pos(p)
        art=ax.text(*p,text,ha='center',va='center',fontsize=8)
        base=art.get_window_extent(renderer).padded(2)
        art.remove()
        # Prefer opposite sides for vertically paired series. Keep manual placements first.
        ys=[v[0][1] for v in notes if v[0][0]==p[0]]
        side=-1 if p[1]<np.mean(ys) else 1
        candidates = [offset] if offset is not None else sorted(
            [(dx,dy*side*sgn) for dy in (11,15,20,25,30,36,43,50,58,68,78)
             for sgn in (1,-1) for dx in (0,9,-9,17,-17,26,-26,35,-35,45,-45,57,-57,70,-70)],
            key=lambda v: abs(v[1])+abs(v[0]+(34 if len(notes)>12 else 0))*.8+int(v[1]*side<0)*35)
        for dx,dy in candidates:
            box=base.translated(dx*scale,dy*scale)
            if not all(ax.bbox.contains(*q) for q in box.get_points()) or box.count_overlaps(occupied):
                continue
            if any(path.intersects_bbox(box,filled=False) for path in curves+leaders):
                continue
            delta=np.array([dx,dy])*scale
            dist=np.linalg.norm(delta)
            pad = min(box.width/max(abs(delta[0]),.01),box.height/max(abs(delta[1]),.01))/2
            if dist*(1-pad)<scale*3:continue
            leader=Path([origin+delta*(3*scale/dist),origin+delta*(1-pad)])
            if any(leader.intersects_bbox(b,filled=False) for b in occupied if not b.contains(*origin)):
                continue
            if any(leader.intersects_path(path,filled=False) for path in leaders):continue
            occupied.append(box)
            opts={}
            if dist/scale>13 or abs(dx)>6:
                leaders.append(leader)
                opts['arrowprops']=dict(arrowstyle='-',lw=.5,shrinkA=1,shrinkB=3)
            ax.annotate(text,p,xytext=(dx,dy),textcoords='offset points',
                        ha='center',va='center',fontsize=8,**opts)
            break
        else:
            raise ValueError(f'坐标 {text} 无空位，请用 offsets 指定偏移或增大 size')
