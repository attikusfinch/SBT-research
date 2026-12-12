exec((__import__('pathlib').Path(__file__).with_name('brief_head.py')).read_text(encoding='utf8'))
def kpis(y,values):
 for j,(num,lab) in enumerate(values):
  x=L+j*A/len(values)
  if j:rect(x-12,y+3,.9,52,line)
  tx(x,y+27,num,26,'M',teal if j==0 else ink,mw=A/len(values)-20)
  tx(x,y+50,lab,10.3,'R',muted,mw=A/len(values)-20)
def ref(txt):
 rule(734)
 for i,name in enumerate(txt.split('HTML')):
  x=L+i*265;title=('HTML'+name if i else name).strip()
  wd=tx(x,759,title,10,'M',teal,mw=243 if i or 'HTML' in txt else A)
  c.linkURL('TON-SBT-Atlas.html' if i else f'TON-SBT-Brief-{lang}.xlsx',(x,H-764,x+wd,H-747),relative=0)
def cover():
 head(1,t('TON SOCIETY   /   TON ID','TON SOCIETY   /   TON ID'),t('SBTs and wallet activity','Бейджи и активность кошельков'))
 kpis(154,[('226'+t(',',' ')+'432',t('SBT badges','Всего SBT')), (fmtn(78277),t('Distinct wallets','Уникальных кошельков')),(fmtn(51185),t('With exactly one SBT','С одним SBT'))])
 rule(234)
 heading(274,t('Activity by outgoing transaction count','Активность по числу исходящих транзакций'))
 para(L,299,t('From each wallet’s first recorded transaction through 11 December 2026, including mint requests.','С начала истории каждого кошелька по 11 декабря 2026 года. Запросы на выпуск входят в расчёт.'),A,10.8,15,317,muted)
 rect(L,332,A,30,navy)
 for x,lab,z in zip([L+10,L+120,R-155,R-79,R-9],t(['Transactions','Wallet distribution','Wallets','SBTs','SBTs / wallet'],['Транзакций','Доля кошельков','Кошельков','Всего SBT','SBT на адрес']),['l','l','r','r','r']):tx(x,351,lab,9.3,'M',white,z)
 for j,((n,b),lab) in enumerate(zip(bins,['1–10','11–50','51–100','101–500',t('501–1,000','501–1 000'),t('Over 1,000','Более 1 000'),t('No history','Нет истории')])):
  y=362+j*33
  if j==5:rect(L,y,A,33,pale)
  else:rule(y+32)
  co=teal if j==5 else ink
  tx(L+10,y+21,lab,10.7,'M',co)
  if j<6:rect(L+120,y+11,95*n/24549,10,teal if j==5 else blue)
  tx(L+258,y+21,(pct(n) if n>1 else t('<0.01%','<0,01%')),9.5,'M',muted,'r')
  for x,val in zip([R-155,R-79,R-9],[fmtn(n),fmtn(b),nfloat(b/n,2)]):tx(x,y+21,val,10.7,'B' if j==5 else 'M',co,'r')
 tx(L,626,t('Active wallets made more than 1,000 outgoing transactions.','Активные кошельки совершили более 1 000 исходящих транзакций.'),12,'B',ink,mw=A)
 para(L,651,t('These 5,931 wallets represent 7.58% of addresses and hold 79,278 badges, or 35.01% of all SBTs. Another 72,345 wallets made 1 to 1,000 transactions. One address had no recorded history.','Эту границу превысил 5 931 кошелёк. На 7,58% адресов приходится 79 278 бейджей, или 35,01% всех SBT. Ещё у 72 345 кошельков от 1 до 1 000 операций. У одного адреса нет истории.'),A,11.2,16,689)
 tx(L,712,t('Only mint requests for SBTs or NFTs were found at 383 addresses.','У 383 адресов нашли только запросы на выпуск SBT или NFT. Это не доказывает автоматизацию.'),10.4,'M',muted,mw=A)
 ref(t('Excel   /   Activity, Wallets                                         HTML   /   Wallet search','Excel   /   Активность, Кошельки                                     HTML   /   Поиск кошелька'))
 foot()
