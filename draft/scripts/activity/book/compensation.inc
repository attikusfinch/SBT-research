def budgets():
 head(4,t('PAYMENT EXAMPLES','ВАРИАНТЫ ВЫПЛАТ'),t('What would each option cost?','Сколько стоит каждый вариант?'))
 para(L,152,t('We found 226,432 individual TON Society and TON ID badges on 78,277 addresses. A single address may hold several badges. Each row is a separate estimate. Do not add them together.','В блокчейне нашли 226 432 бейджа TON Society и TON ID на 78 277 адресах. У одного адреса может быть несколько бейджей. Каждая строка — отдельный вариант. Суммы не складываются.'),A,10.9,15.5,190)
 def decimal(v):
  a,_,b=format(v,'f').partition('.');b=b.rstrip('0');return fmtn(int(a))+(t('.',',')+b if b else '')
 def row(i,label):
  return [label,fmtn(units[i])+' × '+rates[i].replace('.',t('.',',')),decimal(amount[i])]
 heading(217,t('A. Reimburse an estimated amount per badge','А. Возместить расходы за каждый бейдж'))
 table(230,[A-235,126,109],t(['Who would receive payment?','Badges × TON each','Budget in TON'],['Кому платим','Бейджи × TON за шт.','Бюджет, TON']),[
  row(0,t('All 78,277 addresses','Всем 78 277 адресам')),
  row(3,t('442 addresses with 50 or more SBTs **','442 адресам с 50 и более SBT **'))],25,25,10.4,False)
 para(L,324,t('* Why 0.085 TON? In all 54 sampled mints, the holder sent this amount to the collection. It estimates the payment at minting. Refunds, fees and quest costs can change the actual expense.','* Почему 0,085 TON? Во всех 54 проверенных случаях владелец отправил эту сумму при выпуске одного бейджа. Реальные расходы зависят ещё от возвратов, комиссий и стоимости заданий.'),A,10.2,14,358)
 heading(388,t('B. Pay once per address','Б. Заплатить один раз на адрес'))
 table(401,[A-235,126,109],t(['Who would receive payment?','Addresses × TON each','Budget in TON'],['Кому платим','Адреса × TON за адрес','Бюджет, TON']),[
  row(1,t('Every address with at least one SBT','Всем, у кого есть хотя бы один SBT')),
  row(2,t('All except 383 that only requested badges ***','Всем, кроме 383 адресов только со сбором ***')),
  row(4,t('Only addresses with 50 or more SBTs **','Только адресам с 50 и более SBT **')),
  row(5,t('Same 442 addresses at ten times the rate','Тем же 442 адресам, но в десять раз больше'))],25,25,10.4,False)
 para(L,548,t('10 TON was the size of one Junior Pilot transfer. 100 TON is a hypothetical comparison. Neither rate establishes a debt. The pilot payments were for a different group and have not been deducted.','10 TON — размер одного перевода Junior Pilot. 100 TON взяли для сравнения. Эти ставки не устанавливают долг. Выплаты пилота не вычитаем, поскольку у него был другой состав участников.'),A,10.1,14,581)
 para(L,601,t('** We chose 50 badges to examine frequent collectors. The 442 addresses in this group hold 50,313 SBTs. The program did not set this threshold for compensation.','** Порог 50 SBT выбрали для анализа частых сборщиков. У 442 таких адресов в сумме 50 313 бейджей. Это условие расчёта, а не правило программы.'),A,10.2,14,635)
 para(L,650,t('*** For 383 addresses we found only requests to mint SBTs or NFTs. Removing them leaves 78,277 − 383 = 77,894 addresses, including seven unresolved cases. At 10 TON each the budget falls by 3,830 TON.','*** У 383 адресов нашли только запросы на выпуск SBT или NFT. Если их исключить, останется 78 277 − 383 = 77 894 адреса, включая 7 спорных. При выплате по 10 TON бюджет снизится на 3 830 TON.'),A,10.2,14,688)
 box(707,62,t('Example for a wallet holding exactly 50 badges','Пример для кошелька с 50 бейджами'),t('Per badge it gets 50 × 0.085 = 4.25 TON. At 10 TON per address it gets 10 TON once.','За бейджи он получит 50 × 0,085 = 4,25 TON. При ставке 10 TON на адрес — 10 TON один раз.'))
 foot()
