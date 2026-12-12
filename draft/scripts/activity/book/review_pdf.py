import os
from review_data import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader
import subprocess, re
for key,face in [('R','segoeui'),('M','seguisb'),('B','segoeuib'),('G','georgia'),('N','consola')]:
 fm.registerFont(TTFont(key,str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/(face+'.ttf'))))
W,H=A4;L=42;R=W-L;A=R-L
navy='#102C40';ink='#162F40';body='#294354';muted='#496476';teal='#006D68';mint='#83D8C9';gold='#E5B578';pale='#E8F5F1';grey='#EFF3F6';line='#D3DEE3';white='#FFFFFF'
def rect(x,y,w,h,co):
 c.setFillColor(HexColor(co));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def rule(y,x=L,x2=R,co=line,h=.7):rect(x,y,x2-x,h,co)
def tx(x,y,s,z=11,f='R',co=ink,align='l',mw=None):
 wd=fm.stringWidth(s,f,z)
 if mw and wd>mw:
  if wd>mw*1.08: print('FIT',lang,pg,y,s,round(wd),mw)
  z*=mw/wd;wd=mw
 x-={'r':wd,'c':wd/2,'l':0}[align]
 assert x>=L-.2 and x+wd<=R+.2,(s,x,wd)
 c.setFillColor(HexColor(co));c.setFont(f,z);c.drawString(x,H-y,s)
 return wd
def para(x,y,txt,w=A,z=11,dy=16,limit=775,co=body,f='R'):
 txt=re.sub(r'(?<=\d) (?=\d{3}\b|SBT\b|TON\b)','\u00a0',txt)
 s=''
 for word in txt.split(' '):
  candidate=(s+' '+word).strip()
  if fm.stringWidth(candidate,f,z)>w:
   tx(x,y,s,z,f,co);y+=dy;s=word
  else:s=candidate
 tx(x,y,s,z,f,co)
 if y>limit:print('OVER',lang,pg,y,limit,txt[:38])
def fmtn(n):return f'{n:,}'.replace(',',t(',',' '))
def pct(n,d=78277):return f'{n*100/d:.2f}%'.replace('.',t('.',','))
def head(n,label='',name=''):
 global pg
 pg=n
 if n==1:
  rect(0,0,W,244,navy)
  c.saveState();path=c.beginPath();path.rect(0,H-244,W,244);c.clipPath(path,stroke=0)
  for i in range(17):
   c.setLineWidth(.5);c.setStrokeColor(HexColor('#265363'))
   c.circle(W+40+i*1.2,H-210,72+i*7,fill=0,stroke=1)
  c.restoreState()
 for i,h in enumerate((7,12,17)):rect(L+i*5,43-h,3,h,mint if n==1 else teal)
 tx(L+23,42,'TON   /   '+t('ON-CHAIN REVIEW','АНАЛИЗ БЛОКЧЕЙНА'),9.6,'B',white if n==1 else navy)
 tx(R,42,t('11 DEC 2026','11 ДЕК 2026')+'     /     UTC',9.5,'M',mint if n==1 else muted,'r')
 rule(57,co='#395667' if n==1 else line)
 if n!=1:
  tx(L,85,f'0{n}    /    '+label,9.7,'B',teal)
  tx(L,126,name,28,'G',ink,mw=A)
def foot():
 rule(785)
 tx(L,806,'TON Society   /   TON ID',9,'M',muted)
 tx(R,806,'0%d     /     04'%pg,9.5,'M',muted,'r')
 if pg==4:tx(W/2,807,'@fiscalforever',12,'B',teal,'c')
 c.showPage()
