import os
from pathlib import Path
import json,sys,csv,subprocess
from collections import Counter
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader
here=Path(__file__).resolve().parent
partial='--partial' in sys.argv
root=here.parent/('preview' if partial else 'results')
out=root/'TON-SBT-activity-fiscalforever.pdf'
W,H=A4
c=Canvas(str(out),pagesize=A4)
c.setAuthor('@fiscalforever');c.setTitle('Активность владельцев SBT в сети TON')
for key,name in [('R','segoeui'),('M','seguisb'),('B','segoeuib')]:
    fm.registerFont(TTFont(key,str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/(name+'.ttf'))))
ink='#10283E';body='#253F54';muted='#50677A';blue='#0664AE';teal='#087C74';pale='#ECF4FB';rule='#D5E1EC'
L=42;R=W-L;A=R-L
stats=json.loads((root/'summary.json').read_bytes());s=stats['1'];s50=stats['50'];one=stats['single']
entries=list(csv.DictReader((root/'03_collectibles_only.csv').open(encoding='utf-8-sig')))
review=list(csv.DictReader((root/'review.csv').open(encoding='utf-8-sig')))
def fmt(v):return f'{v:,}'.replace(',',' ')
def pct(n,d=None):
    v=100*n/(d or s['total'])
    return ('<0,01%' if v and v<.01 else f'{v:.2f}%'.replace('.',','))
def put(x,y,t,size=11,face='R',color=ink,right=False):
    w=fm.stringWidth(t,face,size)
    if right:x-=w
    assert x>=L-1 and x+w<R+1, (t,w)
    c.setFillColor(HexColor(color));c.setFont(face,size);c.drawString(x,H-y,t)
    return w
def rect(x,y,w,h,color,r=0):
    c.setFillColor(HexColor(color));c.roundRect(x,H-y-h,w,h,r,stroke=0,fill=1)
def line(y,x=L,end=R,color=rule):rect(x,y,end-x,.7,color)
def para(y,content,maxY,size=11.2,leading=16,x=L,width=A,col=body):
    import re
    content=re.sub(r'(?<=\d) (?=\d{3}\b|SBT\b|TON\b)','\u00a0',content)
    text=''
    for word in content.split(' '):
        test=(text+' '+word).strip()
        if fm.stringWidth(test,'R',size)>width:
            put(x,y,text,size,'R',col);text=word;y+=leading
        else:text=test
    put(x,y,text,size,'R',col)
    if y>maxY:print('OVER',y,maxY,text)
def title(y,t):put(L,y,t,16,'B')
def top(num,label,name):
    rect(L,32,5,13,blue,1);rect(L+8,26,5,19,teal,1)
    put(L+22,43,'TON SOCIETY   /   TON ID',9.6,'B',blue);put(R,43,label+'     /     0'+str(num),9.4,'M',muted,True)
    line(57)
    put(L,98,name,25.7,'B')
def foot(n):
    line(777);put(L,801,'Данные по 11 декабря 2026 года включительно  ·  UTC',9.2,'M',muted)
    if n==1:put(R,801,'1 / 2',10,'B',blue,True)
    else:put(R,802,'@fiscalforever',15,'B',blue,True)
    c.showPage()
def table(y,widths,labels,rows,h=24):
    rect(L,y,A,24,pale,3)
    xs=[L+9]+[L+w for w in widths]
    for j,t in enumerate(labels):put(xs[j],y+16,t,9.7,'B',blue,j>0)
    for i,row in enumerate(rows):
        top=y+24+i*h
        for j,t in enumerate(row):
            put(xs[j],top+h*.67,t,10.9,'M' if j==1 else 'R',ink if j<2 else body,j>0)
        line(top+h)
def link(x,y,label,url):
    w=put(x,y,label,10.4,'M',blue)
    line(y+2.5,x,x+w,'#8BB7DB');c.linkURL(url,(x,H-y-4,x+w,H-y+12),relative=0,thickness=0)
def count(k):return fmt(s[k])
def low(g):return sum(g['other_tx_counts'].get(k,0) for k in ['1','2'])
top(1,'ИСТОРИЯ АДРЕСОВ','Активность владельцев SBT в сети TON')
para(127,f"Проверили {count('total')} адресов с {count('tokens')} бейджами. У {count('only_collectibles')} адресов все исходящие сообщения другим адресам были запросами на выпуск SBT или NFT. Это {pct(s['only_collectibles'])} выборки.",158,11.6,17)
rect(L,173,A,69,ink,7)
for i,(k,label) in enumerate([('before','До первого SBT'),('after','После последнего SBT'),('only_collectibles','Только сбор SBT или NFT')]):
    x=L+15+i*169
    if i:rect(x-13,188,.7,40,'#415C72')
    put(x,205,count(k),20,'B','#FFFFFF');put(x,225,label,10,'M','#CDE4F5')
