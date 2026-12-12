def flow26():
 head(4,t('MONEY TRAIL    /    GROUP 1','МАРШРУТ TON    /    ГРУППА 1'),t('26 addresses, one badge each','26 адресов, по одному бейджу'))
 para(L,152,t('On 25 July 2025, a sequence of 25 payments linked 26 addresses. Thirteen received a Master League badge and thirteen received a Diamond League badge. The first mint was at 08:46 UTC, the last at 10:27.','25 июля 2025 года за 1 час 41 минуту 26 адресов получили по одному SBT. У 13 это был Master League, у остальных 13 — Diamond League. На момент каждого из 25 переводов у получателя было 0 TON.'),A,11.1,15,189)
 es=[e for e in netlinks if e['group']==1]
 assert len(es)==25 and [i+1 for i,e in enumerate(es) if not e['strong']]==[16]
 heading(221,t('TON forwarded at each step','Сколько TON передавали дальше'))
 w=(A-10)/25
 for i,e in enumerate(es):
  x=L+5+i*w;high=119*e['value']/es[0]['value']
  rect(x,382-high,w-4,high,blue if e['strong'] else '#A96000')
  tx(x+(w-4)/2,397,str(i+1),8.4,'M',muted,'c')
  if i in (0,4,9,15,19,24):tx(max(L+20,min(x+w/2,R-20)),374-high,nfloat(e['value']/1e9,3),9.8,'B',teal if e['strong'] else '#874800','c')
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