def heading(y,txt):tx(L,y,txt,18,'G',ink,mw=A)
def table(y,widths,hdr,vals,ht=31,hh=31,z=10.6,em=True):
 assert abs(sum(widths)-A)<.01
 rect(L,y,A,hh,navy)
 x=L
 for i,(w,s) in enumerate(zip(widths,hdr)):
  parts=s.split('|')
  for j,q in enumerate(parts):tx(x+9 if not i else x+w-8,y+hh*.5+3+(j-(len(parts)-1)/2)*12,q,9.5,'M',white,'l' if not i else 'r',w-14)
  x+=w
 for k,row in enumerate(vals):
  top=y+hh+k*ht;strong=k==len(vals)-1 and em
  if strong or k%2==1:rect(L,top,A,ht,pale if strong else grey)
  x=L
  for i,(w,v) in enumerate(zip(widths,row)):
   tx(x+9 if not i else x+w-8,top+ht/2+3.7,v,z,'B' if strong else 'M' if i else 'R',teal if strong else ink,'l' if not i else 'r',w-14)
   x+=w
 rule(y+hh+len(vals)*ht)
def box(y,h,ttl,text):
 rect(L,y,A,h,pale);rect(L,y,3,h,teal)
 tx(L+15,y+22,ttl,11.5,'B',teal,mw=A-30)
 para(L+15,y+43,text,A-31,10.6,15,y+h-8)
def url(x,y,label,dest):
 wd=tx(x,y,label,10.2,'M',teal);rule(y+3,x,x+wd,teal,.5);c.linkURL(dest,(x,H-y-5,x+wd,H-y+11),relative=0,thickness=0)
def page1():
 head(1)
 tx(L,89,t('ACTIVITY REVIEW     /     EXECUTIVE SUMMARY','ОБЗОР АКТИВНОСТИ     /     ОСНОВНЫЕ ВЫВОДЫ'),9.4,'B',gold)
 tx(L,139,t('Activity of SBT holders','Активность владельцев SBT'),32,'G',white,mw=A-15)
 tx(L,179,t('Did these addresses do anything beyond requesting badges?','Использовали ли кошельки для других операций?'),14,'M',white,mw=A-20)
 tx(L,215,t('226,432 soulbound tokens (SBTs)     /     78,277 unique TON addresses','226 432 непередаваемых токена (SBT)     /     78 277 уникальных адресов TON'),11,'M',mint,mw=A-24)
 tx(L,280,t('01    /    MAIN FINDING','01    /    ГЛАВНЫЙ ВЫВОД'),9.7,'B',teal)
 tx(L,340,pct(77887),35,'G',teal,mw=144)
 para(L+163,308,t('We found other outgoing activity at 77,887 addresses. This includes transfers and contract calls outside the badge minting process.','У 77 887 адресов нашлись другие исходящие операции. Они отправляли переводы или вызывали контракты помимо запросов на выпуск бейджей.'),A-163,11.6,16.8,361)
 rule(378)
 heading(411,t('How the addresses were classified','Как распределились адреса'))
 table(429,[A-172,90,82],t(['Observed outgoing activity','Addresses','Share'],['Исходящие операции','Адреса','Доля']),[[s,fmtn(n),pct(n)] for s,n in [(t('At least one other transaction','Есть другие транзакции'),77887),(t('Only SBT or NFT mint requests','Только запросы на выпуск SBT или NFT'),383),(t('Insufficient evidence','Недостаточно данных'),7),(t('All addresses','Все адреса'),78277)]],30)
 para(L,604,t('Each address appears once. We rounded the shares to two decimal places.','Каждый адрес учтён один раз. Доли округлены до двух знаков после запятой.'),A,9.7,14,619,muted)
 box(633,93,t('All 442 addresses with 50 or more badges had other activity','У всех 442 адресов с 50 и более SBT были другие операции'),t('Of these, 438 had activity in both periods. Two had activity before the first badge only, one after the last badge only, and one only during collection.','У 438 адресов были операции и до первого, и после последнего SBT. У двух — только до, у одного — только после, ещё у одного — только во время сбора.'))
 para(L,747,t('Activity alone cannot establish who controls an address or whether someone coordinated multiple wallets to collect rewards.','По одним транзакциям нельзя установить владельца адреса или доказать, что он управлял несколькими кошельками для получения наград.'),A,10.2,14,765,muted)
 foot()
