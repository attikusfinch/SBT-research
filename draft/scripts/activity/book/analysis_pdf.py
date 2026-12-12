from report_data import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader
import subprocess, re
base=Path(__file__).resolve().parent
for key,weight in [('R',400),('M',500),('B',600),('G',500)]:
 fm.registerFont(TTFont(key,str(base/f'GoogleSans{weight}.ttf')))
W,H=A4;L=42;R=W-L;A=R-L
navy='#10161F';ink='#1D2633';blue='#1EAEFB';body='#27374B';muted='#465F77';teal='#006CA6';pale='#E8F6FF';grey='#F1F5F9';line='#D8E2EE';white='#FFFFFF'
def rect(x,y,w,h,co):
 c.setFillColor(HexColor(co));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def rule(y,x=L,x2=R,co=line,h=.7):rect(x,y,x2-x,h,co)
def tx(x,y,s,z=11,f='R',co=ink,align='l',mw=None):
 assert all(ord(ch) in fm.getFont(f).face.charToGlyph for ch in s),s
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
 rect(0,0,W,244 if n==1 else 57,navy)
 if n==1:
  c.saveState();path=c.beginPath();path.rect(0,H-244,W,244);c.clipPath(path,stroke=0)
  for i in range(12):
   c.setLineWidth(.6);c.setStrokeColor(HexColor('#17354A'))
   c.circle(W+80+i*1.1,H-204,111+i*7,fill=0,stroke=1)
  c.restoreState()
 c.drawImage(str(base/'ton-logo.png'),L,H-39,55.5,21,mask='auto')
 tx(L+69,32,t('Independent review','Независимый обзор')+'   /   @fiscalforever',9.6,'M',white)
 tx(R,32,t('11 DEC 2026','11 ДЕК 2026')+'     /     UTC',9.4,'M','#B3C5D7','r')
 rule(56,0,W,blue,1)
 if n!=1:
  tx(L,85,f'{n:02d}    /    '+label,9.7,'B',teal)
  tx(L,126,name,28,'G',ink,mw=A)
def foot():
 rule(785)
 tx(L,806,'TON Society   /   TON ID',9,'M',muted)
 tx(R,806,'%02d     /     10'%pg,9.5,'M',muted,'r')
 if pg==10:tx(W/2,807,'@fiscalforever',12,'B',teal,'c')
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
 rect(L,y,A,h,pale);rect(L,y,3,h,blue)
 tx(L+15,y+22,ttl,11.5,'B',teal,mw=A-30)
 para(L+15,y+43,text,A-31,10.6,15,y+h-8)
def url(x,y,label,dest):
 wd=tx(x,y,label,10.2,'M',teal);rule(y+3,x,x+wd,teal,.5);c.linkURL(dest,(x,H-y-5,x+wd,H-y+11),relative=0,thickness=0)
def nfloat(n,prec=1):
 return f'{n:.{prec}f}'.replace('.',t('.',','))
def badge_label(x,y,txt):
 tx(x,y,txt,9.5,'B',teal)
def front():
 head(1)
 tx(L,90,t('INDEPENDENT ANALYSIS     /     TON SOCIETY & TON ID','НЕЗАВИСИМЫЙ АНАЛИЗ     /     TON SOCIETY И TON ID'),9.6,'B',blue)
 tx(L,141,t('SBT holders and linked wallets','Кто собирал SBT и как связаны кошельки'),27,'G',white,mw=A)
 tx(L,177,t('How TON moved between mints and what payments could cost','Движение TON между выпусками и возможная стоимость выплат'),13,'R',white,mw=A)
 tx(L,215,t('78,277 addresses     /     226,432 badges     /     Data through 11 Dec 2026','78 277 адресов     /     226 432 бейджа     /     Данные по 11 декабря 2026 г.'),11,'M','#B3C5D7')
 heading(281,t('A single badge can hide a longer chain','За одним бейджем может стоять целая цепочка'))
 para(L,309,t('In one chain, each of 22 addresses collected just one badge. After collecting it, the first wallet sent TON to the second, which then collected its own badge and sent TON on. The pattern repeated 21 times.','В одной цепочке каждый из 22 адресов получил всего один бейдж. Первый кошелёк получил SBT и отправил TON второму. Тот выпустил свой SBT и переслал TON дальше. Так повторилось 21 раз.'),A,11.4,16.5,363)
 rule(374)
 for j,(v,label,text) in enumerate([
 ('323',t('TRANSFERS','ПЕРЕВОДА'),t('Before each transfer, the recipient lacked the 0.085 TON needed for its mint request. The request was its very next transaction. Across the sample these transfers linked 466 addresses.','До перевода у получателя было меньше 0,085 TON. Его следующей операцией стал запрос на выпуск. Всего такие переводы связали 466 адресов.')),
 (fmtn(summarytx[5][0]),t('ACTIVE ADDRESSES','АКТИВНЫХ АДРЕСОВ'),t('These wallets made over 1,000 outgoing transactions each. They hold '+fmtn(summarytx[5][1])+' badges. Transaction volume alone cannot tell us whether a human or a bot controlled a wallet.','У каждого больше 1 000 исходящих транзакций. Вместе они собрали '+fmtn(summarytx[5][1])+' SBT. Число операций само по себе не позволяет отличить человека от бота.')),
 (t('17,420 TON','17 420 TON'),t('JUNIOR PILOT','JUNIOR PILOT'),t('Five addresses sent this amount in two distributions. Public data does not establish who owes money to a particular badge holder or the amount of any outstanding XP balance.','Столько отправили в двух раздачах. Публичные данные не позволяют установить, кто и сколько должен конкретному владельцу SBT. Для этого нужен реестр начислений и обменов XP.'))]):
  y=402+j*91
  tx(L,y,label,8.9,'B',teal,mw=149);tx(L,y+31,v,21,'G',ink,mw=151)
  para(L+159,y+1,text,A-159,10.8,15,y+52)
  rule(y+64)
 box(681,85,t('What the transfers show','Что можно утверждать'),t('The transfers made the next badge request possible. They do not identify a common owner. People helping each other with fees could also produce this pattern.','Деньги с одного адреса позволяли другому запросить бейдж. Это повод проверить связь кошельков. Так же могли действовать разные люди, которые помогали друг другу оплачивать выпуск.'))
 foot()
