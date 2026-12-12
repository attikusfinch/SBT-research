from financial_data import *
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
  tx(L,85,f'0{n}    /    '+label,9.7,'B',teal)
  tx(L,126,name,28,'G',ink,mw=A)
def foot():
 rule(785)
 tx(L,806,'TON Society   /   TON ID',9,'M',muted)
 tx(R,806,'0%d     /     08'%pg,9.5,'M',muted,'r')
 if pg==8:tx(W/2,807,'@fiscalforever',12,'B',teal,'c')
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
def opening():
 head(1)
 tx(L,91,t('INDEPENDENT REPORT    /    TON SOCIETY, TON ID & THE OPEN LEAGUE','НЕЗАВИСИМЫЙ ОБЗОР    /    TON SOCIETY, TON ID И THE OPEN LEAGUE'),9.5,'B',blue)
 tx(L,140,t('SBT rewards and wallet activity','Выплаты за SBT и активность кошельков'),27,'G',white,mw=A)
 tx(L,177,t('What was promised, what was sent and what remains unknown','Условия программы, переводы и возможные обязательства'),13,'R',white)
 tx(L,214,t('226,432 badges     /     78,277 addresses     /     1,742 pilot transfers','226 432 бейджа     /     78 277 адресов     /     1 742 перевода пилота'),11,'M','#93A5B8')
 heading(284,t('Who owes what to whom?','Кто, кому и сколько должен?'))
 para(L,311,t('The public records we reviewed do not establish that TON Foundation or another party owes a particular SBT holder a specific amount. The outstanding balance is unknown. We cannot assume it is zero.','По открытым данным нельзя установить, обязана ли TON Foundation или другая сторона платить конкретному владельцу SBT и в каком размере. Остаток обязательств неизвестен. Считать его нулевым тоже нельзя.'),A,11.7,17,367)
 rule(385)
 for j,(key,tag,txt) in enumerate([
 ('1 XP = 1 TON',t('PILOT TERMS','УСЛОВИЯ ПИЛОТА'),t('The announced rate applied to XP at the end of Season 2. Badges gave participants chances to win XP in a weekly draw.','План предусматривал такой курс для XP в конце второго сезона. Бейджи давали шансы выиграть XP в еженедельном розыгрыше.')),
 (t('17,420 TON','17 420 TON'),t('OBSERVED TRANSFERS','НАЙДЕННЫЕ ПЕРЕВОДЫ'),t('Five distribution addresses sent this amount to 1,737 addresses in March 2024. The records do not link these payments to XP redemption.','Пять адресов отправили эту сумму на 1 737 адресов в марте 2024 года. Связь этих переводов с погашением XP не подтверждена.')),
 (t('$27 million','$27 млн'),t('UNVERIFIED CLAIM','НЕПОДТВЕРЖДЁННАЯ СУММА'),t('Two published budgets add up to this figure. They covered different purposes and do not establish a debt to badge holders.','Такую сумму дают две опубликованные статьи бюджета. Деньги предназначались для разных целей. Долг перед владельцами бейджей из этих данных не следует.'))]):
  y=410+j*89
  tx(L,y,tag,8.7,'B',teal,mw=158);tx(L,y+29,key,18,'G',ink,mw=156)
  para(L+172,y+2,txt,A-172,10.7,14.8,y+49)
  rule(y+64)
 box(676,87,t('What would establish an outstanding balance?','Что нужно для расчёта остатка?'),t('Obtain the final terms naming the responsible party, eligible accounts, XP awards, conversion dates and prior redemptions. Reconcile those records for each participant.','Нужны итоговые правила с указанием ответственной стороны и получателей, реестр начислений XP, даты конвертации и история обменов. Эти сведения нужно сверить по каждому участнику.'))
 foot()
