from review_data import *
from datetime import datetime
import xlsxwriter as xl,sys
from xlsxwriter.utility import xl_col_to_name as col
lang=sys.argv[1];t=pick(lang)
w=xl.Workbook(P/f'TON-SBT-Review-{lang}.xlsx',{'strings_to_urls':False})
w.set_properties({'author':'@fiscalforever','title':t('TON | SBT rewards and activity','TON | Выплаты и активность владельцев SBT')})
ink='#10161F';sea='#006DA9';pale='#E6F6FF';gray='#F1F5F9';muted='#415972';gold='#926026'
def fmt(**k):return w.add_format(dict(font_name='Google Sans',font_size=11,font_color=ink,valign='vcenter')|k)
title=fmt(bg_color=ink,font_color='white',bold=True,font_size=18,indent=1)
lead=fmt(bg_color=ink,font_color='#C8DDE5',indent=2)
h=fmt(bold=True,bg_color=ink,font_color='white',align='center',text_wrap=True)
sub=fmt(bold=True,bg_color=gray,indent=1,text_wrap=True)
note=fmt(font_color=muted,indent=1,text_wrap=True)
big=fmt(bold=True,bg_color=pale,font_color=sea,indent=1,text_wrap=True)
link=fmt(font_color=sea,bold=True,underline=1,indent=1)
c=fmt(align='center');a=fmt(font_name='Consolas',font_size=10)
dt=fmt(align='center',num_format='dd mmm yyyy hh:mm:ss')
num=[fmt(num_format='#,##0',align='center',bg_color=bg,bold=i==1) for i,bg in enumerate(['#FFFFFF',pale,gray])]
labels=t(['Before & after','Before only','After only','During only','Mint only','Unresolved'],['До и после','Только до','Только после','Только в периоде','Только выпуск','Неясно'])
sheets=t(['Overview','How to read','Register','Before','After','Mint only','Low activity','Unresolved','Mint evidence'],['Сводка','Как читать','Реестр','До','После','Только выпуск','Мало операций','Неясно','Запросы'])
fin=w.add_worksheet(t('Finance','Финансы'))
def brand(sh):
 sh.insert_image('A1',str(Path(__file__).with_name('ton-logo.png')),{'x_scale':.13,'y_scale':.13,'x_offset':12,'y_offset':10,'description':'TON','url':'https://ton.org/'})
s,g,reg,bef,aft,mint,low,exc,proof=[w.add_worksheet(x) for x in sheets]
for sh in [s,g]:
 sh.hide_gridlines(2);sh.set_zoom(90);sh.set_column(0,0,21);sh.set_column(1,7,16);sh.set_default_row(23);sh.set_landscape();sh.fit_to_pages(1,1);sh.set_tab_color(sea)
def bar(sh,i,txt,style,height=23):
 sh.set_row(i-1,height)
 if i==1:
  sh.write_blank('A1',None,title);sh.merge_range('B1:H1',txt,style);brand(sh)
 else:sh.merge_range('A%d:H%d'%(i,i),txt,style)
def jump(sh,i,j,target,text):
 sh.write_url(i-1,j,"internal:'"+target.get_name()+"'!A1",link,text)
bar(s,1,t('TON   /   Activity of SBT holders','TON   /   Активность владельцев SBT'),title,38)
bar(s,2,t('TON Society and TON ID     •     226,432 badges     •     78,277 distinct addresses     •     Through 11 Dec 2026 UTC','TON Society и TON ID     •     226 432 бейджа     •     78 277 адресов     •     По 11 декабря 2026 г. включительно, UTC'),lead)
bar(s,4,t('01    Each address appears once. The six activity columns add up to the row total.','01    Каждый адрес учтён один раз. Сумма шести групп равна итогу строки.'),sub)
s.set_row(4,35);s.write_row(4,0,[t('SBTs per address','SBT на адрес')]+labels+[t('Addresses','Адресов')],h)
for i,vals in enumerate(counts+[total]):
 j=i+6;style=1 if j==12 else 2 if j%2==0 else 0
 s.write(j-1,0,bands[i] if i<6 else t('All addresses','Все адреса'),num[style])
 for k,v in enumerate(vals):
  l=col(k+1)
  fx=f'=SUM({l}6:{l}11)' if i==6 else f"""=COUNTIFS('{sheets[2]}'!$C$3:$C$78279,$A{j},'{sheets[2]}'!$D$3:$D$78279,{l}$5)"""
  s.write_formula(j-1,k+1,fx,num[style],v)
 s.write_formula(f'H{j}',f'=SUM(B{j}:G{j})',num[style],sum(vals))
