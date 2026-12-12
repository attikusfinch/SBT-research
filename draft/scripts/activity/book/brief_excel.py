from cohorts import *
from financial_data import pilotURL,budgetURL,postURL,funderURL,jpURL
import xlsxwriter
lang=sys.argv[1];t=lambda en,ru: en if lang=='EN' else ru
w=xlsxwriter.Workbook(base.parent/'results'/f'TON-SBT-Brief-{lang}.xlsx',{'strings_to_urls':False,'strings_to_formulas':False})
w.set_properties({'title':'TON | SBT','author':'@fiscalforever'})
def fmt(**opts):return w.add_format(dict(font_name='Google Sans',font_size=11,font_color='#182637',valign='vcenter')|opts)
navy='#10161F';teal='#006CA6';pale='#E6F5FF'
head=fmt(bg_color=navy,bold=True,font_color='white',text_wrap=True,align='center')
title=fmt(bg_color=navy,bold=True,font_color='white',indent=1,font_size=15)
sub=fmt(bg_color=pale,bold=True,font_color=teal,indent=1,text_wrap=True)
note=fmt(text_wrap=True,indent=1,font_color='#415972')
go=fmt(font_color=teal,underline=1,indent=1)
num=fmt(align='center',num_format='#,##0');v=fmt(align='center');cash=fmt(num_format='#,##0.000',align='center');rate=fmt(bg_color='#FFEBC7',align='center',num_format='0.000')
pct=fmt(align='center',num_format='0.00%');ton=fmt(num_format='0.000000000',align='center')
code=fmt(font_name='Consolas',font_size=10)
band=fmt(bg_color='#F0F8FE')
names=t(['Activity','Budget','Networks','Funding','Shared senders','Members','Wallets','Transfers','Credits','Junior Pilot','Sources'],['Активность','Бюджет','Сети','Источники','Общие отправители','Участники','Кошельки','Переводы','Пополнения','Junior Pilot','Ссылки'])
sheets=[w.add_worksheet(z) for z in names]
def setup(ix,widths):
 sh=sheets[ix];sh.hide_gridlines(2);sh.set_zoom(87);sh.set_tab_color(teal if ix<5 else navy);sh.set_default_row(25);sh.set_row(0,40)
 for j,k in enumerate(widths):sh.set_column(j,j,max(k,17 if j==0 else k),code if k>=70 else v)
 sh.write_blank(0,0,None,title);sh.insert_image('A1',str(base/'ton-logo.png'),dict(x_scale=.13,y_scale=.13,x_offset=15,y_offset=11,url='https://ton.org/'))
 sh.merge_range(0,1,0,len(widths)-1,names[ix]+'     /     TON Society + TON ID     /     @fiscalforever',title)
 sh.set_landscape();sh.fit_to_pages(1,1 if ix<=1 else 0);sh.set_paper(9)
 return sh
def bar(sh,i,txt,style=note,h=35):
 sh.merge_range(i-1,0,i-1,5,txt,style);sh.set_row(i-1,h)
def table(ix,headers,widths,values,nanos=(),hyper=()):
 sh=setup(ix,widths);sh.freeze_panes(2,1);sh.set_row(1,40);sh.repeat_rows(0,1)
 assert len(headers)==len(widths) and len(set(headers))==len(headers)
 for j in nanos:sh.set_column(j,j,widths[j],ton)
 for i,row in enumerate(values,2):
  assert len(row)==len(headers)
  sh.write_row(i,0,row)
  for j in hyper:
   if row[j]:sh.write_url(i,j,'https://tonviewer.com/transaction/'+row[j],go,row[j])
 sh.add_table(1,0,i,len(widths)-1,{'style':None,'columns':[{'header':x,'header_format':head} for x in headers]})
 sh.conditional_format(2,0,i,len(widths)-1,{'type':'formula','criteria':'=MOD(ROW(),2)=0','format':band})
 print(ix,names[ix],i-1,flush=True)