def terms():
 head(2,t('PROGRAM TERMS','УСЛОВИЯ ПРОГРАММЫ'),t('What a badge entitled its holder to','Что давал бейдж участнику'))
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
 head(3,t('PAYMENT RECONCILIATION','СВЕРКА ПЛАТЕЖЕЙ'),t('Junior Pilot distributions','Выплаты Junior Pilot'))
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
def budgets():
 head(4,t('ILLUSTRATIVE SCENARIOS','РАСЧЁТНЫЕ СЦЕНАРИИ'),t('What could compensation cost?','Сколько может стоить компенсация?'))
 para(L,155,t('Each row models a separate payment policy for the observed TON Society and TON ID addresses. Multiply the count by the assumed rate. The rows overlap and must not be added together.','Каждая строка описывает отдельный вариант выплат для адресов TON Society и TON ID. Умножьте количество на ставку. Группы пересекаются, поэтому складывать суммы нельзя.'),A,11.1,16,204)
 def decimal(v):
  a,_,b=format(v,'f').partition('.');b=b.rstrip('0');return fmtn(int(a))+(t('.',',')+b if b else '')
 vals=[[label,fmtn(n),r.replace('.',t('.',',')),decimal(amt)] for label,n,r,amt in zip(scenarios(t),units,rates,amount)]
 table(222,[A-270,76,82,112],t(['Basis for payment','Units','TON per unit','Budget in TON'],['Основа расчёта','Количество','Ставка, TON','Бюджет, TON']),vals,30,30,10.6,False)
 para(L,456,t('The 50+ group holds 50,313 badges across 442 addresses. The 77,894-address scenario removes only the 383 mint-only addresses and retains the seven unresolved cases.','У 442 адресов с 50 и более SBT суммарно 50 313 бейджей. В сценарии на 77 894 адреса исключены только 383 адреса с запросами на выпуск. Семь неясных случаев оставлены.'),A,10.3,15,498,muted)
 heading(531,t('How we chose the rates','Откуда взяты ставки'))
 para(L,557,t('In 54 sampled mints, two per month from May 2024 through July 2026, each holder sent 0.085 TON to the collection. This is a gross amount. Refunds, fees and quest costs may change the net cost. In 14 separate pilot examples another address paid.','Проверили 54 выпуска, по два в месяц с мая 2024 по июль 2026 года. Каждый владелец отправил коллекции 0,085 TON. Итоговые затраты зависят от возвратов, комиссий и стоимости заданий. В 14 отдельных примерах пилота платил другой адрес.'),A,10.8,15.5,614)
 para(L,638,t('The 10 TON scenario uses one Junior Pilot transfer as a reference. The 100 TON rate and 50-badge threshold are hypothetical. The spreadsheet lets you change the rates.','Ставка 10 TON взята по размеру одного перевода Junior Pilot. Ставка 100 TON и порог 50 бейджей условны. Ставки можно менять в таблице Excel.'),A,10.8,15.5,683)
 box(699,69,t('Why the 17,420 TON is not deducted','Почему не вычитаем 17 420 TON'),t('The pilot covered different participants. No ledger ties those payments to the same claims.','У пилота другой состав участников. Связь выплат с теми же требованиями не установлена.'))
 foot()


