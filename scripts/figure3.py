"""Render the verified regional summary with 30 pt typography."""
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"
def render(data_csv, output_dir):
    global OUT
    OUT = Path(output_dir)
    OUT.mkdir(parents=True,exist_ok=True)
    with Path(data_csv).open(encoding='utf-8-sig',newline='') as stream:
        rows=list(csv.DictReader(stream))
    assert [r['Technology'] for r in rows] == ['Onshore Wind', 'Solar PV']
    stats = [dict(label=r['Technology'], whislo=float(r['P05']), q1=float(r['P25']), med=float(r['Median']), q3=float(r['P75']), whishi=float(r['P95']), mean=float(r['Mean']), fliers=[]) for r in rows]
    from matplotlib import font_manager
    font_manager.findfont(font_manager.FontProperties(family='Times New Roman',weight='bold'),fallback_to_default=False)
    plt.rcParams.update({'font.family':'Times New Roman','font.weight':'bold','font.size':30,'axes.labelweight':'bold','axes.labelsize':30,'xtick.labelsize':30,'ytick.labelsize':30,'legend.fontsize':30,'pdf.fonttype':42,'svg.fonttype':'none'})
    fig, ax = plt.subplots(figsize=(18,10),facecolor='white')
    fig.subplots_adjust(left=.23,right=.98,bottom=.16,top=.85)
    result = ax.bxp(stats,positions=[2,1],vert=False,widths=.40,showmeans=True,showfliers=False,patch_artist=True,
        medianprops={'color':'black','linewidth':2.3},meanprops={'marker':'D','markerfacecolor':'white','markersize':10,'markeredgewidth':2},capprops={'linewidth':2.2},whiskerprops={'linewidth':2.2})
    for i,color in enumerate(('#ff7900','#009bdf')):
        result['boxes'][i].set(facecolor=color,edgecolor=color,alpha=.80,linewidth=2)
        result['means'][i].set(markeredgecolor='black')
        for part in ('caps','whiskers'):
            for line in result[part][2*i:2*i+2]:
                line.set_color(color)
    ax.set_yticks([2,1],['Onshore wind','Solar PV'])
    ax.tick_params(axis='y',length=0,pad=12)
    ax.tick_params(axis='x',pad=8)
    ax.set_ylim(.5,2.5)
    ax.set_xlim(10,150)
    ax.set_xticks(np.arange(20,141,20))
    ax.set_xlabel('LCOE (USD 2025/MWh)',labelpad=16)
    ax.xaxis.grid(True,color='#e6e6e6',linewidth=.8,alpha=.6)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set(color='#777777',linewidth=.9)
    handles=[Patch(facecolor='#b9b9b9',edgecolor='#777777',label='Box: P25–P75'),Line2D([],[],color='#555555',linewidth=2,marker='|',markersize=15,label='Whiskers: P05–P95'),Line2D([],[],marker='D',markersize=9,markerfacecolor='white',markeredgecolor='black',linestyle='None',label='Mean')]
    legend=fig.legend(handles=handles,loc='upper center',bbox_to_anchor=(.56,.99),ncol=3,frameon=False,columnspacing=1.0,handlelength=1.4,labelspacing=.6)
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    for text in [*ax.get_xticklabels(),*ax.get_yticklabels(),ax.xaxis.label,*legend.get_texts()]:
        assert text.get_fontsize() == 30
        box=text.get_window_extent(renderer)
        assert box.x0 >= 0 and box.y0 >= 0 and box.x1 <= fig.bbox.width and box.y1 <= fig.bbox.height, text.get_text()
    for ext in ('png','pdf'):
        fig.savefig(OUT / f'Figure_3.{ext}',dpi=600)
    plt.close(fig)