def tier(c):return t('Main','Основной') if c['size']>=5 else t('Additional','Дополнительный')
def yn(b):return t('Yes','Да') if b else t('No','Нет')
def join(a):return ', '.join(map(str,a))
a=setup(0,[25,19,18,19,18,18]);bar(a,2,t('78,277 wallets   /   226,432 SBTs   /   Outgoing activity through 11 Dec 2026 UTC','78 277 кошельков   /   226 432 SBT   /   Исходящие операции по 11 декабря 2026 г., UTC'),sub)
labs=t(['1–10','11–50','51–100','101–500','501–1,000','Over 1,000','No history'],['1–10','11–50','51–100','101–500','501–1 000','Более 1 000','Нет истории'])
a.write_row('A4',t(['Transactions','Wallets','SBTs','SBTs / wallet','Wallet share','SBT share'],['Транзакций','Кошельков','SBT','SBT на адрес','Доля адресов','Доля SBT']),head)
for i,(n,b) in enumerate(bins+[[78277,226432]],4):
 a.write(i,0,labs[i-4] if i<11 else t('Total','Итого'),sub)
 for j,(x,sty) in enumerate([(n,num),(b,num),(b/n,fmt(align='center',num_format='0.00')),(n/78277,pct),(b/226432,pct)],1):a.write(i,j,x,sty)
for col in ['B','C']:a.conditional_format(col+'5:'+col+'10',{'type':'data_bar','bar_color':'#56C4FF','bar_solid':True,'min_type':'num','min_value':0})
bar(a,14,t('Potential networks    /    Main and broader estimates overlap','Потенциальные ботофермы    /    Расширенный список уже включает основной'),sub)
a.write_row('A15',t(['List','Networks','Wallets','SBTs held','Chain mints','Active wallets'],['Список','Сетей','Кошельков','Всего SBT','В цепочках','Активных']),head)
for i,k in enumerate([1,0],15):a.write_row(i,0,[t('Main','Основной') if k else t('Broader','Расширенный')]+over[k],v)
bar(a,19,t('The main list requires a chain of 5+ wallets. The broader list also includes chains of 3–4. These are leads for review. No common owner or automation has been established.','Основной список включает сети с цепочкой от 5 кошельков. Расширенный учитывает также цепочки из 3–4. Автоматизация и общий владелец не подтверждены.'),note,43)
bar(a,20,t('Open an evidence sheet','Перейти к данным'),sub)
for i in range(1,11):
 r=20+(i-1)//3;k=((i-1)%3)*2;a.merge_range(r,k,r,k+1,'',go);a.write_url(r,k,"internal:'"+names[i]+"'!A1",go,names[i])
bar(a,26,t('IDs match the HTML atlas. Use the Wallets sheet to find a TON address. Network IDs F01–F34 can include several original groups.','ID совпадают с картой HTML. Адрес TON можно найти на листе «Кошельки». В одну сеть F01–F34 могут входить несколько исходных групп.'),note,38)
b=setup(1,[28,15,14,21,21,21])
bar(b,2,t('Edit rates in yellow. Each payment row is a separate scenario. Figures in TON.','Ставки в жёлтых ячейках можно менять. Каждая строка выплат — отдельный сценарий. Суммы в TON.'),sub)
headers=t(['All','Excl. 13 networks','Excl. 34 networks'],['Все','Без 13 сетей','Без 34 сетей'])
b.merge_range('A4:C4',t('Eligible units','Кому и за что платим'),head);b.write_row('D4',headers,head)
for i,lab in enumerate(t(['Wallets','SBTs','Wallets with 50+ SBTs','SBTs on those wallets'],['Кошельков','Бейджей SBT','Кошельков с 50 и более SBT','SBT на этих кошельках']),4):
 b.merge_range(i,0,i,2,lab,note)
 for j in range(3):b.write(i,3+j,units3[j][i-4],num)
b.write_row('A10',t(['Scenario','Per','Rate'],['Сценарий','За что','Ставка'])+headers,head)
for i,idx in enumerate([6,5,8,7,7]):
 b.write(10+i,0,t('All wallets','Все кошельки') if i<2 else t('50 or more SBTs','От 50 SBT'),note)
 b.write(10+i,1,'SBT' if i in (0,2) else t('Wallet','Кошелёк'),v)
 b.write(10+i,2,float(rates3[i]),rate)
 for j,col in enumerate('DEF'):b.write_formula(i+10,j+3,f'=$C{i+11}*{col}{idx}',cash,float(payouts[j][i]))
