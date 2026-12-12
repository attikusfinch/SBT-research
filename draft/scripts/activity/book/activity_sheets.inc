def flag(v):return t('Yes','Да') if v else t('No','Нет')
def clock(s):return datetime.utcfromtimestamp(s)
def measures():
 title1=t('Wallet activity','Активность кошельков')
 act.hide_gridlines(2);act.set_zoom(90);act.set_default_row(23);act.set_tab_color('#1EAEFB')
 act.set_column(0,0,21);act.set_column(1,7,16.2);act.set_paper(9);act.fit_to_pages(1,1)
 bar(act,1,title1,title,39)
 bar(act,2,t('Independent review by @fiscalforever    /    From first recorded transaction through 11 Dec 2026 UTC','Независимый обзор @fiscalforever    /    С первой транзакции по 11 декабря 2026 г., UTC'),lead,24)
 bar(act,4,t('01    Outgoing transactions, including badge requests','01    Исходящие транзакции за всё время, включая запросы на выпуск бейджей'),sub)
 for i,lab in enumerate(t(['Transactions','Addresses','Total SBTs','Avg. SBTs','% of addresses','% of SBTs','Addresses with 50+ SBTs','Linked addresses *'],['Транзакции','Адресов','Всего SBT','SBT на адрес','Доля адресов','Доля SBT','Адресов с 50 и более SBT','Есть связи *'])):act.write(4,i,lab,h)
 act.set_row(4,39)
 tp=txsheet.get_name()
 integer=fmt(num_format='#,##0',align='center');percent=fmt(num_format='0.00%',align='center');avg=fmt(num_format='0.00',align='center')
 for j,(n,bd,st) in enumerate(summarytx,6):
  act.write('A'+str(j),txbands(t)[j-6],big if j==11 else note)
  criteria=f"'{tp}'!$C$3:$C$78279,A{j}"
  for colu,formula,cache,style in [
   ('B',f'COUNTIF({criteria})',n,integer),('C',f"SUMIF({criteria},'{tp}'!$B$3:$B$78279)",bd,integer),
   ('D',f'IFERROR(C{j}/B{j},0)',bd/n if n else 0,avg),('E',f'B{j}/$B$13',n/78277,percent),('F',f'C{j}/$C$13',bd/226432,percent),
   ('G',f"""COUNTIFS({criteria},'{tp}'!$B$3:$B$78279,">=50")""",summaryhi[j-6][0],integer),
   ('H',f"""COUNTIFS({criteria},'{tp}'!$I$3:$I$78279,"{flag(True)}")""",st,integer)]:
    act.write_formula(colu+str(j),'='+formula,style,cache)
 act.write('A13',t('Total','Итого'),big)
 for k,z in zip('BCEFGH',[78277,226432,1,1,442,466]):
  act.write_formula(k+'13',f'=SUM({k}6:{k}12)',fmt(num_format='0%' if k in 'EF' else '#,##0',bold=True,bg_color=pale,align='center'),z)
 act.write_formula('D13','=C13/B13',avg,226432/78277)
 act.conditional_format('B6:B11',{'type':'data_bar','bar_color':'#1EAEFB','bar_solid':True})
 bar(act,14,t('* Either end of a transfer where the balance was too low and the recipient’s next transaction requested an SBT. A link does not identify a bot.','* Отправитель или получатель перевода, после которого денег хватило на выпуск и следующей операцией стал запрос SBT. Связь не доказывает автоматизацию.'),note,38)
 for i,(cc,lab,color) in enumerate([('B',t('Addresses per activity band','Адресов по числу транзакций'),'#1EAEFB'),('C',t('Badges held by each group','Бейджей у каждой группы'),'#006CA6')]):
  chart=w.add_chart({'type':'bar'});chart.add_series({'categories':[act.get_name(),5,0,10,0],'values':[act.get_name(),5,1+i,10,1+i],'fill':{'color':color},'border':{'none':True},'data_labels':{'value':True,'position':'outside_end','num_format':'#,##0','font':{'size':9,'color':ink}}})
  chart.set_legend({'none':True});chart.set_title({'name':lab,'name_font':{'name':'Google Sans','size':12,'color':ink}})
  chart.set_y_axis({'reverse':True,'num_font':{'size':9},'major_tick_mark':'none','line':{'none':True}})
  chart.set_x_axis({'visible':False,'major_gridlines':{'visible':False},'max':33000 if not i else 105000})
  chart.set_chartarea({'border':{'none':True}});chart.set_size({'width':457,'height':246})
  act.insert_chart('A16' if i==0 else 'E16',chart)
 bar(act,25,t('02    How to check an address','02    Как проверить конкретный кошелёк'),sub)
 bar(act,26,t('Open Counts to compare outgoing transactions with badge counts. Look up IDs 273, 272 and 279. All three hold 70 SBTs. The page shows the exact count when available and a lower bound above 1,000.','Откройте лист «Операции» и найдите ID 273, 272 и 279. У каждого 70 бейджей. Число транзакций указано точно или как нижняя граница для группы свыше 1 000.'),note,40)
 bar(act,27,t('Group 3 follows the 22 Normie addresses. Select that group on the Transfers sheet to check all 21 steps. Groups refer to connections in this sample, not to known owners.','Группа 3 — маршрут по 22 адресам Normie. Отфильтруйте её на листе «Связи», чтобы проверить все 21 перевод. Участники группы могли принадлежать разным людям.'),note,39)
 for i,sh in enumerate([txsheet,group_sheet,edge_sheet,fin,s,g,reg,exc]):
  j=29+i//4;k=(i%4)*2
  act.merge_range(j-1,k,j-1,k+1,'',link);jump(act,j,k,sh,sh.get_name())
 bar(act,32,'@fiscalforever',note)