def page2():
 head(2,t('READING THE FIGURES','КАК ЧИТАТЬ ЦИФРЫ'),t('What do “before” and “after” mean?','Что означают «до» и «после»?'))
 para(L,156,t('For each address, “before” means earlier than its first recorded SBT. “After” means later than its last. We look for at least one other outgoing transfer or contract call in each period.','«До» означает время раньше первого SBT конкретного адреса, «после» — позже его последнего SBT. В каждом периоде мы искали хотя бы один другой исходящий перевод или вызов контракта.'),A,11.2,16,192)
 tx(L,217,t('ADDRESS EXAMPLE     /     REGISTER ID 27146     /     2025','ПРИМЕР ИЗ РЕЕСТРА     /     ID 27146     /     2025 ГОД'),9.6,'B',teal)
 rect(L,231,A,99,grey)
 rule(276,L+70,R-70,'#9DB5BE',1.1)
 for j,(label,event) in enumerate(zip(t(['4 Sep','4 Oct','5 Oct'],['4 сентября','4 октября','5 октября']),t(['Sent TON','SBT recorded','Sent TON again'],['Перевод TON','Единственный SBT','Ещё один перевод TON']))):
  x=L+A*(j+.5)/3
  tx(x,259,label,11.4,'B',ink,'c')
  c.setFillColor(HexColor(teal if j!=1 else '#AF7332'));c.circle(x,H-276,4.7,fill=1,stroke=0)
  tx(x,304,event,10.4,'M',body,'c',A/3-9)
 para(L,352,t('This address belongs to both lists. In the table below it appears once, in the first row.','Адрес попал в оба списка. В таблице ниже он учтён один раз, в первой строке.'),A,10.6,15,370)
 heading(394,t('The 51,185 addresses with exactly one SBT','51 185 адресов с одним SBT'))
 vals=t(['Before and after the badge','Before the badge only','After the badge only','Only SBT or NFT mint requests','Insufficient evidence','All addresses with one SBT'],['И до, и после бейджа','Только до бейджа','Только после бейджа','Только запросы на выпуск SBT или NFT','Недостаточно данных','Все адреса с одним SBT'])
 table(410,[A-187,90,97],t(['Other outgoing activity','Addresses','Share of 51,185'],['Другие операции','Адреса','Доля от 51 185']),[[s,fmtn(v),pct(v,51185)] for s,v in zip(vals,[39254,10667,914,345,5,51185])],26,28)
 rect(L,616,A,112,pale);rect(L,616,3,112,teal)
 tx(L+15,638,t('How to avoid double counting','Как избежать двойного счёта'),11.5,'B',teal)
 for k,(lab,expression) in enumerate(zip(t(['Active before','Active after','Distinct addresses with other activity'],['Активность до бейджа','Активность после бейджа','Разных адресов с другими операциями']),[[39254,10667,49921],[39254,914,40168],[49921,40168,39254,50835]])):
  y=663+k*23;tx(L+15,y,lab,10.7,'M',body)
  nums=list(map(fmtn,expression));eq=nums[0]+' + '+nums[1]+(' − '+nums[2] if k==2 else '')+' = '+nums[-1]
  tx(R-15,y,eq,11.2,'B' if k==2 else 'M',teal if k==2 else ink,'r')
 para(L,752,t('The remaining 350 addresses comprise 345 with only mint requests and 5 unresolved cases.','Из оставшихся 350 адресов у 345 были только запросы на выпуск, ещё 5 требуют проверки.'),A,10.3,14,770,muted)
 foot()