def arrow(x,y,ex,ey,color=teal):
 import math
 a=math.atan2(ey-y,ex-x);c.setStrokeColor(HexColor(color));c.setLineWidth(1.5);c.line(x,H-y,ex,H-ey)
 for a1 in [a+.56,a-.56]:c.line(ex,H-ey,ex-4*math.cos(a1),H-ey+4*math.sin(a1))
def stamp(ts):return datetime.utcfromtimestamp(ts).strftime('%H:%M:%S')
def flow():
 head(2,t('MONEY TRAIL    /    GROUP 3','МАРШРУТ TON    /    ГРУППА 3'),t('22 wallets in 94 minutes','22 кошелька за 94 минуты'))
 para(L,153,t('On 18 September 2024, all 22 wallets minted a Normie Airdrop badge. Follow the arrows to see TON move from one wallet to the next. The badges stayed with their owners.','18 сентября 2024 года все 22 кошелька получили по одному бейджу Normie Airdrop. Стрелки показывают, как TON переходили от кошелька к кошельку. Каждый бейдж оставался у своего владельца.'),A,10.9,15,190)
 es=[e for e in netlinks if e['group']==3]
 assert len(es)==21 and all(e['strong'] for e in es)
 badge_label(L,219,t('WALLET ID     /     TIME OF MINT, UTC','ID КОШЕЛЬКА     /     ВРЕМЯ ВЫПУСКА, UTC'))
 tx(R,219,t('Full addresses in Excel','Полные адреса в Excel'),9.5,'M',muted,'r')
 def loc(i):
  row,j=divmod(i,5);return (L+41+(4-j if row%2 else j)*(A-82)/4,259+row*59)
 for i,(uid,ts) in enumerate([(es[0]['sender'],es[0]['source_time'])]+[(e['recipient'],e['destination_time']) for e in es]):
  x,y=loc(i);end=i in [0,21]
  if i:
   u,v=loc(i-1)
   if v==y:
    sign=1 if x>u else -1;arrow(u+42*sign,y,x-42*sign,y)
   else:arrow(x,v+21,x,y-21)
  c.setFillColor(HexColor(navy if end else pale));c.roundRect(x-40,H-y-19,80,38,5,stroke=0,fill=1)
  tx(x,y-2,str(uid),11.6,'B',white if end else teal,'c')
  tx(x,y+11,stamp(ts),9,'R',white if end else muted,'c')
 tx(R,491,t('21 of 21 transfers','21 перевод из 21'),13,'B',teal,'r')
 tx(R,510,t('Next transaction requested a badge','Следующая операция — запрос SBT'),10,'M',ink,'r')
 rule(535)
 heading(565,t('The first transfer, step by step','Первый перевод по шагам'))
 for i,(tim,text) in enumerate([(stamp(es[0]['source_time']),t('Wallet 66992 minted its own badge.','Кошелёк 66992 получил свой бейдж.')),(stamp(es[0]['at']),t('It sent 2.188 TON to 60768, which had only 0.00169 TON.','Он отправил 2,188 TON на 60768. Там было всего 0,00169 TON.')),(stamp(es[0]['request_time']),t('Wallet 60768 sent 0.085 TON to mint its badge.','Кошелёк 60768 отправил 0,085 TON за выпуск бейджа.')),(stamp(es[1]['at']),t('Wallet 60768 passed 2.085 TON to wallet 53421.','Кошелёк 60768 перевёл 2,085 TON следующему адресу 53421.'))]):
  tx(L,591+24*i,tim,10.8,'B',teal);tx(L+73,591+24*i,text,10.8,'R',ink,mw=A-73)
 box(690,76,t('The same sequence at every step','Что повторялось на каждом шаге'),t('None of the 21 recipients had enough to send 0.085 TON before the transfer. They requested a badge between 35 seconds and 11 minutes 50 seconds after receiving TON.','Перед переводом у каждого получателя было меньше 0,085 TON. От пополнения до запроса на выпуск проходило от 35 секунд до 11 минут 50 секунд.'))
 foot()