def tx_rows():
 for r in rows:
  mode=r['mode'];net=r['net'];partial=mode=='over'
  relation='>' if r['nt']>r['n'] else '=' if r['nt']==r['n'] else '<'
  yield [r['id'],r['n'],txbands(t)[r['txbin']],r['nt'] if r['nt'] else None,t('Minimum','Не менее') if partial else t('Exact','Точно') if r['nt'] else t('No history','Нет истории'),None if partial else r['mt'],None if partial else r['other'],net['group'] if net else None,flag(net and net['strong']),relation if r['nt'] else '—',legend(t)[group_index(r)],r['wallet'],date(r['first_sbt_utc']),date(r['last_sbt_utc'])]
table(txsheet,t(['ID','SBTs','Transactions','Outgoing count','Precision','Mint requests','Other txs','Group ID','Both checks *','Txs vs SBTs','Other activity','TON address','First SBT (UTC)','Last SBT (UTC)'],['ID','SBT','Транзакции','Исходящих','Точность','Запросы SBT/NFT','Другие тр.','Группа','Оба признака *','Тр. и SBT','Другие действия','Адрес TON','Первый SBT (UTC)','Последний SBT (UTC)']),[17,11,18,16,18,22,18,14,20,16,36,76,27,27],tx_rows(),'Activity')
txsheet.write_comment('D2',t('Each transaction is counted once. For a minimum, the count was stopped above 1,000, and the split is left blank.','Каждая транзакция учтена один раз. «Не менее» означает, что порог 1 000 подтверждён, а подсчёт остановлен. Разбивка в этом случае оставлена пустой.'))
txsheet.write_comment('I2',t('A transfer met both checks. See Transfers for the direction and amounts.','Участник перевода, который прошёл обе проверки. Направление и суммы есть на листе «Связи».'))
txsheet.write_comment('J2',t('Compare outgoing transactions with SBT count. A > sign means more transactions.','Сравнение исходящих транзакций с числом SBT. Знак > означает, что транзакций больше.'))
table(group_sheet,t(['Group','Addresses','Transfers','Both checks','Longest route (addresses)','First mint (UTC)','Last mint (UTC)','Collections','Address IDs'],['Группа','Адресов','Переводов','Оба признака','Длина цепочки в адресах','Первый выпуск (UTC)','Последний выпуск (UTC)','Коллекции','ID адресов']),[17,16,17,20,28,27,27,82,79],([q['id'],q['n'],q['edges'],q['strict'],q['maxrun'],clock(q['start']),clock(q['end']),q['name'],', '.join(map(str,q['addrs']))] for q in netgroups),'Networks')
def hop_rows():
 for e in netlinks:
  yield [e['group'],e['sender'],e['recipient'],e['amount']/1e9,e['pre']/1e9,e['post']/1e9,e['delay'],flag(e['low']),flag(e['next']),flag(e['strong']),clock(e['source_time']),clock(e['at']),clock(e['received']),clock(e['request_time']),clock(e['destination_time']),e['source_name'],e['destination_name'],byid[e['sender']]['wallet'],byid[e['recipient']]['wallet'],e['source_tx'],e['tx'],e['rx'],e['destination_tx'],e['msg'],e['source_badge'],e['destination_badge']]
table(edge_sheet,t(['Group','From ID','To ID','TON sent','Before (TON)','After (TON)','Delay, seconds','Too little TON','Mint next','Both checks','A minted (UTC)','A sent (UTC)','B received (UTC)','B requested (UTC)','B minted (UTC)','Collection A','Collection B','Sender A','Recipient B','Mint A','Payment','Receipt','Mint B','Message','SBT A','SBT B'],['Группа','От ID','Кому ID','TON','Баланс до, TON','Баланс после, TON','До запроса, сек.','Не хватало TON','Запрос сразу','Оба признака','Выпуск A (UTC)','Отправка A (UTC)','Получение B (UTC)','Запрос B (UTC)','Выпуск B (UTC)','Коллекция A','Коллекция B','Отправитель A','Получатель B','Хеш выпуска A','Хеш перевода','Хеш получения','Хеш выпуска B','Хеш сообщения','SBT A','SBT B']),[17,13,13,19,21,21,21,19,19,18]+[27]*5+[44,44]+[76]*9,hop_rows(),'Transfers')
edge_sheet.set_column(3,5,22,fmt(num_format='0.000000000',align='center'))
edge_sheet.conditional_format('J3:J447',{'type':'text','criteria':'containing','value':flag(True),'format':fmt(bg_color=pale,font_color=sea,bold=True)})
for i,e in enumerate(netlinks,2):
 for j,key in enumerate(('source_tx','tx','rx','destination_tx'),19):
  edge_sheet.write_url(i,j,'https://tonviewer.com/transaction/'+e[key],link,e[key])
measures()