def page3():
 head(3,t('RESULTS BY BADGE COUNT','РЕЗУЛЬТАТЫ ПО ЧИСЛУ БЕЙДЖЕЙ'),t('Activity by number of SBTs','Активность по числу SBT'))
 para(L,156,t('We found other activity before the first SBT at 76,371 addresses and after the last at 64,526. The 63,021 active in both periods appear once in the first activity column. Each row sums to the total on the right.','До первого SBT другие операции были у 76 371 адреса, после последнего — у 64 526. Общие для двух списков 63 021 адрес учтены один раз в столбце «До и после». Сумма шести групп даёт итог строки.'),A,11.1,16,191)
 hdr=t(['SBTs per|address','Before|and after','Before|only','After|only','During|only','Mint|only','Unresolved','Total'],['SBT на|адрес','До и|после','Только|до','Только|после','Только в|периоде','Только|выпуск','Неясно','Всего'])
 table(203,[68,65,65,60,64,60,68,A-450],hdr,[[name]+[fmtn(i) for i in v+[sum(v)]] for name,v in zip(bands+[t('All','Все')],counts+[total])],26,39,10.3)
 para(L,447,t('“Before only” and “after only” describe the two outside periods. These addresses may also have activity during collection. “During only” includes the first and last badge timestamps.','«Только до» и «только после» описывают два периода вне сбора. У этих адресов могли быть операции и во время сбора. В период сбора входят и секунды появления первого и последнего SBT.'),A,10,14.5,482,muted)
 heading(517,t('Badge counts for the 383 mint-only addresses','Сколько SBT у тех, кто только собирал бейджи'))
 for j,(txt,n) in enumerate(zip(t(['One SBT','Two to nine SBTs','Ten or more SBTs'],['Один SBT','От 2 до 9 SBT','10 SBT и более']),[345,37,1])):
  y=536+j*23;tx(L,y+9,txt,10.7,'M');rect(L+137,y,278,10,grey);rect(L+137,y,278*n/383,10,teal)
  tx(R-61,y+9,str(n),10.8,'B',ink,'r');tx(R,y+9,pct(n,383),10,'M',muted,'r')
 para(L,625,t('Of these 383 addresses, 351 requested only SBTs and 32 also requested other NFTs. Just 38 held more than one SBT. The largest holding in this group was 12.','Из 383 адресов 351 запрашивал только SBT, ещё 32 — также другие NFT. Больше одного SBT было у 38 адресов. Максимум в группе — 12 SBT.'),A,10.8,15,660)
 box(676,91,t('A separate check for very low activity','Отдельная проверка минимальной активности'),t('Exactly 1,488 addresses had only one or two other outgoing transactions. They already appear in the first four activity groups. Just one of them held 50 or more SBTs. That address held 70.','У 1 488 адресов нашлись всего одна или две другие исходящие транзакции. Эти адреса уже включены в первые четыре группы. Лишь один из них входит в группу от 50 SBT. У него 70 бейджей.'))
 foot()