def network_page():
 head(3,t('LINKED ADDRESSES','СВЯЗИ МЕЖДУ АДРЕСАМИ'),t('Which transfers funded the next mint?','Как связаны кошельки?'))
 para(L,155,t('We looked for direct transfers of at least 0.085 TON. The sender had to mint a badge in the hour before sending the money. The recipient had to receive the money and mint its own badge within the next hour.','Искали прямые переводы от 0,085 TON. Отправитель должен был получить SBT в течение часа до перевода, а получатель — получить деньги и выпустить свой SBT в течение часа после отправки.'),A,11,15.6,197)
 for i,(n,lab) in enumerate([(445,t('Transfers between badge mints','Переводы между выпусками SBT')),(398,t('The transfer raised the balance to at least 0.085 TON','После перевода у получателя стало хватать 0,085 TON на выпуск')),(323,t('The recipient also requested a badge as its next transaction','Из этих 398 случаев запрос SBT был следующей операцией'))]):
  y=221+45*i;tx(L,y+6,lab,10.7,'M',mw=A-64);tx(R,y+7,str(n),13,'B',teal,'r')
  rect(L,y+16,A,8,grey);rect(L,y+16,A*n/445,8,blue if i<2 else teal)
 para(L,373,t('The 445 transfers connected 602 addresses in 191 groups. The 323 transfers that passed both checks involved 466 addresses. Of those, 312 held one badge each. These are leads for review, not identified bots.','Все 445 переводов связали 602 адреса в 191 группу. В 323 переводах с обоими признаками участвовали 466 адресов. У 312 из них всего один SBT. Кто управлял кошельками, по этим данным неизвестно.'),A,10.7,15,412)
 heading(445,t('Three groups worth examining','Три группы для проверки'))
 table(461,[A-252,78,84,90],t(['Group and collections','Addresses','Transfers','Both checks *'],['Группа и коллекции','Адреса','Переводы','Оба условия *']),[[s,str(v['n']),str(v['edges']),str(v['strict'])] for s,v in zip(['1   Master / Diamond League','2   Master / Diamond / Platinum League','3   Normie Airdrop'],netgroups[:3])],28,27,10.4,False)
 para(L,592,t('* The balance rose from below 0.085 TON to at least that amount. The next transaction requested a badge. A group includes addresses linked directly or through other addresses. The groups are numbered by size on the interactive map.','* Перевод покрыл нехватку TON, следующей операцией стал запрос SBT. В группу входят все адреса, связанные переводами напрямую или через другие кошельки. Номера совпадают с картой.'),A,10,14,627,muted)
 box(643,92,t('How often did TON move from A to B to C?','Как часто TON переходили от A к B, а затем к C?'),t('In 39 groups we found a chain of at least three wallets. In 27 of those groups, a chain passed both checks at every step. Three such chains reached 10 or more wallets. See groups 1, 3 and 6 on the map.','В 39 группах нашли цепочки из трёх и более адресов. В 27 из них есть цепочка, где оба условия выполнены на каждом шаге. В группах 1, 3 и 6 такой путь прошёл через 10 и более кошельков.'))
 tx(L,759,t('Partial histories can hide links. The counts describe the transfers we could verify.','Часть истории недоступна. Показаны только связи, которые удалось проверить.'),10,'M',muted,mw=A)
 foot()

