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
 heading(471,t('Which addresses received transfers?','Куда отправили средства?'))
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
