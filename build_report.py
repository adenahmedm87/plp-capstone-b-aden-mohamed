"""Recreate the one-page visual report from published aggregate result files."""
from pathlib import Path
import textwrap
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'reports'
monthly = pd.read_csv(OUT/'monthly_summary.csv', parse_dates=['month'])
rules = pd.read_csv(OUT/'rule_comparison.csv').query("period == 'Holdout' and rule in ['Fixed 30 days', 'Prior rhythm']")
gaps = pd.read_csv(OUT/'sql_q4.csv')
navy, teal, orange, grey = '#142D3C','#087F8C','#C65D2B','#A7B4BC'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,
                     'axes.spines.top':False,'axes.spines.right':False,
                     'axes.titleweight':'bold','axes.titlepad':14,
                     'text.color':navy,'axes.labelcolor':navy})
fig = plt.figure(figsize=(12, 10), facecolor='#F8FAFC')
gs = fig.add_gridspec(2,2,left=.085,right=.96,top=.72,bottom=.23,hspace=.65,wspace=.35)
fig.text(.06,.95,'PESAPULSE',fontsize=13,color=teal,weight='bold')
fig.text(.06,.9,'A 30-day pause does not establish churn',fontsize=23,weight='bold')
fig.text(.06,.865,'All 40 fixed-30 flags returned within 60 days. Prior rhythm added 19 returning flags.',fontsize=12)
for x,value,label in [(0.06,'176','Eligible households'),(.37,'40 / 40','Fixed-30 flags returned'),(.7,'+19','Rhythm flags, all returned')]:
    fig.text(x,.795,value,fontsize=30,weight='bold',color=teal)
    fig.text(x,.765,label,fontsize=11)
ax = fig.add_subplot(gs[0,0])
ax.plot(monthly.month,monthly.active_households,color=teal,marker='o',markersize=4)
ax.set(title='Participation varies with survey coverage',ylabel='Active mobile households',xlabel='Calendar month')
ax.set_ylim(0,300);ax.xaxis.set_major_locator(mdates.MonthLocator(interval=4));ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
ax = fig.add_subplot(gs[0,1])
ax.bar(['1–7','8–30','31–60','61+'],gaps.intervals,color=[teal,grey,grey,orange])
share=gaps.loc[2:,'intervals'].sum()/gaps.intervals.sum()
ax.set(title=f'{share:.1%} of observed gaps exceed 30 days',xlabel='Days between mobile-activity dates',ylabel='Recorded intervals')
for i,v in enumerate(gaps.intervals): ax.text(i,v+65,f'{v:,}',ha='center',fontsize=9)
ax.set_ylim(0,4400)
ax = fig.add_subplot(gs[1,0])
ax.barh(['Fixed 30 days','Prior rhythm'],rules.returning_flags,color=[teal,orange])
ax.set(title='Both focal rules flag returning households',xlabel='Flags followed by return within 60 days')
for i,r in enumerate(rules.itertuples()):ax.text(r.returning_flags+1,i,f'{int(r.returning_flags)}/{r.flagged_households}',va='center',fontsize=9)
ax.set_xlim(0,115)
ax = fig.add_subplot(gs[1,1])
ax.errorbar([10.7954545],[0],xerr=[[10.7954545-6.25],[15.3409091-10.7954545]],fmt='o',color=orange,capsize=7,markersize=9)
ax.axvline(0,color=grey,lw=1)
ax.set(title='Rhythm increases equal-cost classification error',xlabel='Rhythm minus fixed-30 error (percentage points)',yticks=[])
ax.set_xlim(-2,18);ax.set_ylim(-1,1)
ax.text(10.8,.35,'+10.8 pts',ha='center',weight='bold',color=orange)
ax.text(7,-.55,'95% household-bootstrap interval: 6.3–15.3 pts',ha='center',fontsize=9)
fig.text(.06,.15,'DECISION  Validate the outcome with provider records before an outreach pilot.',fontsize=13,weight='bold',color=teal)
fig.text(.06,.115,'Do not deploy the rhythm rule. At an assumed KES 10 per contact, 19 extra flags cost KES 190 per batch.',fontsize=10)
fig.text(.06,.078,'Limits: historical, nonrepresentative household diaries; selected prior users; rare non-return outcomes.\nReturn is observed mobile-related activity, not verified loyalty to a provider. No causal outreach effect was measured.',fontsize=9,color='#536675')
fig.text(.06,.035,'Source: FSD Kenya, Kenya Financial Diaries 2012–2013, V2.0. doi:10.7910/DVN/JF8YST.\nHoldout cutoff: 31 May 2013. ADEN AHMED MOHAMED, 1M DEVIS.',fontsize=8,color='#536675')
fig.savefig(OUT/'visual_report.pdf',bbox_inches='tight')
fig.savefig(OUT/'visual_report.png',dpi=180,bbox_inches='tight')
print('Saved one-page visual report.')