title(274,'Три выборки по исходящим операциям')
for i,(name,k) in enumerate([('До первого SBT','before'),('После последнего SBT','after'),('Только сбор','only_collectibles')]):
    y=292+i*23
    put(L,y+9,name,10.7,'M',body)
    rect(180,y,302,10,'#E7EFF6',2);rect(180,y,302*s[k]/s['total'],10,teal if i==2 else blue,0)
    put(R,y+9,pct(s[k]),11,'B',ink,True)
para(378,f"В первые две выборки одновременно попали {count('before_and_after')} адресов. Таблица ниже учитывает каждый адрес один раз.",402,10.5,15,col=muted)
title(429,'Как распределились адреса')
keys=[('До и после','before_and_after'),('Только до первого SBT¹','before_only'),('Только после последнего SBT¹','after_only'),('Только в период сбора','between_only'),('Только запросы на выпуск SBT','only_sbt'),('Запросы на выпуск SBT и других NFT','sbt_and_nft'),('Недостаточно данных','other_review')]
table(444,[309,408,A-9],['Другая активность','Адреса','Доля всех','Из них 50+ SBT'],[(name,count(k),pct(s[k]),fmt(s50[k])) for name,k in keys],23)
para(658,'¹ Для групп «только до» и «только после» учитываются два внешних периода. У этих адресов могли быть операции и во время сбора.',680,10.1,14,col=muted)
rect(L,696,A,62,'#EAF7F4',6)
para(715,f"В группе «только сбор» у {fmt(one['only_collectibles'])} адресов всего один SBT, у остальных {fmt(s['only_collectibles']-one['only_collectibles'])} их два или больше. Если допустить только запросы на выпуск и активацию кошелька, останется {count('only_mints_and_activation')} адресов. Это само по себе не доказывает фарминг.",753,10.4,14.5,L+14,A-28,teal)
foot(1)
top(2,'ПРОВЕРКА И МЕТОДИКА','Что меняется для владельцев 50+ SBT')
para(127,'У всех 442 адресов с 50 и более бейджами нашлись другие исходящие операции. Если убрать группу «только сбор», условный бюджет по 10 TON на адрес останется прежним и составит 4 420 TON.',163,11.5,16.7)
table(179,[236,317,405,A-9],['Число SBT','Адреса','До','После','Только сбор'],[(label,fmt(v['total']),fmt(v['before']),fmt(v['after']),fmt(v['only_collectibles'])) for label,v in [('Ровно один',one),('10 и более',stats['10']),('50 и более',s50),('100 и более',stats['100']),('200 и более',stats['200'])]],23.4)
para(338,'Группы пересекаются. В группе «только сбор» максимум 12 SBT на одном адресе.',349,10.2,14,col=muted)
title(375,'Минимальная активность')
para(398,f"Ещё у {fmt(low(s))} адресов ({pct(low(s))}) нашлись всего одна или две другие исходящие транзакции. Среди владельцев 50+ SBT такой адрес один. У него 70 бейджей, один перевод TON и один перевод токенов. Такие адреса отмечены в реестре.",446,11.2,16)
title(478,'Как проверяли историю')
para(501,'Границы сбора — первое появление в архиве самого раннего и самого позднего SBT. Операции в ту же секунду отнесли к периоду сбора. После последнего SBT прошло минимум 143 дня. Сжатые бейджи без отдельного контракта не учтены.',538,10.9,15.5)
para(558,'Другой активностью считали исходящие переводы и вызовы контрактов, в том числе переводы NFT. Исключили входящие сообщения, автоматические возвраты, переводы себе и запросы на выпуск с кодом 0x013a3ca6. Отправка не гарантирует успешный выпуск.',608,10.9,15.5)
para(629,'Для 60 847 адресов проверили всю исходящую историю, для остальных — операции на границах периодов. Для группы «только сбор» сверили хеши в TON Center и TonAPI. У шести адресов не подтверждён тип контракта, у одного нет истории. Все семь вынесены отдельно.',681,10.9,15.5)
line(699)
put(L,721,'Данные и документация',11.6,'B')
link(L,746,'Архив TON ETL','https://github.com/ton-studio/ton-etl/blob/main/datalake/README.md')
link(196,746,'TON Center API v3','https://docs.ton.org/ecosystem/api/toncenter/v3/overview')
link(366,746,'TonAPI','https://tonapi.io/api-v2')
foot(2);c.save()
doc=PdfReader(f'{out}');assert len(doc.pages)==2 and doc.pages[1].extract_text().strip().endswith('@fiscalforever')
from shutil import which
pdftoppm=which('pdftoppm')
if pdftoppm:
    subprocess.run([str(pdftoppm),'-png','-scale-to','1040',str(out),str(here/'preview')],check=True)
print(out,out.stat().st_size)