def page1():
 head(5,t('WALLET ACTIVITY','АКТИВНОСТЬ КОШЕЛЬКОВ'),t('Did holders do more than mint?','Были ли другие операции?'))
 para(L,157,t('We checked 78,277 addresses with 226,432 visible SBTs. An address qualifies for the mint-only group if its outgoing messages consist exclusively of requests to verified SBT or NFT collections.','Проверили 78 277 адресов с 226 432 видимыми SBT. К группе «Только выпуск» отнесли адреса, у которых все учитываемые исходящие сообщения были запросами на выпуск в подтверждённых коллекциях SBT или NFT.'),A,11.1,16,210)
 rule(239)
 tx(L,280,t('OTHER OUTGOING ACTIVITY','ДРУГИЕ ИСХОДЯЩИЕ ОПЕРАЦИИ'),9.7,'B',teal)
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
 head(6,t('READING THE FIGURES','КАК ЧИТАТЬ ЦИФРЫ'),t('What do “before” and “after” mean?','Что означают «до» и «после»?'))
 para(L,156,t('For each address, “before” means earlier than its first recorded SBT. “After” means later than its last. We look for at least one other outgoing transfer or contract call in each period.','«До» означает время раньше первого SBT конкретного адреса, «после» — позже его последнего SBT. В каждом периоде мы искали хотя бы один другой исходящий перевод или вызов контракта.'),A,11.2,16,192)
 tx(L,217,t('ADDRESS EXAMPLE     /     REGISTER ID 27146     /     2025','ПРИМЕР ИЗ РЕЕСТРА     /     ID 27146     /     2025 ГОД'),9.6,'B',teal)
 rect(L,231,A,99,grey)
 rule(276,L+70,R-70,'#9DB5BE',1.1)
 for j,(label,event) in enumerate(zip(t(['4 Sep','4 Oct','5 Oct'],['4 сентября','4 октября','5 октября']),t(['Sent TON','SBT recorded','Sent TON again'],['Перевод TON','Единственный SBT','Ещё один перевод TON']))):
  x=L+A*(j+.5)/3
  tx(x,259,label,11.4,'B',ink,'c')
  c.setFillColor(HexColor(teal if j!=1 else '#1EAEFB'));c.circle(x,H-276,4.7,fill=1,stroke=0)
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
 head(7,t('RESULTS BY BADGE COUNT','РЕЗУЛЬТАТЫ ПО ЧИСЛУ БЕЙДЖЕЙ'),t('Activity by number of SBTs','Активность по числу SBT'))
 para(L,156,t('We found other activity before the first SBT at 76,371 addresses and after the last at 64,526. The 63,021 active in both periods appear once in the first activity column. Each row sums to the total on the right.','До первого SBT другие операции были у 76 371 адреса, после последнего — у 64 526. Общие для двух списков 63 021 адрес учтены один раз в столбце «До и после». Сумма шести групп даёт итог строки.'),A,11.1,16,191)
 hdr=t(['SBTs per|address','Before|and after','Before|only','After|only','During|only','Mint|only','Unresolved','Total'],['SBT на|адрес','До и|после','Только|до','Только|после','Только в|периоде','Только|выпуск','Неясно','Всего'])
 table(203,[68,65,65,60,64,60,68,A-450],hdr,[[name]+[fmtn(i) for i in v+[sum(v)]] for name,v in zip(bands+[t('All','Все')],counts+[total])],26,39,10.3)
 para(L,447,t('“Before only” and “after only” describe the two outside periods. These addresses may also have activity during collection. “During only” includes the first and last badge timestamps.','«Только до» и «только после» описывают два периода вне сбора. У этих адресов могли быть операции и во время сбора. В период сбора входят и секунды появления первого и последнего SBT.'),A,10,14.5,482,muted)
 heading(517,t('Badge counts for the 383 mint-only addresses','Сколько SBT у тех, кто только собирал бейджи'))
 for j,(txt,n) in enumerate(zip(t(['One SBT','Two to nine SBTs','Ten or more SBTs'],['Один SBT','От 2 до 9 SBT','10 SBT и более']),[345,37,1])):
  y=536+j*23;tx(L,y+9,txt,10.7,'M');rect(L+137,y,278,10,grey);rect(L+137,y,278*n/383,10,blue)
  tx(R-61,y+9,str(n),10.8,'B',ink,'r');tx(R,y+9,pct(n,383),10,'M',muted,'r')
 para(L,625,t('Of these 383 addresses, 351 requested only SBTs and 32 also requested other NFTs. Just 38 held more than one SBT. The largest holding in this group was 12.','Из 383 адресов 351 запрашивал только SBT, ещё 32 — также другие NFT. Больше одного SBT было у 38 адресов. Максимум в группе — 12 SBT.'),A,10.8,15,660)
 box(676,91,t('A separate check for very low activity','Отдельная проверка минимальной активности'),t('Exactly 1,488 addresses had only one or two other outgoing transactions. They already appear in the first four activity groups. Just one of them held 50 or more SBTs. That address held 70.','У 1 488 адресов нашлись всего одна или две другие исходящие транзакции. Эти адреса уже включены в первые четыре группы. Лишь один из них входит в группу от 50 SBT. У него 70 бейджей.'))
 foot()
def page4():
 head(8,t('SCOPE AND EVIDENCE','ОХВАТ И ИСТОЧНИКИ'),t('Method and limitations','Методика и ограничения'))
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
 file=P/f'TON-SBT-Review-{lang}.pdf'
 c=Canvas(str(file),pagesize=A4);c.setTitle(t('TON | SBT rewards and activity','TON | Выплаты и активность владельцев SBT'));c.setAuthor('@fiscalforever')
 for i,fn in enumerate((opening,terms,payouts,budgets,page1,page2,page3,page4)):
  c.bookmarkPage(str(i));c.addOutlineEntry(t(['Summary','XP and budgets','Junior Pilot','Scenarios','Activity','Timing explained','Badge counts','Method and limitations'],['Выводы','XP и бюджеты','Junior Pilot','Сценарии','Активность','Как читать цифры','Число бейджей','Методика и ограничения'])[i],str(i))
  fn()
 c.save()
 pdf=PdfReader(file);assert len(pdf.pages)==8 and pdf.pages[-1].extract_text().strip().endswith('@fiscalforever')
 assert len(pdf.pages[-1]['/Annots'])==3
 from shutil import which
 exe=which('pdftoppm')
 if exe:
     subprocess.run([str(exe),'-png','-scale-to','1080',str(file),str(Path(__file__).parent/('review-'+lang))],check=True)
 print(file,file.stat().st_size)