def farms():
 head(2,t('SCREENING RESULTS','РЕЗУЛЬТАТЫ ПРОВЕРКИ'),t('Potential farming networks','Потенциальные ботофермы'))
 kpis(152,[('13',t('Networks for review','Сетей для проверки')),('173',t('Wallets in these networks','Кошелька в этих сетях')),('181',t('SBTs held in total','SBT на этих кошельках'))])
 rule(230)
 para(L,260,t('We flagged a network when TON passed through at least five wallets in sequence and each obtained an SBT. This screening threshold cannot establish automation or common ownership.','В основной список вошли сети, где TON последовательно проходили через пять и более кошельков и каждый получал SBT. По этим признакам нельзя установить владельца или доказать автоматизацию.'),A,11.3,16.6,308)
 heading(345,t('Longest chain per network','Максимальная длина цепочки в сети'))
 table(364,[A-265,75,95,95],t(['Wallets in chain','Networks','Wallets','SBTs held'],['Кошельков в цепочке','Сетей','Кошельков','Всего SBT']),[[name]+[fmtn(v) for v in z[:3]] for name,z in zip(t(['10 or more','5 to 9','Main estimate'],['10 и более','От 5 до 9','Основной список']),[tiers[0],tiers[1],over[1]])],30,29,11)
 para(L,507,t('Of the 181 badges, 173 were issued during the observed sequences. The other eight were held by the same addresses. All 173 wallets made at most 1,000 outgoing transactions.','В цепочках выпущены 173 бейджа. Ещё 8 эти кошельки получили отдельно. Ни один из 173 кошельков не превысил порог в 1 000 исходящих транзакций.'),A,10.6,15,552,muted)
 tx(L,649,t('Across all 34 networks, 40 starting wallets had 38 different last senders of at least 0.085 TON.','Последнее пополнение от 0,085 TON у 40 стартовых кошельков пришло с 38 разных адресов.'),10.2,'M',teal,mw=A)
 heading(569,t('Including shorter chains','Если включить цепочки из 3–4 кошельков'))
 para(L,596,t('This adds 21 networks, 87 wallets and 556 badges. Only 123 of those badges were issued in the observed sequences. We show this broader case separately.','Добавится 21 сеть, 87 кошельков и 556 SBT. Из них в цепочках выпущены 123 бейджа. Остальные 433 бейджа эти адреса получили вне выявленных цепочек.'),A,11,16,630)
 rect(L,673,A,39,pale)
 tx(L+12,698,t('Broader estimate      34 networks      /      260 wallets      /      737 SBTs','Расширенный список      34 сети      /      260 кошельков      /      737 SBT'),12,'B',teal,mw=A-24)
 ref(t('Excel   /   Networks, Funding                                       HTML   /   Networks F01–F34','Excel   /   Сети, Источники                                              HTML   /   Сети F01–F34'))
 foot()
def budget():
 head(3,t('PAYMENT SCENARIOS','СЦЕНАРИИ КОМПЕНСАЦИИ'),t('Estimated payments in TON','Возможные выплаты в TON'))
 para(L,165,t('Each row is a separate option. Excluding a network removes the wallets and all their SBTs. These scenarios do not establish who owes what to whom.','Каждая строка — отдельный вариант выплаты. При исключении сети убираем кошельки и все их SBT. Ни одна из ставок не означает, что владельцам обещали эту сумму.'),A,11.4,16,212)
 def money(x):return fmtn(x) if isinstance(x,int) else nfloat(x,3).replace(',',' ') if False else f'{x:,.3f}'.replace(',',' ').replace('.',',') if lang=='RU' else f'{x:,.3f}'
 def block(y,idx,labs):
  table(y,[A-280,82,99,99],t(['Rate','All eligible','Excl. 13 nets','Excl. 34 nets'],['Ставка','Со всеми','Без 13 сетей','Без 34 сетей']),[[lab]+[money(cs[j]) for cs in costs] for lab,j in zip(labs,idx)],32,29,10.9,False)
 heading(244,t('All wallets with at least one SBT','Все кошельки хотя бы с одним SBT'))
 block(260,[0,1],t(['0.085 TON per SBT *','10 TON per wallet **'],['0,085 TON за каждый SBT *','10 TON на кошелёк **']))
 para(L,379,t('At 10 TON per wallet, excluding the 13 networks reduces the budget by 1,730 TON. Excluding all 34 reduces it by 2,600 TON.','При ставке 10 TON на кошелёк исключение 13 сетей уменьшит бюджет на 1 730 TON. Если исключить все 34 сети, разница составит 2 600 TON.'),A,11,15.4,413,teal,'M')
 heading(453,t('Only wallets with at least 50 SBTs','Только кошельки с 50 и более SBT'))
 block(469,[2,3,4],t(['0.085 TON per SBT *','10 TON per wallet **','100 TON per wallet **'],['0,085 TON за каждый SBT *','10 TON на кошелёк **','100 TON на кошелёк **']))
 para(L,618,t('We chose 50 SBTs to compare frequent collectors. Of the 442 eligible wallets, none are in the main list and four are in the broader list.','Порог в 50 SBT выбран для сравнения. Из 442 таких кошельков ни один не входит в основной список. Четыре входят в расширенный.'),A,10.6,14,649)
 para(L,669,t('* Holders sent 0.085 TON in 137,559 of 137,560 matched requests. This is a gross payment before refunds.','* В 137 559 из 137 560 сопоставленных запросов отправили 0,085 TON. Это сумма до возвратов.'),A,10,14,686,muted)
 para(L,704,t('** 10 TON matches one Junior Pilot transfer. 100 TON is a hypothetical higher rate.','** 10 TON — сумма одного перевода Junior Pilot. 100 TON — пример повышенной ставки.'),A,10,14,722,muted)
 ref(t('Excel   /   Budget     •     Editable rates and eligible counts','Excel   /   Бюджет     •     Ставки можно менять, суммы пересчитаются автоматически'))
 foot()