bar(b,17,t('0.085 TON was sent in 137,559 of 137,560 matched mint requests before any refunds. 10 TON is the Junior Pilot payment size. 100 TON is illustrative.','В 137 559 из 137 560 сопоставленных запросов отправили 0,085 TON до возвратов. 10 TON — платёж Junior Pilot. 100 TON — пример повышенной ставки.'),note,44)
bar(b,18,t('The 13 networks include 173 wallets holding 181 badges. The 34 networks include 260 wallets holding 737 badges. Exclusions cover entire wallets.','В 13 сетях 173 кошелька со 181 SBT. В 34 сетях 260 кошельков с 737 SBT. При исключении убираем все бейджи кошелька.'),note,42)
table(2,t(['Network','List','Wallets','SBTs held','Chain mints','Longest chain','Active wallets','Groups','Shared senders','Collections','Wallet IDs'],['Сеть','Список','Кошельков','Всего SBT','SBT в цепочках','Длина цепочки','Активных','Группы','Общих отправителей','Коллекции','ID кошельков']),[17,22,14,15,16,18,17,18,19,68,80],([c['id'],tier(c),c['n'],c['sbt'],c['mint'],c['size'],c['active'],join(c['gs']),len(c['bridges']),join(c['collection']),join(c['ids'])] for c in nets))
def origins():
 for r in origin:
  x,y,u=r['initial'],r['latest'],r['up']
  yield [r['net'],r['group'],r['id'],stamp(r['request']),y['type'],y['v']/1e9,r['gap'],yn(r['instant']),y['src'],y['h'],x['src'],x['v']/1e9,stamp(x['at']),x['h'],u['src'] if u else '',u['v']/1e9 if u else '',u['h'] if u else '',len(r['extra']),r['tx']]
table(3,t(['Network','Group','Start ID','Request UTC','Last sender type','Last TON','Seconds to mint request','Both checks ≤1h','Last sender','Last credit tx','First sender','First TON','First credit UTC','First credit tx','Earlier sender to last wallet','Earlier TON','Earlier credit tx','Later credits before send','SBT request tx'],['Сеть','Группа','Стартовый ID','Запрос UTC','Отправитель или тип','Последнее, TON','Секунд до запроса','Оба признака за 1 ч','Последний отправитель','Хеш зачисления','Первый отправитель','Первое, TON','Первое зачисление UTC','Хеш первого зачисления','Кто ранее пополнял отправителя','Ранее, TON','Хеш предыдущего звена','Пополнений от запроса до отправки','Хеш запроса SBT']),[17,12,14,27,29,20,19,19,76,76,76,21,27,76,76,20,76,25,76],origins(),[5,11,15],[9,13,16,18])
table(4,t(['Network','Sender ID','Groups','Recipients','Payments','Sender address','Recipient IDs'],['Сеть','ID отправителя','Группы','Получателей','Переводов','Отправитель TON','ID получателей']),[17,18,21,18,18,76,80],([s['net'],s['id'],join(s['groups']),len(s['people']),sum(len(ss[s['a']][i]) for i in s['people']),s['a'],join(s['people'])] for s in sources))
def addresses(ids):
 for i in ids:
  a=rows[i-1];n,mode,other,mint=counts[a['wallet']];c=byid.get(i)
  yield [i,a['n'],c['id'] if c else '',tier(c) if c else '',bygroup(i) if i in members else '',labs[bucket(n)],n or None,t('Minimum','Не менее') if mode=='over' else t('Exact','Точно') if n else '—',other if mode!='over' and n else None,mint if mode!='over' and n else None,yn(a['only_collectibles']=='1'),a['wallet'],a['first_sbt_utc'],a['last_sbt_utc']]
for j,ids in [(5,[i for c in nets for i in c['ids']]),(6,range(1,78278))]:
 table(j,t(['Wallet ID','SBTs','Network','List','Original group','Transactions','Outgoing','Precision','Other txs','Mint requests','Mint only','TON address','First SBT UTC','Last SBT UTC'],['ID кошелька','SBT','Сеть','Список','Исходная группа','Транзакции','Исходящих','Точность','Прочих тр.','Запросов на выпуск','Только выпуск','Адрес TON','Первый SBT UTC','Последний SBT UTC']),[17,12,11,21,15,18,16,15,15,15,16,76,28,28],addresses(ids))