def flow26():
 head(4,t('MONEY TRAIL    /    GROUP 1','МАРШРУТ TON    /    ГРУППА 1'),t('26 addresses, one badge each','26 адресов, по одному бейджу'))
 para(L,152,t('On 25 July 2025, a sequence of 25 payments linked 26 addresses. Thirteen received a Master League badge and thirteen received a Diamond League badge. The first mint was at 08:46 UTC, the last at 10:27.','25 июля 2025 года за 1 час 41 минуту 26 адресов получили по одному SBT. У 13 это был Master League, у остальных 13 — Diamond League. Перед каждым из 25 переводов баланс получателя был нулевым.'),A,11.1,15,189)
 es=[e for e in netlinks if e['group']==1]
 assert len(es)==25 and [i+1 for i,e in enumerate(es) if not e['strong']]==[16]
 heading(221,t('TON forwarded at each step','Сколько TON передавали дальше'))
 w=(A-10)/25
 for i,e in enumerate(es):
  x=L+5+i*w;high=119*e['amount']/es[0]['amount']
  rect(x,382-high,w-4,high,blue if e['strong'] else '#A96000')
  tx(x+(w-4)/2,397,str(i+1),8.4,'M',muted,'c')
  if i in (0,4,9,15,19,24):tx(max(L+20,min(x+w/2,R-20)),374-high,nfloat(e['amount']/1e9,3),9.8,'B',teal if e['strong'] else '#874800','c')
 rule(382)
 tx(L,420,t('Step number, in chronological order. Amounts are rounded to 0.001 TON.','Номер перевода по порядку. Суммы округлены до 0,001 TON.'),9.7,'R',muted,mw=A)
 rect(L,443,A,72,pale)
 for i,(key,caption) in enumerate([(t('25 of 25','25 из 25'),t('Zero balance before receipt','Баланс до перевода — 0 TON')),(t('24 of 25','24 из 25'),t('Next transaction requested an SBT','Дальше сразу запрос SBT')),(t('50–166 sec','50–166 с'),t('From receipt to mint request','От перевода до запроса'))]):
  x=L+(i+.5)*A/3;tx(x,474,key,18,'B',teal,'c')
  tx(x,497,caption,9.5,'M',ink,'c',A/3-12)
 heading(552,t('Follow the wallet IDs','Путь по номерам кошельков'))
 para(L,575,t('Each line continues from the previous one. IDs match the register and map.','Читайте слева направо, затем переходите на следующую строку. ID совпадают с Excel и картой.'),A,10.1,14,590,muted)
 ids=[es[0]['sender']]+[e['recipient'] for e in es]
 for i,k in enumerate(ids):
  y=599+i//7*26;x=L+i%7*74
  rect(x,y,55,21,grey if i!=16 else '#FFF1D9');tx(x+27.5,y+14.4,str(k),10.4,'M',ink,'c')
  if i%7!=6 and i<25:arrow(x+58,y+10,x+70,y+10)
 para(L,730,t('At step 16, wallet 47774 received 1.100 TON. Another transaction came before the mint request. This payment appears in the route but falls outside the 323 transfers that passed both checks.','На шаге 16 кошелёк 47774 получил 1,100 TON. До запроса SBT прошла ещё одна транзакция. Этот перевод оставили на схеме, но исключили из 323 случаев, где выполнены оба условия.'),A,10.4,14.5,767)
 foot()


def activity():
 head(5,t('LIFETIME ACTIVITY','АКТИВНОСТЬ ЗА ВСЁ ВРЕМЯ'),t('How often did wallets send transactions?','Как часто пользовались кошельками?'))
 para(L,154,t('We counted outgoing transactions from each wallet’s first recorded activity through 11 December 2026, including mint requests. We call a wallet active if it made more than 1,000 outgoing transactions.','Посчитали исходящие транзакции с начала истории каждого кошелька по 11 декабря 2026 года, включая запросы на выпуск. Активным считаем кошелёк, с которого отправили больше 1 000 транзакций.'),A,11,15.6,190)
 rect(L,214,A,32,navy)
 for x,z,lab in zip([L+9,L+120,R-147,R-67,R-7],['l','l','r','r','r'],t(['Transactions','Number of addresses','Addresses','Total SBTs','Avg. SBTs *'],['Транзакций','Число адресов','Адреса','Всего SBT','В среднем *'])):
  tx(x,234,lab,9.2,'M',white,z)
 peak=max(v[0] for v in summarytx[:6])
 for i,(name,(n,b,st)) in enumerate(zip(txbands(t)[:6],summarytx[:6])):
  y=246+i*39
  if i==5:rect(L,y,A,39,pale)
  else:rule(y+38)
  tx(L+10,y+24,name,11.4,'B' if i==5 else 'M',teal if i==5 else ink)
  rect(L+120,y+14,172*n/peak,11,teal if i==5 else blue)
  for x,v in zip([R-147,R-67,R-8],[fmtn(n),fmtn(b),nfloat(b/n,2)]):tx(x,y+23,v,10.7,'B' if i==5 else 'M',teal if i==5 else ink,'r')
 para(L,503,t('* Badges per address. One address has a badge but no recorded transactions, so the chart covers 78,276 addresses. Incoming transfers do not increase these counts.','* Среднее число SBT на адрес. У одного адреса с бейджем нет истории операций. На графике остальные 78 276 адресов. Входящие переводы в расчёт не входят.'),A,10.1,14,537,muted)
 n,b,_=summarytx[5];q=summaryhi[5][0]
 heading(568,t('How many badges do active wallets hold?','Сколько бейджей у активных кошельков?'))
 for i,(label,v,tot) in enumerate(zip(t(['Share of addresses','Share of badges','Share of the 442 wallets with 50+ SBTs'],['Доля всех адресов','Доля всех бейджей','Доля среди 442 адресов с 50+ SBT']),[n,b,q],[78277,226432,442])):
  y=589+i*26;tx(L,y+9,label,10.6,'M',mw=214);rect(L+217,y,223,10,grey);rect(L+217,y,223*v/tot,10,teal);tx(R,y+9,pct(v,tot),11,'B',ink,'r')
 assert summaryhi[5][2]==7 and strict_active==8 and sum(r[2] for r in summarytx[:2])==300
 box(681,85,t('Can a highly active wallet still be part of a chain?','Может ли активный кошелёк участвовать в таких переводах?'),t(f'Of the 442 addresses with at least 50 badges, {q} were active. We found 14 of the 442 in transfers that passed both checks on page 3. Seven of those 14 were active. High activity alone cannot rule out automation.',f'Из 442 адресов с 50 и более SBT активны {q}. В переводах с обоими признаками со страницы 3 участвовали 14 из 442 адресов. Семь из этих 14 тоже активны. Большое число транзакций не исключает автоматизацию.'))
 foot()
