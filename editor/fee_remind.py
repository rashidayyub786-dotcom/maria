import csv,sys,urllib.parse
UR={'Opening':'پچھلا بقایا','Apr-26':'اپریل','May-26':'مئی','Jun-26':'جون','Jul-26':'جولائی','Aug-26':'اگست','Sep-26':'ستمبر','Oct-26':'اکتوبر','Nov-26':'نومبر','Dec-26':'دسمبر','Jan-27':'جنوری','Feb-27':'فروری','Mar-27':'مارچ'}
rows=list(csv.DictReader(open(sys.argv[1])));out=[]
for r in rows:
    p=int(r['Pending']);r['Message']='';r['WhatsApp']=''
    if p>0 and r['Mobile OK']=='Yes':
        kids=r['Children'] or f"{r['Student']} ({r['Class']})"
        m=[UR.get(x.strip(),x.strip()) for x in r['Due Months'].split(',') if x.strip()]
        months=f" ({'، '.join(m)})" if m else ''
        kid1=kids.split(';')[0].split(',')[0].split(' (')[0].strip()
        n=int(r['Due Count'])
        if p>=20000:n=max(n,4)
        elif p>=8000:n=max(n,2)
        if n<=1:
            msg=(f"السلام علیکم محترم {r['Father']} صاحب،\n"
                 f"{kid1} ہمارے اسکول کا روشن ستارہ ہے، اور اس کی محنت دیکھ کر ہمیں خوشی ہوتی ہے۔ "
                 f"وقت پر جمع کی گئی فیس سے ہم بچوں کے لیے بہتر اساتذہ، کتابیں اور سہولتیں برقرار رکھ پاتے ہیں۔\n"
                 f"آپ کی فیس {p:,} روپے ابھی باقی ہے، براہِ کرم اس ہفتے جمع کروا کر اپنے بچوں کے روشن مستقبل میں ہمارا ساتھ دیں۔\n"
                 f"اگر جمع کروا چکے ہیں تو شکریہ، اس پیغام کو نظر انداز کر دیں۔\n"
                 f"— التربیہ سکول سسٹم، \"ہر بچہ مستقبل کا ستارہ\"")
        elif n<=3:
            msg=(f"السلام علیکم محترم {r['Father']} صاحب،\n"
                 f"ہم دل سے چاہتے ہیں کہ {kids} کی تعلیم بغیر کسی رکاوٹ کے جاری رہے، کیونکہ ان کا ہر دن ان کے مستقبل کی بنیاد ہے۔\n"
                 f"آپ کی فیس {p:,} روپے کافی دنوں سے بقایا ہے۔ ہماری درخواست ہے کہ اسے جلد از جلد جمع کروا دیں، "
                 f"یا اگر یکمشت ممکن نہ ہو تو اسکول آفس سے رابطہ کر کے آسان قسطیں طے کر لیں۔\n"
                 f"آپ کے تعاون کا شکریہ۔\n"
                 f"— التربیہ سکول سسٹم، \"ہر بچہ مستقبل کا ستارہ\"")
        else:
            msg=(f"السلام علیکم محترم {r['Father']} صاحب،\n"
                 f"{kids} کا مستقبل ہمارے لیے بہت اہم ہے، اور ہم آپ کے ساتھ مل کر ہر مشکل کا حل نکالنا چاہتے ہیں۔\n"
                 f"آپ کی فیس {p:,} روپے کافی عرصے سے بقایا ہے۔ براہِ کرم اس ہفتے کسی بھی دن اسکول آفس تشریف لائیں "
                 f"یا اس نمبر پر جواب دیں، تاکہ ہم آپ کی سہولت کے مطابق ادائیگی کا آسان طریقہ طے کر سکیں۔\n"
                 f"اللہ آپ کے بچوں کو کامیاب کرے۔\n"
                 f"— التربیہ سکول سسٹم، \"ہر بچہ مستقبل کا ستارہ\"")
        r['Message']=msg
        r['WhatsApp']=f'=HYPERLINK("https://wa.me/{r["Mobile"]}?text={urllib.parse.quote(msg)}","WhatsApp ✉")'
    out.append(r)
out.sort(key=lambda r:(-int(r['Pending']),int(r['No'])))
cols=['No','Student','Class','Father','Mobile','Pending','Due Months','Due Count','WhatsApp','Status','Children','Family Total','Collected','Mobile OK','Message']
w=csv.DictWriter(open(sys.argv[2],'w',newline=''),fieldnames=cols,extrasaction='ignore');w.writeheader();w.writerows(out)
d=[r for r in out if int(r['Pending'])>0]
print('families with dues',len(d),'with link',sum(1 for r in d if r['WhatsApp']),'3+ months',sum(1 for r in d if int(r['Due Count'])>=3),'top',[(r['Student'],r['Pending']) for r in d[:3]])
