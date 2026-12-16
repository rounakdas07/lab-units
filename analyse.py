import json,sys,collections,re,math,os,hashlib,time,subprocess,io,csv,zipfile,random,urllib.parse
from pathlib import Path
def get(url):
    cache=Path('.cache');cache.mkdir(exist_ok=True)
    f=cache/hashlib.sha256(url.encode()).hexdigest()
    if not f.exists():
        data=subprocess.check_output(['curl','--fail','-LsS','--max-time','120','--retry','3',url])
        if len(data)<10: raise ValueError('Empty response at '+url)
        f.write_bytes(data)
    return f.read_bytes()
def summarise(input_label,pulled,reasons,rows,cols,source,method,scope,sort,actions,headline,summary,extra=''):
    assert len(rows)>=10 and len(actions)==3 and len(rows)==len(set(r[0] for r in rows))
    assert all(len(r)==len(cols) and all(str(v).strip() for v in r) for r in rows)
    assert pulled==sum(reasons.values())+len(rows),(pulled,dict(reasons),len(rows))
    dest=Path('.')
    with open('data.csv','w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(cols);writer.writerows(rows)
    sample=random.Random(161226).sample(list(enumerate(rows,1)),10)
    report=[input_label+' pulled: '+str(pulled),'Ranked rows kept: '+str(len(rows)),'Removed or consolidated (first applicable reason):']+['  '+k+': '+str(v) for k,v in reasons.items()]
    report+=['',extra,'Ranking: '+sort,'Method: '+method,'Limits: '+scope,'','10 random ranked rows, without replacement. Python seed 161226.','Rank | '+' | '.join(cols)]
    report.extend(' | '.join(map(str,[i]+list(r))) for i,r in sample)
    report+=['','Sources']+[a+' '+b for a,b in source]
    Path('quality-report.txt').write_text('\n'.join(report)+'\n')
    print('\n'.join(report[:3]),headline,summary,sep='\n')
    Path('analysis.json').write_text(json.dumps(dict(label=input_label,pulled=pulled,reasons=reasons,cols=cols,source=source,method=method,scope=scope,sort=sort,actions=actions,headline=headline,summary=summary,extra=extra,sample=sample),ensure_ascii=False))
import pandas as pd
url='https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BIOPRO_L.xpt'
codebook='https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BIOPRO_L.htm'
reader=pd.read_sas(io.BytesIO(get(url)),format='xport',iterator=True)
df=reader.read().round(6)
labels={m['name'].decode():m['label'].decode('latin1') for m in reader.fields}
assert df.SEQN.is_unique
pairs=[(x,'LBD'+x[3:]+'SI') for x in df.columns if x.startswith('LBX') and 'LBD'+x[3:]+'SI' in df.columns]
rows=[]
missing=0
for x,y in pairs:
    a=df[[x,y]].dropna()
    missing+=len(df)-len(a)
    groups=a.groupby(y)[x].nunique()
    shared=groups[groups>1].index
    mask=a[y].isin(shared)
    n=int(mask.sum())
    ex='None observed'
    if n:
        v=a.loc[mask,y].value_counts().sort_index().idxmax()
        raw=sorted(set(a.loc[a[y]==v,x]))
        ex=f'{raw[0]:g} and {raw[1]:g} both map to {v:g}'
    rows.append([x,labels[x].rsplit(' (',1)[0].split(',')[0],round(n*100/len(a),2),n,len(a),len(shared),ex,y,labels[x],labels[y]])
rows.sort(key=lambda r:(-r[3]/r[4],r[0]))
k=sum(x[3]>0 for x in rows)
nonempty=len(df)*len(pairs)-missing
summarise('Person and test pairs',len(df)*len(pairs),{'Missing a value in either unit':missing,'Complete observations aggregated to one row per analyte':nonempty-len(rows)},rows,
['US field','Test','Affected %','Affected pairs','Complete pairs','Shared SI values','Example in published units','SI field','US label','SI label'],
[('CDC codebook and units',codebook),('CDC NHANES 2021–23 chemistry data',url)],
f'The CDC file contains {len(df):,} unique participant records. A field beginning LBX is paired with an LBD field sharing the same suffix plus SI. After rounding binary storage noise to six decimals, the script counts distinct source values for every reported SI value. The percentage counts all complete pairs sharing an SI value with another source value. Examples use the most common such SI value, breaking ties by the smaller number.',
'These are recorded values from one US survey. No clinical error or software defect is implied. Original and SI units vary with the analyte and both field labels are in the download. A zero applies only to the values observed here.',
'Highest affected percentage first, then field code.',
[f'{r[1]} · {r[6]}. Import both originals and check the export retains them separately.' for r in rows[:3]],
f'{k} of {len(rows)} blood tests lose detail if only the SI value is kept',
f'Among {nonempty:,} complete pairs of results, {sum(r[3] for r in rows):,} share a reported SI value with a different original value on the same test. {rows[0][1]} has the largest share at {rows[0][2]}%. A software team can use the examples below to check whether importing and exporting a result preserves its original value and unit.')