def examples():
 head(6,t('COMPARING WALLETS','СРАВНЕНИЕ КОШЕЛЬКОВ'),t('Same 70 badges, different activity','Те же 70 бейджей, разная активность'))
 para(L,154,t('These three addresses each hold 70 badges. Each bar represents all outgoing transactions from that wallet. A request may fail or mint a different NFT, so request counts can exceed badge counts.','У каждого из этих трёх адресов по 70 SBT. Полоса показывает все исходящие транзакции кошелька. Запрос мог относиться к другому NFT или не привести к выпуску, поэтому запросов бывает больше, чем бейджей.'),A,11,15.6,192)
 for x,co,lab in zip([L,L+245],[blue,navy],t(['SBT or NFT mint requests','Other outgoing transactions'],['Запросы на выпуск SBT или NFT','Другие исходящие транзакции'])):
  rect(x,213,11,11,co);tx(x+17,222,lab,10.4,'M')
 for j,i in enumerate((273,272,279)):
  r=byid[i];y=251+57*j
  tx(L,y,'ID '+str(i),11.5,'B',teal)
  tx(R,y,t(f"{r['mt']} requests + {fmtn(r['other'])} other = {fmtn(r['nt'])} transactions",f"{r['mt']} запрос. + {fmtn(r['other'])} прочих = {fmtn(r['nt'])} транзакций").replace('71 запрос. + 2 прочих = 73 транзакций','71 запрос + 2 другие = 73 транзакции').replace('82 запрос. + 739 прочих = 821 транзакций','82 запроса + 739 других = 821 транзакция').replace('93 запрос. + 1 149 прочих = 1 242 транзакций','93 запроса + 1 149 других = 1 242 транзакции'),10.6,'M',ink,'r')
  rect(L,y+11,A,13,grey);rect(L,y+11,A*r['mt']/1242,13,blue);rect(L+A*r['mt']/1242,y+11,A*r['other']/1242,13,navy)
 para(L,418,t('Wallet 273 sent TON on 21 March and tokens on 18 May 2024. It collected its 70 badges from 1 June to 5 September 2024. We found no other outgoing activity after that.','Кошелёк 273 перевёл TON 21 марта и токены 18 мая 2024 года. С 1 июня по 5 сентября 2024 года собрал 70 SBT. После этого других исходящих операций не нашли.'),A,10.6,15,455,muted)
 heading(495,t('What if the two counts match?','А если транзакций ровно столько же, сколько SBT?'))
 para(L,523,t('The counts matched at 347 addresses. At 346 we found only SBT mint requests. At one address we found two other transfers and two badges. Counting alone would have missed this distinction.','Числа совпали у 347 адресов. У 346 из них нашли только запросы на выпуск SBT. Оставшийся адрес получил два бейджа, но обе его транзакции были другими переводами. Поэтому проверяли и назначение операций.'),A,10.9,15,570)
 vals=t([['Only SBT or NFT requests','383'],['One or two other transactions','1,488'],['At least three other transactions','76,399'],['Contract purpose unclear (6) or no history (1)','7']],[['Только запросы на выпуск SBT или NFT','383'],['Одна или две другие транзакции','1 488'],['Хотя бы три другие транзакции','76 399'],['Неясно назначение контракта (6) или нет истории (1)','7']])
 table(587,[A-106,106],t(['What else did these addresses do?','Addresses'],['Что ещё делали кошельки','Адреса']),vals,26,26,10.5,False)
 para(L,743,t('We found more transactions than badges at 77,929 addresses. Activity timing and transaction examples for each address are available in the workbook.','У 77 929 адресов транзакций больше, чем бейджей. Даты и примеры операций до и после сбора по каждому адресу приведены в Excel.'),A,10,14,764,muted)
 foot()
