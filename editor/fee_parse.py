# usage: python3 parse2.py register.pdf out.csv  -> family-wise fee rows for the Parents agent
import pdfplumber,re,csv,sys,json
M=['Opening','Apr 26','May 26','Jun 26','Jul 26','Aug 26','Sep 26','Oct 26','Nov 26','Dec 26','Jan 27','Feb 27','Mar 27']
num=lambda s:int(re.sub(r'[^\d]','',s)) if s and re.search(r'\d',s) else 0
rows=[]
with pdfplumber.open(sys.argv[1]) as pdf:
    for p in pdf.pages:
        for tb in p.extract_tables():
            h=None
            for r in tb:
                if r and r[0]=='#':h=r;continue
                if not r or not (r[0] or '').strip().isdigit():continue
                d=dict(zip(h,[(c or '').strip() for c in r]))
                ps=d['Primary Student'].split('\n');cls=ps[-1];name=' '.join(ps[:-1]).strip()
                due=[m for m in M if 'Due' in d.get(m,'')]
                mob=re.sub(r'\D','',d['Mobile'])
                if re.fullmatch(r'03\d{9}',mob):mob='92'+mob[1:]
                ok=bool(re.fullmatch(r'923\d{9}',mob))
                rows.append({'No':int(d['#']),'Student':name,'Class':cls,'Father':' '.join(d['Father'].split()),'Mobile':mob,'Mobile OK':'Yes' if ok else 'CHECK',
                  'Children':' '.join(d['Siblings'].split()),'Family Total':num(d['Family Total']),'Collected':num(d['Collected']),'Pending':num(d['Pending']),
                  'Status':d['Status'] or 'No record','Due Months':', '.join(x.replace(' 26',"-26").replace(' 27','-27') for x in due),'Due Count':len(due)})
rows.sort(key=lambda x:x['No'])
w=csv.DictWriter(open(sys.argv[2],'w',newline=''),fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
print(len(rows),'families; pending total',sum(r['Pending'] for r in rows),'; bad mobiles',[(r['No'],r['Mobile']) for r in rows if r['Mobile OK']!='Yes'])
print('missing',sorted(set(range(1,425))-{r['No'] for r in rows}))
