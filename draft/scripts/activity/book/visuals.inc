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
 ('323',t('TRANSFERS','ПЕРЕВОДА'),t('Before each transfer, the recipient lacked the 0.085 TON needed for its mint request. The request was its very next transaction. Across the sample these transfers linked 466 addresses.','До перевода у получателя не хватало 0,085 TON на запрос SBT. Сразу после пополнения он отправил запрос. Всего такие переводы связали 466 адресов.')),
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
 tx(R,491,t('21 of 21 transfers','21 из 21 перевода'),13,'B',teal,'r')
 tx(R,510,t('The next transaction requested a badge','Следующая операция — запрос SBT'),10,'M',ink,'r')
 rule(535)
 heading(565,t('The first transfer, step by step','Первый перевод по шагам'))
 for i,(tim,text) in enumerate([(stamp(es[0]['source_time']),t('Wallet 66992 minted its own badge.','Кошелёк 66992 получил свой бейдж.')),(stamp(es[0]['at']),t('It sent 2.188 TON to 60768, which had only 0.00169 TON.','Он отправил 2,188 TON на 60768. Там было всего 0,00169 TON.')),(stamp(es[0]['request_time']),t('Wallet 60768 sent 0.085 TON to mint its badge.','Кошелёк 60768 отправил 0,085 TON за выпуск бейджа.')),(stamp(es[1]['at']),t('Wallet 60768 passed 2.085 TON to wallet 53421.','Кошелёк 60768 перевёл 2,085 TON следующему адресу 53421.'))]):
  tx(L,591+24*i,tim,10.8,'B',teal);tx(L+73,591+24*i,text,10.8,'R',ink,mw=A-73)
 box(690,76,t('The same sequence at every step','Что повторялось на каждом шаге'),t('None of the 21 recipients had 0.085 TON before the transfer. They requested a badge between 35 seconds and 11 minutes 50 seconds after receiving TON.','Ни у одного из 21 получателя до перевода не было 0,085 TON. От пополнения до запроса на выпуск проходило от 35 секунд до 11 минут 50 секунд.'))
 foot()
def network_page():
 head(3,t('LINKED ADDRESSES','СВЯЗИ МЕЖДУ АДРЕСАМИ'),t('Which transfers funded the next mint?','Какие переводы помогли выпустить SBT?'))
 para(L,155,t('We looked for direct transfers of at least 0.085 TON. The sender had to mint a badge in the hour before sending the money. The recipient had to receive the money and mint its own badge within the next hour.','Искали прямые переводы от 0,085 TON. Отправитель должен был получить SBT в течение часа до перевода, а получатель — получить деньги и выпустить свой SBT в течение часа после отправки.'),A,11,15.6,197)
 for i,(n,lab) in enumerate([(445,t('Transfers between badge mints','Переводы между выпусками SBT')),(398,t('The recipient lacked 0.085 TON before the transfer','До пополнения у получателя было меньше 0,085 TON')),(323,t('The recipient also requested a badge as its next transaction','Сразу после пополнения получатель запросил бейдж'))]):
  y=221+45*i;tx(L,y+6,lab,10.7,'M',mw=A-64);tx(R,y+7,str(n),13,'B',teal,'r')
  rect(L,y+16,A,8,grey);rect(L,y+16,A*n/445,8,blue if i<2 else teal)
 para(L,373,t('The 445 transfers connected 602 addresses in 191 groups. The final 323 transfers involved 466 addresses. Of those, 312 held one badge each. These are leads for review, not identified bots.','Все 445 переводов связали 602 адреса в 191 группу. В последних 323 переводах участвовали 466 адресов. У 312 из них всего один SBT. Кто управлял кошельками, по этим данным неизвестно.'),A,10.7,15,412)
 heading(445,t('Three groups worth examining','Три группы для проверки'))
 table(461,[A-252,78,84,90],t(['Group and collections','Addresses','Transfers','Both checks *'],['Группа и коллекции','Адреса','Переводы','Оба условия *']),[[s,str(v['n']),str(v['edges']),str(v['strict'])] for s,v in zip(['1   Master / Diamond League','2   Master / Diamond / Platinum League','3   Normie Airdrop'],netgroups[:3])],28,27,10.4,False)
 para(L,592,t('* Low opening balance and an immediate mint request. A group includes addresses linked directly or through other addresses. The groups are numbered by size on the interactive map.','* До перевода денег на выпуск не хватало, следующей операцией был запрос SBT. В группу входят все адреса, связанные переводами напрямую или через другие кошельки. Номера совпадают с картой.'),A,10,14,627,muted)
 box(643,92,t('Group 1    /    25 July 2025','Группа 1    /    25 июля 2025 года'),t('All 25 recipients started with zero TON. The amount sent along this 26-wallet route fell from 3.954 to 0.155 TON. In one case the recipient made another transaction before requesting a badge.','До перевода у всех 25 получателей был нулевой баланс. В цепочке из 26 кошельков сумма уменьшилась с 3,954 до 0,155 TON. Один получатель успел провести ещё одну транзакцию до запроса бейджа.'))
 tx(L,759,t('Partial histories can hide links. The counts describe the transfers we could verify.','Часть истории недоступна. Показаны только связи, которые удалось проверить.'),10,'M',muted,mw=A)
 foot()

def activity():
 head(4,t('LIFETIME ACTIVITY','АКТИВНОСТЬ ЗА ВСЁ ВРЕМЯ'),t('How often did wallets send transactions?','Как часто пользовались кошельками?'))
 para(L,154,t('We counted outgoing transactions from each wallet’s first recorded activity through 11 December 2026, including mint requests. We call a wallet active if it made more than 1,000 outgoing transactions.','Посчитали исходящие транзакции с начала истории каждого кошелька по 11 декабря 2026 года, включая запросы на выпуск. Активным считаем кошелёк, с которого отправили больше 1 000 транзакций.'),A,11,15.6,190)
 rect(L,214,A,32,navy)
 for x,z,lab in zip([L+9,L+120,R-147,R-67,R-7],['l','l','r','r','r'],t(['Transactions','Number of addresses','Addresses','Total SBTs','Avg. SBTs'],['Транзакций','Число адресов','Адреса','Всего SBT','В среднем *'])):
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
 box(681,85,t('More than 1,000 transactions is a volume threshold','Что означает порог в 1 000 транзакций'),t(f'Of the 442 wallets holding 50 or more SBTs, {q} passed this threshold. At least {strict_active} of the active wallets also appeared in a transfer that met both checks. High volume cannot rule out automation.',f'Из 442 кошельков с 50 и более SBT порог прошли {q}. Среди всех активных кошельков {strict_active} участвовали в переводах с обоими признаками со страницы 3. Большое число операций не исключает автоматизацию.'))
 foot()
def examples():
 head(5,t('COMPARING WALLETS','СРАВНЕНИЕ КОШЕЛЬКОВ'),t('Same 70 badges, different activity','Те же 70 бейджей, разная активность'))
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
 head(9,t('SCOPE AND EVIDENCE','ОХВАТ И ИСТОЧНИКИ'),t('How we checked the data','Как проверяли данные'))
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