bar(s,13,t('Before and after refer to other outgoing activity relative to the first and last observed SBT. See the next sheet for definitions.','«До» и «после» относятся к другим исходящим операциям до первого и после последнего SBT. Определения на соседнем листе.'),note,31)
bar(s,15,t('02    Worked example   /   Addresses with exactly one SBT','02    Пример   /   Адреса с ровно одним SBT'),sub)
for j,lab,fx,v,txt in [
 (16,t('Active before','Была активность до'),'=B6+C6',49921,t('First two groups. At least one other outgoing transaction before the badge.','«До и после» + «Только до». Хотя бы одна другая исходящая операция раньше бейджа.')),
 (17,t('Active after','Была активность после'),'=B6+D6',40168,t('First and third groups. At least one other outgoing transaction after the badge.','«До и после» + «Только после». Хотя бы одна другая исходящая операция позже бейджа.')),
 (18,t('In both groups','В обеих группах'),'=B6',39254,t('These addresses appear in both lines above. Subtract them once to avoid double counting.','Эти адреса входят в обе строки выше. Вычтите их один раз, чтобы исключить повторный счёт.')),
 (19,t('Distinct addresses','Всего адресов'),'=C16+C17-C18+E6+F6+G6',51185,t('Add the 345 mint-only and 5 unresolved addresses to the 50,835 with other activity.','К 50 835 адресам с другими действиями добавляем 345 с запросами на выпуск и 5 неясных.'))]:
 s.merge_range(f'A{j}:B{j}',lab,big if j==19 else sub);s.write_formula('C'+str(j),fx,num[int(j==19)],v);s.merge_range(f'D{j}:H{j}',txt,note);s.set_row(j-1,34)
bar(s,21,t('03    Address lists   /   Select a link to open the matching worksheet','03    Списки адресов   /   Перейдите по ссылке на нужный лист'),sub)
for j,indexes in [(22,[1,2,3,4]),(23,[5,6,7,8])]:
 for k,idx in enumerate(indexes):
  s.merge_range(j-1,k*2,j-1,k*2+1,'',link);jump(s,j,2*k,w.worksheets()[idx+1],sheets[idx])
bar(s,25,t('Of 442 addresses with 50 or more badges, 438 had other activity both before and after collection. All 442 had other activity.','Из 442 адресов с 50 и более SBT у 438 были другие операции и до, и после сбора. Другие операции были у всех 442.'),big,28)
bar(s,27,t('04    All addresses   /   These two groups overlap','04    Все адреса   /   В этих двух группах есть общие адреса'),sub)
for j,lab,fx,v,txt in [
(28,t('Before first SBT','До первого SBT'),'=B12+C12',76371,t('Other activity before the first SBT, including addresses also active after the last SBT.','Другие операции до первого SBT, включая адреса с активностью после последнего SBT.')),
(29,t('After last SBT','После последнего SBT'),'=B12+D12',64526,t('Other activity after the last SBT, including addresses also active before the first SBT.','Другие операции после последнего SBT, включая адреса с активностью до первого SBT.')),
(30,t('In both groups','В обеих группах'),'=B12',63021,t('These addresses already appear in both counts above.','Эти адреса уже учтены в каждой из двух строк выше.'))]:
 s.merge_range(f'A{j}:B{j}',lab,sub);s.write_formula('C'+str(j),fx,num[1],v);s.merge_range(f'D{j}:H{j}',txt,note);s.set_row(j-1,34)
