"""Static evidence plot, no model fitting."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path('artifacts/delta-v4-20261206');m=pd.read_csv(P/'metrics.csv');name='long_control_a1000_uniform'
fig,axs=plt.subplots(1,2,figsize=(11,4),sharey=True)
for ax,h in zip(axs,[30,60]):
 a=m[(m.model==name)&(m.horizon==h)&(m.phase=='overall')].set_index('fold').loc[['R1','R2_R3','R4']]
 bars=ax.bar(a.index,a.skill_pct,color=['#24886b' if x>=0 else '#bd5545' for x in a.skill_pct])
 ax.axhline(0,color='black',linewidth=.8);ax.axhline(10,color='#777',linestyle='--',label='10% cycle target')
 ax.bar_label(bars,fmt='%.2f%%',padding=4);ax.set_title(f'{h}-minute forecast');ax.set_ylim(-22,32);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True);ax.legend(loc='upper right')
axs[0].set_ylabel('MAE improvement over Persistence (%)')
fig.suptitle('DeltaSoil v4: retrospective forward-cycle development\nLong-trend Ridge, alpha=1000, no light; not independent test',fontsize=12)
fig.tight_layout();fig.savefig(P/'cycle-skill.png',dpi=160);plt.close(fig)
