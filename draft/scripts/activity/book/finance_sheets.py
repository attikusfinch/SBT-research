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
 bar(fin,5,t('Public records do not establish a debtor, eligible creditors or unpaid XP balances. These are alternative cost estimates. Each row is independent.','Публичные данные не устанавливают должника, получателей и остатки неоплаченных XP. Каждая строка ниже показывает отдельный сценарий. Складывать строки нельзя.'),note,39)
 bar(fin,7,t('01    Scenarios    /    Edit the blue rates to recalculate the budgets in TON','01    Сценарии    /    Измените ставки в голубых ячейках для пересчёта бюджета в TON'),sub)
 def cell(sh,j,span,text,style):
  if len(span)==2:sh.merge_range(span[0]+str(j)+':'+span[1]+str(j),text,style)
  else:sh.write(span+str(j),text,style)
 for x,k in zip(['AC','D','E','F','GH'],t(['Population','Unit','Count','TON per unit','Budget in TON'],['Группа','Единица','Количество','TON за ед.','Бюджет в TON'])):cell(fin,8,x,k,h)
 def number(z,edit=False):return fmt(num_format=z,align='center',bold=True,bg_color='#DCF2FF' if edit else '#F3F7FA',font_color='#006BA3' if edit else '#10161F')
 integer=number('#,##0');body=fmt(indent=1,text_wrap=True)
 reg=t('Register','Реестр');ov=s.get_name()
 formulas=[f"SUM('{reg}'!B3:B78279)",f"'{ov}'!H12",f"E10-'{ov}'!F12",f"""SUMIF('{reg}'!B3:B78279,">=50")""",f"SUM('{ov}'!H9:H11)","E13"]
 for i,label in enumerate(scenarios(t)):
  n=i+9;fin.set_row(n-1,27);cell(fin,n,'AC',label,body)
  cell(fin,n,'D','SBT' if i in (0,3) else t('Address','Адрес'),body)
  fin.write_formula(f'E{n}','='+formulas[i],integer,units[i])
  fin.write_number(f'F{n}',float(rates[i]),number('#,##0.000',True))
  cell(fin,n,'GH','',integer);fin.write_formula(f'G{n}',f'=ROUND(E{n}*F{n},3)',number('#,##0.000'),float(amount[i]))
 fin.data_validation('F9:F14',{'validate':'decimal','criteria':'>=','value':0})
 bar(fin,15,t('0.085 TON is the amount sent in 54 sampled mints. It excludes refunds and additional costs. The 50+ threshold and the rates per address are modeling assumptions.','0,085 TON — отправленная сумма в 54 проверенных выпусках. Возвраты и прочие расходы не учтены. Порог 50 SBT и ставки на адрес выбраны для расчёта.'),note,39)
 bar(fin,17,t('02    Junior Pilot    /    Outgoing payments in March 2024','02    Junior Pilot    /    Исходящие выплаты в марте 2024 г.'),sub)
 for j,txt,fx,v in [(18,t('Sent on 22 March, TON','Отправлено 22 марта, TON'),f"""SUMIF('{pay.get_name()}'!A3:A1744,22,'{pay.get_name()}'!B3:B1744)""",16190),(19,t('Sent on 28 March, TON','Отправлено 28 марта, TON'),f"""SUMIF('{pay.get_name()}'!A3:A1744,28,'{pay.get_name()}'!B3:B1744)""",1230),(20,t('Total sent across both batches, TON','Всего отправлено за две раздачи, TON'),'H18+H19',17420),(21,t('Announced on 22 March, TON','Объявлено 22 марта, TON'),'16222',16222),(22,t('Unexplained difference on 22 March, TON','Необъяснённая разница за 22 марта, TON'),'H21-H18',32)]:
  cell(fin,j,'AG',txt,body)
  if j==21:fin.write_number('H21',v,integer)
  else:fin.write_formula(f'H{j}','='+fx,integer,v)
 bar(fin,23,t('The 17,420 TON distribution covered a separate pilot group. No record links those transfers to XP redemption. We have not deducted them from the scenarios.','Раздача 17 420 TON относилась к отдельной пилотной группе. Связь этих платежей с обменом XP не подтверждена. Сумма не вычтена из сценариев.'),note,40)
 bar(fin,25,t('03    Open the supporting records','03    Перейти к данным'),sub)
 for i,sh in enumerate([s,g,pay,roster,costs,src]):
  j=26+i//3;idx=i%3;cell(fin,j,['AC','DF','GH'][idx],'',link);jump(fin,j,[0,3,6][idx],sh,sh.get_name())
 bar(fin,29,t('The $27 million claim is unverified. See Sources for the two separate budget lines and the original pilot terms.','Заявление о долге в $27 млн не подтверждено. На листе «Источники» приведены две статьи бюджета и условия пилота.'),big,39)
 bar(fin,30,'@fiscalforever',note)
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
