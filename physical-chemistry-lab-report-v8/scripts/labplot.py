"""Vector PDF plots. See references/plots.md."""
import string, tempfile, warnings
from pathlib import Path
import numpy as np
from matplotlib import rc_context
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.font_manager import FontProperties

try:
    from .compose import font_data
    from .pointlabels import place
except ImportError:
    from compose import font_data
    from pointlabels import place


def number(x, digits):
    a = format(float(x), f'.{digits}g').split('e')
    return a[0] if len(a) == 1 else rf'{a[0]}\times 10^{{{int(a[1])}}}'


def plot(path, xlabel, ylabel, series, *, fit=None, xy=('x','y'), digits=5,
         coords=False, size=(155,90), legend_cols=2, r2=False, xticks=None, yticks=None):
    """A top-level fit applies to the first series only."""
    if not series or not xlabel or not ylabel or Path(path).suffix.lower() != '.pdf':
        raise ValueError('须提供测量系列、两轴标题和 PDF 路径')
    chars = string.printable + '−·' + xlabel + ylabel + ''.join(str(s.get('label','')) for s in series)
    with tempfile.TemporaryDirectory() as tmp, warnings.catch_warnings(), rc_context({
            'path.simplify':False, 'pdf.fonttype':42, 'mathtext.fontset':'stix', 'font.size':9,
            'axes.formatter.useoffset':False, 'axes.linewidth':.7}):
        warnings.filterwarnings('error', message=r'Glyph .* missing.*')
        font = Path(tmp)/'cn.ttf'
        font.write_bytes(font_data('SansCJK-Regular', chars))
        def cn(sz):
            return FontProperties(fname=str(font), size=sz)
        fig = Figure(figsize=np.array(size)/25.4, dpi=144)
        canvas = FigureCanvasAgg(fig)
        ax = fig.subplots()
        fig.subplots_adjust(left=.16, right=.965, bottom=.20, top=.94)
        ax.set_xlabel(xlabel, fontproperties=cn(10))
        ax.set_ylabel(ylabel, fontproperties=cn(10))
        ax.tick_params(direction='in', pad=5)
        dense=sum(len(s["x"]) for s in series if s.get("coords",coords))>12
        ax.margins(x=.24 if dense else .08, y=.32 if dense else .14)
        notes, points = [], []
        for i,s in enumerate(series):
            x,y = [np.asarray(s[k], dtype=float) for k in ('x','y')]
            if x.ndim!=1 or not x.size or x.shape!=y.shape or not np.isfinite([x,y]).all():
                raise ValueError('x、y 须为非空、等长、有限的一维数组')
            mode = s.get('mode','points')
            if mode not in ('points','line','both'):
                raise ValueError('mode 仅支持 points、line 或 both')
            m = 'os^DvPX'[i%7] if mode!='line' else 'none'
            line = ('-', '--', '-.', ':')[i%4] if mode!='points' else 'none'
            for k in ('xerr','yerr'):
                if k in s and not np.isfinite(s[k]).all():
                    raise ValueError('检查误差棒 '+k)
            model = s.get('fit',fit if i==0 else None)
            tag=s.get('label') if model is None else None
            ax.errorbar(x,y,xerr=s.get('xerr'), yerr=s.get('yerr'), label=tag,
                        linestyle=line, color='k', lw=1, marker=m, ms=4.5,
                        markerfacecolor='white' if i%2 else 'black', capsize=2.5)
            if mode!='line':
                points.extend(zip(x,y))
            fmt = s.get('coords',coords)
            if fmt:
                fx,fy = ('.4g','.4g') if fmt is True else fmt
                for j,(a,b) in enumerate(zip(x,y)):
                    notes.append(((a,b),f'({a:{fx}}, {b:{fy}})',s.get('offsets',{}).get(j)))
            if model is not None:
                k,b = float(model.slope), float(model.intercept)
                if not np.isfinite([k,b]).all() or x.min()==x.max():
                    raise ValueError('检查拟合系数与横坐标范围')
                X,Y = s.get('xy',xy)
                sign = '+' if b>=0 else '-'
                eq = '$'+f'{Y}={number(k,digits)}{X}{sign}{number(abs(b),digits)}'+'$'
                if s.get('r2',r2):
                    if getattr(model,'r2',None) is None or not np.isfinite(model.r2):
                        raise ValueError('R² 无定义，请核对拟合数据')
                    eq += r'   $R^2=' + number(model.r2, max(6,digits)) + '$'
                if s.get('label'):
                    eq = str(s['label'])+'   '+eq
                span = np.array([x.min(), x.max()])
                ax.plot(span, k*span+b, ('-','--','-.',':')[i%4], color='k', lw=.95,
                        label='_nolegend_', zorder=1)
                # Legend-only combined key identifies both symbols without adding endpoints.
                ax.plot([],[],('-', '--','-.',':')[i%4],color='k',lw=.95,marker=m,ms=4.5,
                        markerfacecolor='white' if i%2 else 'black',label=eq)
        if xticks is not None: ax.set_xticks(xticks)
        if yticks is not None: ax.set_yticks(yticks)
        handles, labels = ax.get_legend_handles_labels()
        if handles:
            ax.legend(loc='upper center',bbox_to_anchor=(.5,-17.5/size[1]), frameon=False,
                      ncols=1 if any(len(t)>45 for t in labels) else min(len(labels),legend_cols),prop=cn(9),columnspacing=1.25)
        if notes:
            canvas.draw()
            place(ax,notes,points,canvas.get_renderer())
        fig.savefig(path,format='pdf',bbox_inches='tight',pad_inches=.06)