bar(s,32,'@fiscalforever',note)
s.set_row(24,38)
s.set_portrait();s.set_paper(9);s.fit_to_pages(1,1)
bar(g,1,t('How to read the register','Как читать реестр'),title,38)
bar(g,2,t('Times are in UTC. An address is the unit of analysis. One person may control multiple addresses.','Время указано в UTC. Единица анализа — адрес. У одного человека может быть несколько адресов.'),lead)
guide=[
(t('Real example','Пример из реестра'),t('ID 27146 sent TON on 4 Sep 2025, received its only SBT on 4 Oct and sent TON again on 5 Oct. It counts once in Before & after.','Адрес 27146 отправил TON 4 сентября 2025 г., получил единственный SBT 4 октября и снова отправил TON 5 октября. Он один раз учтён в группе «До и после».')),
(t('Other activity','Другие операции'),t('Outgoing transfers or contract calls. We exclude incoming messages, automatic bounces, self-transfers and mint requests with opcode 0x013a3ca6. NFT transfers count as other activity.','Исходящие переводы и вызовы контрактов. Исключены входящие сообщения, автоматические возвраты, переводы себе и запросы на выпуск с кодом 0x013a3ca6. Переводы NFT учитываются.')),
(labels[0],t('Other outgoing activity before the first SBT and after the last SBT. The Before and After sheets overlap.','Другие исходящие операции до первого и после последнего SBT. Списки «До» и «После» пересекаются.')),
(labels[1]+' / '+labels[2],t('Other activity on only one side of the collection period. These addresses may also have activity during the period.','Другие операции только с одной стороны периода сбора. В самом периоде сбора тоже могли быть операции.')),
(labels[3],t('Other activity occurred only between the first and last badges, including transactions in the same second as either badge.','Другие операции были только в период сбора. Сюда относятся и действия в ту же секунду, что и первый или последний SBT.')),
(labels[4],t('All qualifying messages were mint requests to verified collections. A request does not guarantee a successful mint. The extra calls column excludes wallet activation.','Все учтённые сообщения были запросами на выпуск в подтверждённых коллекциях. Запрос не гарантирует успешный выпуск. В прочих вызовах активация кошелька исключена.')),
(labels[5],t('Six addresses interacted with unconfirmed contracts. One had no available history. No mint-only label was assigned.','У шести адресов не подтверждено назначение контрактов. Для одного нет истории. Эти адреса исключены из группы «Только выпуск».')),
(sheets[6],t('Exactly one or two other transactions. This is a subset of the four timing groups. The label 3+ means at least three other transactions.','Ровно одна или две другие транзакции. Эти адреса уже входят в первые четыре группы. Значение 3+ означает минимум три другие транзакции.')),
(t('Coverage','Охват'),t('Full means all available outgoing messages were reviewed. For active addresses we could stop after establishing the timing groups. Blank evidence fields indicate no recorded example.','Полная проверка охватывает все доступные исходящие сообщения. Для активных адресов поиск мог завершиться после установления группы. Пустое поле означает, что пример не записан.')),
(t('Evidence','Подтверждения'),t('Use the ID to match an address across sheets. Mint evidence lists messages for 383 mint-only and six unresolved addresses. 1 TON equals 1 billion nanoton.','ID связывает записи разных листов. На листе «Запросы» есть сообщения 383 адресов только с выпуском и шести спорных адресов. 1 TON равен 1 млрд нанотон.')),
(t('Limits','Ограничения'),t('TON ETL, TON Center and TonAPI cover visible on-chain activity. Compressed badges without separate contracts are excluded. No conclusion on identity or farming follows from these categories alone.','Использованы TON ETL, TON Center и TonAPI. Сжатые бейджи без отдельного контракта исключены. Эти данные не позволяют установить личность владельца или доказать фарминг.'))]
for j,(key,txt) in enumerate(guide,4):
 g.set_row(j-1,42);g.merge_range(f'A{j}:B{j}',key,sub);g.merge_range(f'C{j}:H{j}',txt,note)
jump(g,16,0,s,sheets[0]);g.write_url('C16',"internal:'"+sheets[2]+"'!A27148",link,'ID 27146')

yn={'1':t('Yes','Да'),'0':t('No','Нет'),'':'—'}
def date(s):return datetime.fromisoformat(s) if s else None
def basic(r):return [r['id'],r['n']]
def table(sh,heads,widths,data,name):
 sh.hide_gridlines(2);sh.set_zoom(85);sh.freeze_panes(2,1);sh.set_row(0,38);sh.set_row(1,29);sh.set_tab_color(ink if sh!=mint else sea)
 assert len(heads)==len(widths)
 widths[0]=max(17,widths[0]);sh.write_blank('A1',None,title)
 sh.merge_range(0,1,0,len(heads)-1,sh.get_name()+'     /     '+t('Independent review','Независимый обзор')+'     /     @fiscalforever',lead);brand(sh)
 for i,k in enumerate(widths):sh.set_column(i,i,k,a if k>=70 else dt if k==27 else c)
 for i,vals in enumerate(data,1):
  assert len(vals)==len(heads)
  sh.write_row(i+1,0,vals)
 sh.add_table(1,0,i+1,len(heads)-1,{'name':name,'style':None,'columns':[{'header':z,'header_format':h} for z in heads]})
 sh.conditional_format(2,0,i+1,len(heads)-1,{'type':'formula','criteria':'=MOD(ROW(),2)=0','format':fmt(bg_color='#EFF8FF')})
 print(name,i,flush=True)