def page4():
 head(4,t('SCOPE AND EVIDENCE','ОХВАТ И ИСТОЧНИКИ'),t('Method and limitations','Методика и ограничения'))
 sections=[
 (t('Population and time window','Выборка и период наблюдения'),t('We linked 226,432 SBTs from TON Society and TON ID to 78,277 addresses using the TON ETL archive. Badge records span 28 May 2024 to 21 July 2026. We reviewed activity through 11 December 2026 UTC, allowing at least 143 days after each address’s last SBT.','По архиву TON ETL сопоставили 226 432 SBT от TON Society и TON ID с 78 277 адресами. Бейджи появились с 28 мая 2024 по 21 июля 2026 года. Историю проверили по 11 декабря 2026 года включительно, UTC. После последнего SBT у каждого адреса прошло не менее 143 дней.')),
 (t('What counts as activity','Что считали активностью'),t('We counted outgoing transfers, including NFT transfers, and contract calls. We excluded incoming messages, automatic bounces, self-transfers and mint requests with code 0x013a3ca6. An outgoing request does not guarantee that a contract fulfilled it.','Учитывали исходящие переводы, включая переводы NFT, и вызовы контрактов. Исключили входящие сообщения, автоматические возвраты, переводы себе и запросы на выпуск с кодом 0x013a3ca6. Отправка запроса не гарантирует, что контракт его выполнил.')),
 (t('Coverage and cross-checks','Полнота проверки'),t('We reviewed all available outgoing messages for 60,847 addresses. For the other 17,430 we checked whether activity occurred on either side of the collection period. For all 383 mint-only addresses we verified collection contracts and matched outgoing message hashes across TON Center and TonAPI.','Для 60 847 адресов проверили всю доступную исходящую историю. Для остальных 17 430 проверили периоды до и после сбора в объёме, достаточном для классификации. Для всех 383 адресов только с выпуском проверили контракты коллекций и сверили хеши исходящих сообщений в TON Center и TonAPI.')),
 (t('Exceptions and a stricter test','Исключения и более строгий критерий'),t('Six addresses contacted contracts whose purpose we could not confirm. One had no available history. We kept all seven unresolved. Excluding extra wallet calls without outgoing messages, apart from activation, reduces the mint-only group from 383 to 374.','Шесть адресов обращались к контрактам неясного назначения. Ещё у одного нет доступной истории. Все семь вынесены отдельно. Если исключить прочие вызовы без исходящих сообщений, кроме активации, в группе только с выпуском останется 374 адреса из 383.')),
 (t('What the evidence can establish','Пределы выводов'),t('The review covers visible on-chain badges. Compressed badges without separate contracts and off-chain actions are outside its scope. One person may control several addresses. These findings cannot determine intent, prove farming or establish eligibility for compensation.','В выборку вошли видимые в блокчейне бейджи. Сжатые бейджи без отдельного контракта и действия вне сети не учитывались. Один человек может управлять несколькими адресами. По этим данным нельзя доказать фарминг, установить намерения или право на компенсацию.'))]
 for j,((label,txt),y) in enumerate(zip(sections,[166,275,377,492,597])):
  tx(L,y,'0'+str(j+1),11,'B',teal);tx(L+34,y,label,13,'B',ink)
  para(L+34,y+22,txt,A-34,10.3,14.35,y+82)
 rule(692)
 tx(L,714,t('SOURCE DOCUMENTATION','ДОКУМЕНТАЦИЯ ИСТОЧНИКОВ'),9.4,'B',muted)
 url(L,738,'TON ETL','https://github.com/ton-studio/ton-etl/blob/main/datalake/README.md')
 url(L+120,738,'TON Center API v3','https://docs.ton.org/ecosystem/api/toncenter/v3/overview')
 url(L+302,738,'TonAPI','https://tonapi.io/api-v2')
 tx(L,764,t('Analytical review of public data. No independent assurance opinion is expressed.','Аналитический обзор открытых данных. Независимое аудиторское заключение не выдавалось.'),9.5,'R',muted,mw=A)
 foot()
for lang in ['EN','RU']:
 t=pick(lang)
 file=P/f'TON-SBT-Activity-{lang}.pdf'
 c=Canvas(str(file),pagesize=A4);c.setTitle(t('TON | Activity of SBT holders','TON | Активность владельцев SBT'));c.setAuthor('@fiscalforever')
 for i,fn in enumerate((page1,page2,page3,page4)):
  c.bookmarkPage(str(i));c.addOutlineEntry(t(['Findings','Timing explained','Badge counts','Method and limitations'],['Выводы','Как читать цифры','Число бейджей','Методика и ограничения'])[i],str(i))
  fn()
 c.save()
 pdf=PdfReader(file);assert len(pdf.pages)==4 and pdf.pages[-1].extract_text().strip().endswith('@fiscalforever')
 assert len(pdf.pages[-1]['/Annots'])==3
 from shutil import which
 exe=which('pdftoppm')
 if exe:
     subprocess.run([str(exe),'-png','-scale-to','1080',str(file),str(Path(__file__).parent/('proof-'+lang))],check=True)
 print(file,file.stat().st_size)
