import csv,sys,urllib.parse
UR={'Opening':'پچھلا بقایا','Apr-26':'اپریل','May-26':'مئی','Jun-26':'جون','Jul-26':'جولائی','Aug-26':'اگست','Sep-26':'ستمبر','Oct-26':'اکتوبر','Nov-26':'نومبر','Dec-26':'دسمبر','Jan-27':'جنوری','Feb-27':'فروری','Mar-27':'مارچ'}
rows=list(csv.DictReader(open(sys.argv[1])));out=[]
for r in rows:
    p=int(r['Pending']);r['Message']='';r['WhatsApp']=''
    if p>0 and r['Mobile OK']=='Yes':
        kids=r['Children'] or f"{r['Student']} ({r['Class']})"
        m=[UR.get(x.strip(),x.strip()) for x in r['Due Months'].split(',') if x.strip()]
        months=f" ({'، '.join(m)})" if m else ''
        msg=(f"السلام علیکم محترم {r['Father']} صاحب،\n"
             f"التربیہ سکول سسٹم کی جانب سے فیس کی یاد دہانی:\n"
             f"آپ کے بچوں {kids} کی فیس کے {p:,} روپے بقایا ہیں{months}۔\n"
             f"براہِ کرم جلد از جلد اسکول آفس میں جمع کروا دیں۔ اگر آپ ادا کر چکے ہیں تو اس پیغام کو نظر انداز کر دیں۔\n"
             f"شکریہ — ATSS")
        r['Message']=msg
        r['WhatsApp']=f'=HYPERLINK("https://wa.me/{r["Mobile"]}?text={urllib.parse.quote(msg)}","WhatsApp ✉")'
    out.append(r)
out.sort(key=lambda r:(-int(r['Pending']),int(r['No'])))
cols=['No','Student','Class','Father','Mobile','Pending','Due Months','Due Count','WhatsApp','Status','Children','Family Total','Collected','Mobile OK','Message']
w=csv.DictWriter(open(sys.argv[2],'w',newline=''),fieldnames=cols,extrasaction='ignore');w.writeheader();w.writerows(out)
d=[r for r in out if int(r['Pending'])>0]
print('families with dues',len(d),'with link',sum(1 for r in d if r['WhatsApp']),'3+ months',sum(1 for r in d if int(r['Due Count'])>=3),'top',[(r['Student'],r['Pending']) for r in d[:3]])