base=['ID','SBT'];wa=t('TON address','Адрес TON');first=t('First SBT (UTC)','Первый SBT (UTC)');last=t('Last SBT (UTC)','Последний SBT (UTC)');grp=t('Activity group','Группа');other=t('Other txs','Прочих тр.');bh=t('Before','До');ah=t('After','После')
def regrows():
 for r in rows:
  yield basic(r)+[bands[r['b']],labels[r['c']],yn[r['before']],yn[r['after']],r['other_tx_band'] or '—',date(r['first_sbt_utc']),date(r['last_sbt_utc']),r['wallet'],t('No history','Нет истории') if r['group']=='unverified_address' else t('Full','Полная') if r['coverage']=='full' else t('By period','По периодам'),int(r['days_since_last']),r['between_tx_if_only']]
table(reg,base+[t('SBT band','Диапазон'),grp,bh,ah,other,first,last,wa,t('Coverage','Проверка'),t('Days since last SBT','Дней с последнего SBT'),t('Example hash for during-only addresses','Хеш операции только в периоде')],[11,10,16,24,12,12,16,27,27,76,21,27,76],regrows(),'Registry')
for sh,name,field,key,oth,header in [(bef,'BeforeSBT','before','first','after',first),(aft,'AfterSBT','after','last','before',last)]:
 table(sh,base+[grp,header,t('Other activity (UTC)','Другая операция (UTC)'),ah if sh==bef else bh,wa,t('Example transaction hash','Хеш примера операции')],[11,10,24,27,27,12,76,76],(basic(r)+[labels[r['c']],date(r[key+'_sbt_utc']),date(r['example_'+field+'_utc']),yn[r[oth]],r['wallet'],r[field+'_tx']] for r in rows if r[field]=='1'),name)
table(mint,base+t(['Requests','Multiple SBTs','Extra calls','TonAPI match'],['Запросы','Более 1 SBT','Прочие вызовы','Сверка TonAPI'])+[first,last,wa,t('Mint request hash','Хеш запроса')],[11,10,24,20,20,19,27,27,76,76],(basic(r)+[t('SBT only','Только SBT') if r['only_sbt']=='1' else t('SBT and other NFTs','SBT и другие NFT'),yn[str(int(r['n']>1))],int(r['extra_calls_excl_activation']),yn[r['tonapi_crosscheck']],date(r['first_sbt_utc']),date(r['last_sbt_utc']),r['wallet'],r['matching_mint_tx']] for r in rows if r['c']==4),'MintOnly')
table(low,base+[grp,other,first,last,wa],[11,10,24,16,27,27,76],(basic(r)+[labels[r['c']],int(r['other_tx_band']),date(r['first_sbt_utc']),date(r['last_sbt_utc']),r['wallet']] for r in rows if r['other_tx_band'] in ('1','2')),'LowActivity')
table(exc,base+[t('Reason','Причина'),first,last,wa],[11,10,33,27,27,76],(basic(r)+[t('No available history','Нет доступной истории') if r['group']=='unverified_address' else t('Unconfirmed contract type','Тип контракта неясен'),date(r['first_sbt_utc']),date(r['last_sbt_utc']),r['wallet']] for r in rows if r['c']==5),'Exceptions')
idx={r['wallet']:r for r in rows}
table(proof,['ID',grp,t('Time (UTC)','Время (UTC)'),t('Value (nanoton)','Сумма (нанотон)'),t('Opcode','Код'),wa]+t(['Destination','Transaction hash','Message hash'],['Получатель','Хеш транзакции','Хеш сообщения']),[11,24,27,22,18,76,76,76,76],([idx[r['wallet']]['id'],labels[idx[r['wallet']]['c']],date(r['time_utc']),int(r['nanoton']),r['opcode'],r['wallet'],r['destination'],r['transaction'],r['message']] for r in read('mint_evidence')),'MintEvidence')
from finance_sheets import add_finance
add_finance(w,s,g,t,fmt,bar,sub,note,big,link,lead,title,table,jump,h,fin,dt)
jump(s,33,0,fin,fin.get_name())
w.close()