def method():
 head(10,t('SCOPE AND EVIDENCE','ОХВАТ И ИСТОЧНИКИ'),t('How we checked the data','Как проверяли данные'))
 sections=[
 (t('Wallet history','История кошельков'),t('We used TON ETL records for TON Society and TON ID badges first seen between 28 May 2024 and 21 July 2026. We included 78,277 addresses, even those with a single badge. We excluded compressed badges without a separate contract.','В архиве TON ETL нашли бейджи TON Society и TON ID, которые впервые появились с 28 мая 2024 по 21 июля 2026 года. Включили 78 277 адресов, даже с одним SBT. Сжатые бейджи без отдельного контракта не учитывали.')),
 (t('Outgoing transaction counts','Подсчёт исходящих транзакций'),t('Each sending transaction counts once, even if it sends several messages. We exclude self-transfers, automatic bounces and calls without outgoing messages. We count a transaction as a mint request only if all counted messages have code 0x013a3ca6. Above 1,000 we may stop once the threshold is confirmed.','Каждую отправляющую транзакцию считали один раз. Исключили отправку себе, автоматические возвраты и вызовы без исходящих сообщений. В запросы на выпуск вошли транзакции, где у всех учтённых сообщений код 0x013a3ca6. После подтверждения порога в 1 000 подсчёт могли остановить.')),
 (t('Why we used 0.085 TON','Откуда взялись 0,085 TON'),t('We checked two mints per month from May 2024 to July 2026. All 54 owners sent 0.085 TON each. As an additional check, 137,559 of 137,560 uniquely matched requests had this amount. We matched on holder, collection and a gap of up to 60 seconds. Some requests appear in both checks.','Проверили по два выпуска в месяц с мая 2024 по июль 2026 года. Во всех 54 случаях владелец отправил 0,085 TON. Дополнительно сопоставили запросы и выпуски по адресу, коллекции и интервалу до 60 секунд. В 137 559 из 137 560 однозначных совпадений сумма та же. Две выборки пересекаются.')),
 (t('Transfer verification','Проверка связей'),t('We screened 57,901 direct TON messages between holders. The original download covered full histories for 60,847 addresses and partial histories for 17,430. We checked credits, balances and badge issuance in TON Center traces. In 67 cases funds reached an uninitialized account. The balance change confirmed receipt.','В исходной выгрузке нашли 57 901 прямой перевод TON между адресами выборки. Для поиска связей использовали полную историю 60 847 адресов и частичную для 17 430. В TON Center сверили зачисления, балансы и выпуски SBT. В 67 случаях деньги поступили на ещё не активированный кошелёк. Зачисление видно по балансу.')),
 (t('Limits of the findings','Что остаётся неизвестным'),t('We reviewed direct transfers between known addresses. We did not trace every intermediary or infer identity. The list is a lower bound for the selected pattern. Different people can fund each other. No address should be disqualified on this evidence alone.','Искали прямые переводы внутри выборки. Связи через посредников и операции вне блокчейна могут остаться незамеченными. Один человек мог управлять несколькими кошельками, но разные участники тоже могли помогать друг другу. Оснований автоматически исключать адреса нет.'))]
 for j,((label,txt),y) in enumerate(zip(sections,[162,259,373,487,607])):
  tx(L,y,'0'+str(j+1),11,'B',teal);tx(L+34,y,label,13,'B',ink)
  para(L+34,y+21,txt,A-34,10.1,14.1,y+86)
 rule(703)
 url(L,730,'TON ETL','https://github.com/ton-studio/ton-etl/blob/main/datalake/README.md')
 url(L+120,730,'TON Center API v3','https://docs.ton.org/ecosystem/api/toncenter/v3/overview')
 url(L+302,730,'TonAPI','https://tonapi.io/api-v2')
 tx(L,762,t('Independent analysis of public data. No audit opinion is expressed.','Независимый анализ открытых данных. Аудиторское заключение не выдавалось.'),9.5,'R',muted,mw=A)
 foot()


def budgets():
 head(7,t('PAYMENT EXAMPLES','ВАРИАНТЫ ВЫПЛАТ'),t('What would each option cost?','Сколько стоит каждый вариант?'))
 para(L,152,t('We found 226,432 individual TON Society and TON ID badges on 78,277 addresses. A single address may hold several badges. Each row is a separate estimate. Do not add them together.','В блокчейне нашли 226 432 бейджа TON Society и TON ID на 78 277 адресах. У одного адреса может быть несколько бейджей. Каждая строка — отдельный вариант. Суммы не складываются.'),A,10.9,15.5,190)
 def decimal(v):
  a,_,b=format(v,'f').partition('.');b=b.rstrip('0');return fmtn(int(a))+(t('.',',')+b if b else '')
 def row(i,label):
  return [label,fmtn(units[i])+' × '+rates[i].replace('.',t('.',','))+(' *' if i in (0,3) else ''),decimal(amount[i])]
 heading(217,t('A. Reimburse an estimated amount per badge','А. Возместить расходы за каждый бейдж'))
 table(230,[A-235,126,109],t(['Who would receive payment?','Badges × TON each','Budget in TON'],['Кому платим','Бейджи × TON за шт.','Бюджет, TON']),[
  row(0,t('All 78,277 addresses','Всем 78 277 адресам')),
  row(3,t('442 addresses with 50 or more SBTs **','442 адресам с 50 и более SBT **'))],25,25,10.4,False)
 para(L,324,t('* Why 0.085 TON? Holders sent this amount in 137,559 of 137,560 matched requests. It is the gross payment. Refunds, fees and quest costs affect the actual expense.','* Почему 0,085 TON? В 137 559 из 137 560 запросов, которые удалось связать с выпуском, отправили эту сумму. Это платёж до возвратов. Реальные расходы зависят также от комиссий и стоимости заданий.'),A,10.2,14,358)
 heading(388,t('B. Pay once per address','Б. Заплатить один раз на адрес'))
 table(401,[A-235,126,109],t(['Who would receive payment?','Addresses × TON each','Budget in TON'],['Кому платим','Адреса × TON за адрес','Бюджет, TON']),[
  row(1,t('Every address with at least one SBT','Всем, у кого есть хотя бы один SBT')),
  row(2,t('All except 383 with only SBT or NFT requests ***','Всем, кроме 383 адресов только с запросами SBT/NFT ***')),
  row(4,t('Only addresses with 50 or more SBTs **','Только адресам с 50 и более SBT **')),
  row(5,t('Same 442 addresses at ten times the rate','Тем же 442 адресам, но в десять раз больше'))],25,25,10.4,False)
 para(L,548,t('10 TON was the size of one Junior Pilot transfer. 100 TON is a hypothetical comparison. Neither rate establishes a debt. The pilot payments were for a different group and have not been deducted.','10 TON — размер одного перевода Junior Pilot. 100 TON взяли для сравнения. Эти ставки не устанавливают долг. Выплаты пилота не вычитаем, поскольку у него был другой состав участников.'),A,10.1,14,581)
 para(L,601,t('** We chose 50 badges to examine frequent collectors. The 442 addresses in this group hold 50,313 SBTs. The program did not set this threshold for compensation.','** Мы отдельно изучили кошельки с 50 и более SBT. У 442 таких адресов в сумме 50 313 бейджей. Порог выбрали для сравнения. Программа его не устанавливала.'),A,10.2,14,635)
 para(L,650,t('*** For 383 addresses we found only requests to mint SBTs or NFTs. Removing them leaves 78,277 − 383 = 77,894 addresses, including seven unresolved cases. At 10 TON each the budget falls by 3,830 TON.','*** У 383 адресов нашли только запросы на выпуск SBT или NFT. Если их исключить, останется 78 277 − 383 = 77 894 адреса, включая 7 спорных. При выплате по 10 TON бюджет снизится на 3 830 TON.'),A,10.2,14,688)
 box(707,62,t('Example for a wallet holding exactly 50 badges','Пример для кошелька с 50 бейджами'),t('Per badge it gets 50 × 0.085 = 4.25 TON. At 10 TON per address it gets 10 TON once.','За бейджи он получит 50 × 0,085 = 4,25 TON. При ставке 10 TON на адрес — 10 TON один раз.'))
 foot()


