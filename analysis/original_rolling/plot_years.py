from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, FormatStrFormatter
root=Path(__file__).resolve().parent
s=pd.read_csv(root/'paired_years.csv').query("metric=='onset_ap' and variant=='forecast_shift' and baseline=='antecedent'")
fig,axs=plt.subplots(1,2,figsize=(9,3.9),sharey=True)
for ax,(start,block) in zip(axs,s.groupby('start')):
    for model,color,marker in [('RF','#23629c','o'),('XGBoost','#ad5024','s')]:
        line=block[block.model==model].sort_values('year')
        ax.plot(line.year,line.delta,color=color,marker=marker,label=model,linewidth=1.8)
    ax.set_title(f'Training from {start}',fontsize=12)
    ax.set_xticks(range(2020,2025))
    ax.set_ylim(-.15,.16); ax.axhline(0,color='#414141',linewidth=1)
    ax.grid(axis='y',alpha=.2); ax.spines[['top','right']].set_visible(False)
    ax.yaxis.set_major_locator(MultipleLocator(.05))
    ax.yaxis.set_major_formatter(FormatStrFormatter('%+.2f'))
axs[0].set_ylabel('Change in onset average precision')
fig.legend(*axs[0].get_legend_handles_labels(),loc='lower center',frameon=False,ncol=2)
fig.suptitle('Seasonal forecast compared with antecedent information',fontsize=14)
fig.tight_layout(rect=(0,.08,1,.95))
fig.savefig(root/'onset_ap_by_year.png',dpi=180,bbox_inches='tight')