def notes():
 head(4,t('PROGRAM BUDGET AND SOURCES','БЮДЖЕТ ПРОГРАММЫ И ИСТОЧНИКИ'),t('What the records confirm','Что подтверждают данные'))
 heading(175,t('The $27 million figure','Откуда взялись $27 млн'))
 para(L,201,t('In March 2024, TON Foundation valued quests and airdrops at $22 million and prizes for projects at $5 million. Their sum may explain the figure. No $27 million debt to SBT holders was established.','В марте 2024 года TON Foundation оценила задания и раздачи в $22 млн, а призы для проектов — в $5 млн. Сумма этих статей может объяснить цифру $27 млн. Долг перед владельцами SBT на эту сумму не подтверждён.'),A,11.2,16,250)
 para(L,276,t('A badge could provide lottery entries. Calculating an individual claim requires XP awards and redemption records, which are unavailable in the public blockchain data.','Бейдж мог давать билеты в розыгрыше. Чтобы определить, кому и сколько причитается, нужен реестр начислений и обмена XP. В открытых данных блокчейна его нет.'),A,10.7,15,315,muted)
 heading(348,t('Junior Pilot payments','Выплаты Junior Pilot'))
 table(365,[A-250,118,132],t(['Date','Transfers','TON sent'],['Дата','Переводов','Отправлено TON']),[[a,fmtn(n),fmtn(n*10)] for a,n in zip(t(['22 March 2024','28 March 2024','Total'],['22 марта 2024','28 марта 2024','Всего']),[1619,123,1742])],25,25,10.8)
 para(L,490,t('We verified outgoing payments to 1,737 addresses. Other distributions may exist. The public data do not establish that these payments settled XP claims.','Проверили отправку средств на 1 737 адресов. Другие раздачи могли существовать. Подтвердить, что эти переводы погашали обязательства по XP, не удалось.'),A,10.6,15,531,muted)
 heading(563,t('Scope and method','Охват и методика'))
 for j,txt in enumerate(t(['TON ETL badges with individual contracts, first seen 28 May 2024 to 21 July 2026. Each outgoing transaction counts once. Counting could stop above 1,000.','We checked payments of at least 0.085 TON within an hour of both mints. We merged groups when the same unlabelled wallet had funded at least two addresses in each before their mints.','Transfer histories were partial for 17,430 wallets. Some links may be missing. Independent review of public data.'],['TON ETL, бейджи с отдельным контрактом с 28.05.2024 по 21.07.2026. Каждую исходящую транзакцию считали один раз. После превышения 1 000 подсчёт могли остановить.','Искали переводы от 0,085 TON в пределах часа от обоих выпусков. Группы объединяли, если один кошелёк без метки сервиса заранее пополнял минимум два адреса в каждой.','У 17 430 адресов история для поиска связей неполная. Часть связей могла остаться незамеченной. Это независимый анализ открытых данных.'])):
  para(L,588+j*42,txt,A,10.3,14,607+j*42)
 rule(712)
 for x,title_,link_ in [(L,t('Pilot rules','Правила'),pilotURL),(L+95,t('Season budget','Бюджет сезона'),budgetURL),(L+219,'Junior Pilot',postURL),(L+322,'TON Center','https://toncenter.com/api/v3/'),(L+444,'TonAPI','https://tonapi.io/')]:url(x,740,title_,link_)
 c.linkURL(f'TON-SBT-Brief-{lang}.xlsx',(L,H-771,L+171,H-750),relative=0)
 tx(L,765,t('Excel   /   Junior Pilot, Sources','Excel   /   Junior Pilot, Ссылки'),10,'M',muted)
 foot()
for lang in ['EN','RU']:
 t=pick(lang);file=output/f'TON-SBT-Brief-{lang}.pdf'
 c=Canvas(str(file),pagesize=A4);c.setTitle(t('TON | SBT summary','TON | Обзор SBT'));c.setAuthor('@fiscalforever')
 for j,fn in enumerate([cover,farms,budget,notes]):
  c.bookmarkPage(str(j));c.addOutlineEntry(t(['Activity','Potential farms','Payments','Sources'],['Активность','Потенциальные ботофермы','Выплаты','Источники'])[j],str(j))
  fn()
 c.save()
 from shutil import which
 exe=which('pdftoppm')
 if exe:
     subprocess.run([str(exe),'-png','-scale-to','1120',str(file),str(base/('brief-'+lang))],check=True)