def terms():
 head(8,t('PROGRAM TERMS','УСЛОВИЯ ПРОГРАММЫ'),t('What a badge entitled its holder to','Что давал бейдж участнику'))
 para(L,157,t('On 29 January 2024, the pilot announcement described a weekly lottery. A soulbound token (SBT) could represent one or more entries. Only the XP awarded to a participant carried a proposed conversion value.','В анонсе пилота от 29 января 2024 года описан еженедельный розыгрыш. Один непередаваемый токен (SBT) мог давать один или несколько билетов. Курс обмена относился к начисленным участнику баллам XP.'),A,11.1,16,210)
 rect(L,226,A,77,pale)
 for j,(k,v) in enumerate(t([('SBT','Lottery entry'),('XP','Off-chain award'),('TON','Conversion of XP')],[('SBT','Билет в розыгрыше'),('XP','Баллы вне блокчейна'),('TON','Результат обмена XP')])):
  x=L+A*(j+.5)/3
  tx(x,256,k,16,'B',teal,'c');tx(x,282,v,10.4,'M',ink,'c')
  if j:rect(L+j*A/3,242,.8,45,'#B2DAEF')
 para(L,330,t('The proposed exchange rate increased over time, reaching 1 TON per XP on the last day of Season 2. An address with 100 badges could have won no XP. The blockchain cannot tell us its XP balance.','По плану курс рос со временем и достигал 1 TON за 1 XP в последний день второго сезона. Адрес со 100 бейджами мог не выиграть ни одного XP. Баланс XP в блокчейне не виден.'),A,11,16,373)
 heading(406,t('Where could the $27 million figure come from?','Откуда могла взяться сумма $27 млн?'))
 para(L,431,t('On 19 March 2024, TON Foundation described a broader Season 1 budget of 30 million TON. Two of its budget lines were quoted in US dollars.','19 марта 2024 года TON Foundation описала общий бюджет первого сезона в 30 млн TON. Две статьи в публикации оценивались в долларах США.'),A,10.9,15.6,465)
 table(482,[A-251,158,93],t(['Budget line','Intended audience','Published value'],['Статья бюджета','Получатели','Оценка']),t([['Quests and airdrops','Activity participants','$22 million'],['The League prize pool','Competing projects','$5 million'],['Sum of these two lines','Two groups','$27 million']],[['Задания и раздачи','Участники активностей','$22 млн'],['Призы The League','Проекты конкурса','$5 млн'],['Сумма двух статей','Две группы','$27 млн']]),28,27)
 para(L,619,t('This sum is a possible explanation for the figure discussed in the community. We could not verify the origin of that claim or find an allocation of $27 million specifically for unpaid XP.','Это возможное объяснение цифры из обсуждения. Источник самой претензии не установлен. Выделение $27 млн именно на погашение XP в доступных документах не подтверждено.'),A,11,16,669)
 rule(692)
 tx(L,719,t('ARCHIVED TON FOUNDATION POSTS','АРХИВ ПУБЛИКАЦИЙ TON FOUNDATION'),9.5,'B',muted)
 url(L,746,t('29 Jan 2024  /  Pilot rules','29.01.2024  /  Правила пилота'),pilotURL)
 url(L+246,746,t('19 Mar 2024  /  Season 1 budget','19.03.2024  /  Бюджет первого сезона'),budgetURL)
 foot()
