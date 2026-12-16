from pathlib import Path
import pyreadr,json
P=Path(__file__).resolve().parents[1];d=pyreadr.read_r(str(P/'upstream/data/kansas.rda'))['kansas'];d=d[d.year_qtr.between(2005,2011.75)].sort_values(['fips','year_qtr']);states=[]
for f,g in d.groupby('fips'):
 assert len(g)==28
 states.append({'fips':int(f),'name':g.state.iloc[0],'abb':g.abb.iloc[0],'log_gdp_per_capita':[float(v) for v in g.lngdpcapita]})
assert len(states)==50
(P/'INPUTS.json').write_text(json.dumps({'quarters':[2005+i/4 for i in range(28)],'prediction_indices':list(range(20,28)),'delta':.005,'negative_mass_cap':.1,'states':states},indent=2)+'\n')
