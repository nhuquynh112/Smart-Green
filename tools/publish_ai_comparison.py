"""Publish frozen experimental MAE to Dashboard; no model training or promotion."""
import csv,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 source=ROOT/'docs/final-ai-20261124/metrics-reviewed.csv'
 rows=list(csv.DictReader(source.open()))
 names={'persistence':'Persistence (cơ sở)','ridge_control':'Ridge ΔSoil · không ánh sáng','ridge_light':'Ridge ΔSoil · có ánh sáng','random_forest_control':'Random Forest ΔSoil · không ánh sáng','random_forest_light':'Random Forest ΔSoil · có ánh sáng','hist_gradient_boosting_control':'HistGradientBoosting ΔSoil · không ánh sáng','hist_gradient_boosting_light':'HistGradientBoosting ΔSoil · có ánh sáng','linear_regression_control':'Linear ΔSoil · không ánh sáng','linear_regression_light':'Linear ΔSoil · có ánh sáng'}
 output={'session':'W08-R1','device_id':'garden-01','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'rows':[],'windows':{}}
 for model,label in names.items():
  metrics={}
  for h in (30,60):
   matches=[r for r in rows if r['session']=='W08-R1' and r['model']==model and int(r['horizon'])==h]
   if len(matches)!=1:raise ValueError('Missing or duplicate metric')
   r=matches[0];metrics[str(h)]={k:float(r[k]) for k in ['mae','rmse']};output['windows'][str(h)]=int(r['n'])
  output['rows'].append({'model':model,'label':label,'metrics':metrics})
 path=ROOT/'backend/static/index.html';html=path.read_text();start='  // BEGIN FROZEN REAL COMPARISON';end='  // END FROZEN REAL COMPARISON'
 block=start+'\n  const realComparison='+json.dumps(output,ensure_ascii=False,separators=(',',':'))+';\n'+end
 if start in html:html=html[:html.index(start)]+block+html[html.index(end)+len(end):]
 else:html=html.replace('  let dashboard;',block+'\n  let dashboard;')
 path.write_text(html)
if __name__=='__main__':main()