table(7,t(['Network','Group','Sender ID','Recipient ID','TON','Balance before','Balance after','Next was mint','Seconds','First mint UTC','Sent UTC','Second mint UTC','Collection A','Collection B','Transfer tx','Receipt tx','Request A','Request B'],['Сеть','Группа','ID от','ID кому','TON','Баланс до','Баланс после','Далее запрос','Секунд','Выпуск A UTC','Перевод UTC','Выпуск B UTC','Коллекция A','Коллекция B','Хеш перевода','Хеш зачисления','Запрос A','Запрос B']),[17,12,14,14,20,20,20,15,12,26,26,26,56,56,76,76,76,76],([bygrp[e['group']]['id'] if e['group'] in bygrp else '',e['group'],e['sender'],e['recipient'],e['amount']/1e9,e['pre']/1e9,e['post']/1e9,yn(e['next']),e['delay'],stamp(e['source_time']),stamp(e['at']),stamp(e['destination_time']),e['source_name'],e['destination_name'],e['tx'],e['rx'],e['source_tx'],e['destination_tx']] for e in links),[4,5,6],[14,15,16,17])
def credits():
 for c in nets:
  for i in c['ids']:
   for x in significant(raw[i]):
    a=x['src']
    yield [c['id'],bygroup(i),i,stamp(x['at']),x['v']/1e9,x['pre']/1e9,x['post']/1e9,yn(a in bridges and bygroup(i) in bridges[a]),index.get(a),typ(x),a,x['h']]
table(8,t(['Network','Group','Recipient ID','Credited UTC','TON','Before','After','Shared sender','Sender ID','Label or type','Sender address','Credit tx'],['Сеть','Группа','ID получателя','Зачислено UTC','TON','До','После','Общий источник','ID отправителя','Метка или тип','Отправитель','Хеш зачисления']),[17,12,17,26,22,22,22,17,16,38,76,76],credits(),[4,5,6],[11])
table(9,t(['TON','UTC','Recipient','Sender','Sending tx','Message'],['TON','Время UTC','Получатель','Отправитель','Хеш отправки','Сообщение']),[17,28,76,76,76,76],([10,r['utc_time'],r['wallet'],r['distributor'],r['sending_tx'],r['message_hash']] for r in paid),[],[4])
s=setup(10,[22,18,18,18,18,18])
for j,txt in enumerate(t([
'First and last credits are transfers of at least 0.085 TON before the starting wallet’s SBT request. A later credit is possible before the wallet sends funds onward. A last sender is not necessarily the original source.',
'Both checks mean the credit raised the balance to at least 0.085 TON and the next transaction requested a badge. In Funding the request must follow within one hour. The earlier sender field is a limited look one step back for ordinary wallets.',
'We merged groups when an ordinary wallet without a known service label credited at least two addresses in each before their mint requests. Active means over 1,000 outgoing transactions. Minimum denotes a lower bound.',
'Direct links use a one-hour window before and after a transfer. Histories were partial for 17,430 addresses during link discovery. The 260 network members were checked separately for earlier credits. See the HTML for each badge.',
'An SBT is not a fixed claim. Rates are illustrative. Billing and XP redemption records are not public. The pilot figures describe transfers sent, not a complete history of every incentive.'],
['Первое и последнее пополнения — поступления от 0,085 TON до запроса SBT стартового кошелька. До отправки денег дальше возможны и другие поступления. Последний отправитель не обязательно был исходным источником.',
'Оба признака означают, что перевод покрыл нехватку до 0,085 TON и следующей операцией стал запрос SBT. На листе «Источники» дополнительно ограничили паузу одним часом. Для обычных кошельков посмотрели ещё одно предыдущее звено, где оно доступно.',
'Объединены группы, в которых один обычный кошелёк без известной метки сервиса пополнял минимум два адреса в каждой до их запросов. Активный кошелёк совершил более 1 000 исходящих транзакций. «Не менее» означает нижнюю границу.',
'Проверяли переводы в пределах часа от выпусков с обеих сторон. Для поиска связей у 17 430 адресов история неполная. У 260 участников сетей отдельно проверили ранние поступления. Бейджи по каждому адресу есть в HTML.',
'Ставки приведены для сравнения. Публичного реестра начислений и погашений XP нет. В Junior Pilot учтены отправленные переводы. Другие программы могли проводить отдельные выплаты.']),3):bar(s,j,txt,note,55)
for j,(label_,url) in enumerate([('TON ETL','https://github.com/ton-studio/ton-etl/blob/main/datalake/README.md'),('TON Center','https://docs.ton.org/ecosystem/api/toncenter/v3/overview'),('TonAPI','https://tonapi.io/'),('Tonkeeper','https://github.com/tonkeeper/ton-assets/blob/main/accounts.json'),('XP',pilotURL),('Season 1',budgetURL),('Junior Pilot',postURL),('Pilot TON',funderURL)],9):
 s.write('A'+str(j),label_,sub);s.merge_range('B%d:F%d'%(j,j),'',go);s.write_url('B'+str(j),url,go,url)
bar(s,18,'@fiscalforever',sub)
w.close()