def payouts():
 head(9,t('PAYMENT RECONCILIATION','СВЕРКА ПЛАТЕЖЕЙ'),t('Junior Pilot distributions','Выплаты Junior Pilot'))
 para(L,153,t('The 22 March announcement reported 16,222 TON for participants who completed all Level 1 quests. We found two batches of 10 TON transfers with the message “Thank You Open League Believers.”','22 марта в канале TON сообщили о раздаче 16 222 TON за выполнение всех заданий первого уровня. Нашли две серии переводов по 10 TON с комментарием «Thank You Open League Believers.»'),A,11,16,200)
 table(219,[A-331,101,113,117],t(['Date (UTC)','Transfers','TON per transfer','TON sent'],['Дата (UTC)','Переводов','TON за перевод','Отправлено TON']),t([['22 Mar 2024','1,619','10','16,190'],['28 Mar 2024','123','10','1,230'],['Both batches','1,742','10','17,420']],[['22 марта 2024','1 619','10','16 190'],['28 марта 2024','123','10','1 230'],['Обе раздачи','1 742','10','17 420']]),29,29)
 box(357,79,t('The first batch differs from the announcement by 32 TON','Первая раздача расходится с анонсом на 32 TON'),t('The cause is unknown. The second batch took place six days later. We have no evidence that it corrected the difference or that any specific participant is owed 32 TON.','Причина неизвестна. Вторая раздача прошла через шесть дней. Нет подтверждения, что она закрыла разницу или что конкретному участнику причитаются 32 TON.'))
 heading(471,t('Where did the funds go?','Куда отправили средства?'))
 para(L,496,t('Of 1,737 recipient addresses, 1,732 matched Junior Pilot holders. Of those, 1,729 were sent 10 TON once and three were sent 10 TON twice. That accounts for 17,350 TON. Five other addresses were sent 70 TON in seven transfers.','Из 1 737 адресов получателей 1 732 совпали с владельцами Junior Pilot. Из них 1 729 адресам отправили по 10 TON один раз, трём — дважды. Итого 17 350 TON. Ещё на пять адресов отправили 70 TON семью переводами.'),A,10.9,15.5,551)
 para(L,575,t('We matched addresses across the full period. In 160 cases, the transfer preceded the first recorded Junior Pilot badge. Only 895 of the 1,732 holders also appear in the main set of 78,277 addresses. The two populations differ.','Сопоставление охватывает весь период. В 160 случаях перевод предшествовал первой записи Junior Pilot в архиве. Из 1 732 владельцев Junior Pilot в основной выборке из 78 277 адресов встречаются только 895.'),A,10.9,15.5,631)
 para(L,650,t('We checked successful sender transactions, not every recipient transaction. We cannot identify the legal owner of the funding address from these records or treat these payments as XP redemptions.','Проверили успешные транзакции отправителей. Зачисление у каждого получателя отдельно не проверяли. Данные не устанавливают юридического владельца адреса финансирования и связь выплат с погашением XP.'),A,10.2,14.4,701,muted)
 rule(718)
 for i,(label,target) in enumerate(zip(t(['Announcement','Funding address','Junior Pilot collection'],['Анонс раздачи','Адрес финансирования','Коллекция Junior Pilot']),[postURL,funderURL,jpURL])):url(L+[0,146,341][i],746,label,target)
 foot()
for lang in ['EN','RU']:
 t=pick(lang)
 file=output/f'TON-SBT-Analysis-{lang}.pdf'
 c=Canvas(str(file),pagesize=A4);c.setTitle(t('TON | SBT rewards and activity','TON | Выплаты и активность владельцев SBT'));c.setAuthor('@fiscalforever')
 for i,fn in enumerate((front,flow,network_page,flow26,activity,examples,budgets,terms,payouts,method)):
  c.bookmarkPage(str(i));c.addOutlineEntry(t(['Summary','22 wallets','Linked addresses','26 wallets','Transaction counts','70 badges','Compensation','XP and budgets','Junior Pilot','Methods'],['Выводы','22 кошелька','Связи адресов','26 кошельков','Число транзакций','70 бейджей','Компенсации','XP и бюджеты','Junior Pilot','Методика'])[i],str(i))
  fn()
 c.save()
 pdf=PdfReader(file);assert len(pdf.pages)==10 and pdf.pages[-1].extract_text().strip().endswith('@fiscalforever')
 assert len(pdf.pages[-1]['/Annots'])==3
 from shutil import which
 exe=which('pdftoppm')
 if exe:
     subprocess.run([str(exe),'-png','-scale-to','1080',str(file),str(Path(__file__).parent/('analysis-'+lang))],check=True)
 print(file,file.stat().st_size)
