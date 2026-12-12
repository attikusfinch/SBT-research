def add_finance(w,s,g,t,fmt,bar,sub,note,big,link,lead,title,table,jump,h,fin,dt):
 from financial_data import paid,jp,pilot,registry,prior,samples,units,rates,amount,scenarios,postURL,budgetURL,pilotURL,funderURL,jpURL
 from datetime import datetime
 def make(en,ru):return w.add_worksheet(t(en,ru))
 pay=make('Payments','Переводы');roster=make('Junior Pilot','Junior Pilot');costs=make('Mint samples','Выборка выпусков');src=make('Sources','Источники')
 for sh in [fin,src]:
  sh.hide_gridlines(2);sh.set_zoom(90);sh.set_column(0,7,16);sh.set_default_row(23);sh.set_paper(9);sh.fit_to_pages(1,1);sh.set_tab_color('#1EAEFB')
 bar(fin,1,t('SBT rewards and payments','Вознаграждения и выплаты за SBT'),title,39)
 bar(fin,2,t('Independent review by @fiscalforever    /    Through 11 Dec 2026 UTC','Независимый обзор @fiscalforever    /    Данные по 11 декабря 2026 г., UTC'),lead)
 bar(fin,4,t('Amount owed to SBT holders   /   Undetermined','Сумма задолженности перед владельцами SBT не установлена'),big,30)
 from report_data import foot_labels
 bar(fin,5,t('Each row is a separate estimate. Do not add the budgets. Change a blue cell to test a different rate.','Каждая строка — отдельный расчёт. Бюджеты не складываются. Ставки в голубых ячейках можно менять.'),note,29)
 def cell(sh,j,span,text,style):
  if len(span)==2:sh.merge_range(span[0]+str(j)+':'+span[1]+str(j),text,style)
  else:sh.write(span+str(j),text,style)
 def number(z,edit=False):return fmt(num_format=z,align='center',bold=True,bg_color='#DCF2FF' if edit else '#F3F7FA',font_color='#006BA3' if edit else '#10161F')
 integer=number('#,##0');body=fmt(indent=1,text_wrap=True)
 reg=t('Register','Реестр');ov=s.get_name()
 bar(fin,7,t('A    /    Reimburse the estimated amount sent per badge','А    /    Возместить сумму, которую отправляли за выпуск каждого бейджа'),sub)
 bar(fin,11,t('* Each of 54 holders in the mint sample sent 0.085 TON. This is the gross payment before refunds and additional fees. For 50 badges the estimate is 50 × 0.085 = 4.25 TON.','* В 54 проверенных выпусках владелец каждый раз отправлял 0,085 TON. Возвраты и дополнительные комиссии не учтены. Для 50 бейджей расчёт даёт 50 × 0,085 = 4,25 TON.'),note,37)
 bar(fin,13,t('B    /    Pay a fixed amount once per address, regardless of badge count','Б    /    Перечислить фиксированную сумму один раз на адрес, независимо от числа бейджей'),sub)
 for j,count,rate in [(8,t('Badges','Бейджей'),t('TON per SBT *','TON за SBT *')),(14,t('Addresses','Адресов'),t('TON per address','TON за адрес'))]:
  for span,label in zip(['AD','E','F','GH'],[t('Who receives payment?','Кому платим'),count,rate,t('Total budget in TON','Бюджет в TON')]):cell(fin,j,span,label,h)
 formulas=[f"SUM('{reg}'!B3:B78279)",f"'{ov}'!H12",f"E15-'{ov}'!F12",f"""SUMIF('{reg}'!B3:B78279,">=50")""",f"SUM('{ov}'!H9:H11)","E17"]
 for i,n in enumerate([9,15,16,10,17,18]):
  fin.set_row(n-1,33);cell(fin,n,'AD',foot_labels(t)[i],body)
  fin.write_formula(f'E{n}','='+formulas[i],integer,units[i])
  fin.write_number(f'F{n}',float(rates[i]),number('#,##0.000',True))
  cell(fin,n,'GH','',integer);fin.write_formula(f'G{n}',f'=ROUND(E{n}*F{n},3)',number('#,##0.000'),float(amount[i]))
 for rg in ['F9:F10','F15:F18']:fin.data_validation(rg,{'validate':'decimal','criteria':'>=','value':0})
 bar(fin,19,t('10 TON was the size of one Junior Pilot transfer. The 100 TON option is hypothetical. A wallet with exactly 50 badges receives a single payment under either option.','10 TON — один перевод Junior Pilot. Для сравнения взяли 100 TON. Кошелёк с 50 бейджами получит выбранную сумму один раз.'),note,37)
 bar(fin,20,t('** 442 wallets have 50 or more badges each. Together they hold 50,313 SBTs. We chose this threshold to compare frequent collectors. It is not an eligibility rule.','** У 442 кошельков по 50 и более SBT. Вместе у них 50 313 бейджей. Порог 50 выбрали для сравнения. В правилах программы такого условия для выплат нет.'),note,38)
 bar(fin,21,t('*** 383 addresses sent only SBT or NFT mint requests. Excluding them leaves 78,277 − 383 = 77,894 addresses. This includes seven unresolved cases. At 10 TON per address the difference is 3,830 TON.','*** 383 адреса отправляли только запросы на выпуск SBT или NFT. Остаётся 78 277 − 383 = 77 894 адреса. В том числе семь спорных. При ставке 10 TON разница составит 3 830 TON.'),note,40)
 bar(fin,23,t('C    /    Junior Pilot payments in March 2024','В    /    Переводы Junior Pilot в марте 2024 года'),sub)


 for j,txt,fx,v in [(24,t('Sent on 22 March, TON','Отправлено 22 марта, TON'),f"""SUMIF('{pay.get_name()}'!A3:A1744,22,'{pay.get_name()}'!B3:B1744)""",16190),(25,t('Sent on 28 March, TON','Отправлено 28 марта, TON'),f"""SUMIF('{pay.get_name()}'!A3:A1744,28,'{pay.get_name()}'!B3:B1744)""",1230),(26,t('Total sent across both batches, TON','Всего отправлено за две раздачи, TON'),'H24+H25',17420),(27,t('Announced on 22 March, TON','Объявлено 22 марта, TON'),'16222',16222),(28,t('Unexplained difference on 22 March, TON','Необъяснённая разница за 22 марта, TON'),'H27-H24',32)]:
  cell(fin,j,'AG',txt,body)
  if j==27:fin.write_number('H27',v,integer)
  else:fin.write_formula(f'H{j}','='+fx,integer,v)
 bar(fin,29,t('The 17,420 TON distribution covered a separate pilot group. No record links those transfers to XP redemption. We have not deducted them from the scenarios.','Раздача 17 420 TON относилась к отдельной пилотной группе. Связь этих платежей с обменом XP не подтверждена. Сумма не вычтена из сценариев.'),note,40)
 bar(fin,31,t('D    Open the supporting records','D    Перейти к данным'),sub)
 for i,sh in enumerate([s,g,pay,roster,costs,src]):
  j=32+i//3;idx=i%3;cell(fin,j,['AC','DF','GH'][idx],'',link);jump(fin,j,[0,3,6][idx],sh,sh.get_name())
 bar(fin,35,t('The $27 million claim is unverified. See Sources for the two separate budget lines and the original pilot terms.','Заявление о долге в $27 млн не подтверждено. На листе «Источники» приведены две статьи бюджета и условия пилота.'),big,39)
 bar(fin,36,'@fiscalforever',note)
 bar(src,1,t('Sources and interpretation','Источники и пояснения'),title,39)
 bar(src,2,t('Independent review by @fiscalforever','Независимый обзор @fiscalforever'),lead)
 for i,(label,url,desc) in enumerate([
 ('29.01.2024   /   The Open League Pilot Season',pilotURL,t('The archived plan described a weekly XP lottery. SBTs represented entries. One XP was to be worth 1 TON on the last day of Season 2.','План пилота предусматривал еженедельный розыгрыш XP. SBT давали шансы в розыгрыше. К последнему дню второго сезона курс должен был составить 1 TON за 1 XP.')),
 ('19.03.2024   /   The Open League Season 1',budgetURL,t('The archive lists $22 million for quests and airdrops and $5 million for project prizes. Adding them does not establish a $27 million debt to SBT holders.','В архиве указаны $22 млн на задания и раздачи и $5 млн на призы проектам. Их сумма не доказывает долг перед владельцами SBT в $27 млн.')),
 ('22.03.2024   /   Junior Pilot',postURL,t('The channel announced 16,222 TON for Level 1. We identified 16,190 TON in the first batch.','Канал объявил 16 222 TON за первый уровень. В первой раздаче нашли 16 190 TON.')),
 (t('Funding address','Адрес финансирования'),funderURL,t('Five distribution addresses sent 1,742 transfers of 10 TON each. The Payments sheet contains the sender, recipient and transaction hashes.','Пять адресов отправили 1 742 перевода по 10 TON. На листе «Переводы» указаны отправители, получатели и хеши транзакций.')),
 (t('Junior Pilot collection','Коллекция Junior Pilot'),jpURL,t('Matches are based on the full period. Earlier payments can precede the first archived badge record. ID refers to the activity register where available.','Адреса сопоставлены за весь период. Платёж мог предшествовать первой записи бейджа в архиве. ID обозначает совпадение с реестром активности.')),
 ('TON ETL   /   AWS','https://github.com/ton-studio/ton-etl/blob/main/datalake/README.md',t('Badge records and first observed dates. TON Center and TonAPI supplied the transaction evidence. One person can control more than one address.','Источник данных о бейджах и датах их появления. Историю операций проверяли через TON Center и TonAPI. Один человек может управлять разными адресами.'))]):
  j=4+3*i;bar(src,j,'',link);src.write_url(f'A{j}',url,link,label);bar(src,j+1,desc,note,41)
 jump(src,23,0,fin,fin.get_name())
 table(pay,t(['Mar 2024 UTC','TON','Junior Pilot','Before badge','Register ID','Recipient','Distributor','Funding tx','Sending tx','Message hash'],['Март 2024 UTC','TON','Junior Pilot','Раньше SBT','ID реестра','Получатель','Отправитель','Хеш финансирования','Хеш отправки','Хеш сообщения']),[18,12,19,20,18,76,76,76,76,76],([int(r['utc_time'][8:10]),int(r['nanoton'])//10**9,t('Yes','Да') if r['wallet'] in jp else t('No','Нет'),(t('Yes','Да') if prior(r) else t('No','Нет')) if r['wallet'] in jp else '—',registry.get(r['wallet'],{}).get('id','—'),r['wallet'],r['distributor'],r['funding_tx'],r['sending_tx'],r['message_hash']] for r in paid),'PilotPayments')
 table(roster,t(['Badges','22 Mar txs','28 Mar txs','Sent TON','Register ID','First badge (UTC)','Recipient'],['Бейджи','22 марта, шт.','28 марта, шт.','Отправлено TON','ID реестра','Первый SBT (UTC)','Получатель']),[15,19,19,22,18,27,76],([int(r[k]) for k in ('junior_pilot','march22_transfers','march28_transfers','sent_ton')]+[registry.get(r['wallet'],{}).get('id','—'),datetime.fromisoformat(r['first_junior_utc'][:19]) if r['first_junior_utc'] else None,r['wallet']] for r in pilot),'JuniorRoster')
 table(costs,t(['Sample','Date UTC','Sent TON','Owner sent','Root tx','Mint tx','Sender','Collection','Badge'],['Серия','Дата UTC','Сумма TON','Платил владелец','Исходная транзакция','Выпуск','Отправитель','Коллекция','Бейдж']),[25,20,18,24,76,76,76,76,76],(['Pilot' if r['cohort'].startswith('0:') else 'TON Society / ID',datetime.utcfromtimestamp(int(r['timestamp'])).date().isoformat(),int(r['sent_nanoton'])/1e9,t('Yes','Да') if r['sender']==r['owner'] else t('No','Нет'),r['root_tx'],r['mint_tx'],r['sender'],r['collection'],r['address']] for r in samples),'MintSample')
