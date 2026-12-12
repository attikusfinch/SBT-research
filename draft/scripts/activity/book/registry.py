from pathlib import Path
import xlsxwriter as xl,json,csv
from datetime import datetime
p=Path(__file__).resolve().parent.parent/'results'
stats=json.loads((p/'summary.json').read_bytes())
w=xl.Workbook(p/'TON-SBT-wallets.xlsx',{'strings_to_urls':False})
w.set_properties({'author':'@fiscalforever','title':'Активность владельцев SBT в сети TON'})
s=w.add_worksheet('Сводка')
s.hide_gridlines(2);s.set_column(0,0,43);s.set_column(1,4,18);s.set_default_row(21)
def fmt(**kw):return w.add_format(dict(font_name='Calibri',font_size=11,font_color='#15354C',valign='vcenter')|kw)
head=fmt(bg_color='#173E5C',bold=True,font_color='white',align='center')
sub=fmt(font_color='#086964',bold=True,bg_color='#E1F5EF')
note=fmt(font_size=10,font_color='#39566C')
s.merge_range('A1:E2','Активность владельцев SBT в сети TON',fmt(font_size=19,bold=True,font_color='#173E5C'))
s.merge_range('A3:E3','TON Society и TON ID    /    226 432 бейджа    /    данные по 11 декабря 2026 года включительно, UTC',note)
for j,t in [(5,'Три выборки с пересечением'),(11,'Без пересечений')]:
 s.write_row(j-1,0,[t,'Адреса','Доля всех','Из них 50+ SBT','С одним SBT'],head)
metrics=[
(6,'Все адреса','total','B',['>=1']),(7,'До первого SBT','before','D',['Да']),(8,'После последнего SBT','after','E',['Да']),(9,'Только сбор SBT или NFT','only_collectibles','C',['Только SBT','SBT и другие NFT']),
(12,'До и после','before_and_after','C',['До и после']),(13,'Только до','before_only','C',['Только до']),(14,'Только после','after_only','C',['Только после']),(15,'Только в период сбора','between_only','C',['В период сбора']),(16,'Только выпуск SBT','only_sbt','C',['Только SBT']),(17,'Выпуск SBT и других NFT','sbt_and_nft','C',['SBT и другие NFT']),(18,'Недостаточно данных','other_review','C',['Нет истории','Тип неясен']),(20,'Одна или две другие транзакции','low','F',['1','2'])]
def rg(col):return f"'Все адреса'!${col}$2:${col}$78278"
for j,label,k,col,opts in metrics:
 bg='#DCF3ED' if j==9 else '#EAF3FB' if j in (6,20) else '#FFFFFF'
 f={'bg_color':bg,'bold':j in (6,9,20)}
 s.write('A'+str(j),label,fmt(**f))
 for x,base,cond in [('B','1',''),('D','50','>=50'),('E','single','=1')]:
  st=stats[base];v=st[k] if k!='low' else sum(st['other_tx_counts'].get(str(i),0) for i in (1,2))
  suffix=','+rg('B')+',"'+cond+'"' if cond else ''
  fx='='+'+'.join('COUNTIFS('+rg(col)+',"'+o+'"'+suffix+')' for o in opts)
  s.write_formula(x+str(j),fx,fmt(num_format='#,##0',**f),v)
  if x=='B':s.write_formula('C'+str(j),'=B'+str(j)+'/$B$6',fmt(num_format='0.00%',**f),v/78277)
for i,t in enumerate([
 'В выборках «До» и «После» совпадают 63 021 адрес. В таблице без пересечений каждый адрес учтён один раз.',
 '«Только до» и «Только после» допускают другие операции в период сбора. Время указано в UTC.',
 'Считали исходящие переводы и вызовы, кроме запросов на выпуск с кодом 0x013a3ca6, возвратов и переводов себе.',
 'В группе «Только сбор» 38 адресов с несколькими SBT. «Прочие вызовы» исключают активацию кошелька.',
 '«3+» означает минимум три другие транзакции. «Н/Д» означает отсутствие истории. Детали приведены в PDF.',
 'Источники — TON ETL, TON Center и TonAPI. Признаки активности сами по себе не доказывают фарминг.',
 '@fiscalforever'],22):s.merge_range(f'A{i}:E{i}',t,sub if i==28 else note)
s.set_landscape();s.fit_to_pages(1,1);s.print_area('A1:E28')
date=fmt(num_format='yyyy-mm-dd hh:mm:ss',align='center')
addr=fmt(font_name='Consolas',font_size=10)
center=fmt(align='center')
labels={'both':'До и после','before_only':'Только до','after_only':'Только после','between_only':'В период сбора','sbt_mints_only':'Только SBT','sbt_and_nft_mints':'SBT и другие NFT','unverified_address':'Нет истории','mint_unverified':'Тип неясен'}
fields=['Адрес TON','SBT','Группа','До','После','Другие транз.','Первый SBT','Последний SBT','Пример до','Пример после','Хеш запроса на выпуск','Прочие вызовы','Несколько SBT','Хеш операции до','Хеш операции после','Мало операций','Проверка истории','Дней после SBT']
widths=[76,9,24,10,10,18,23,23,23,23,74,19,19,74,74,20,23,20]
yn={'1':'Да','0':'Нет','':'Н/Д'}
def dt(v):return datetime.fromisoformat(v) if v else None
for title,filename,name,cols in [
 ('До','01_before','BeforeSBT',[0,1,8,6,4,13]),('После','02_after','AfterSBT',[0,1,7,9,3,14]),
 ('Только сбор','03_collectibles_only','CollectOnly',[0,1,2,12,11,6,7,10]),
 ('Все адреса','all_wallets','Registry',[0,1,2,3,4,5,15,6,7,16,17])]:
 sh=w.add_worksheet(title);sh.hide_gridlines(2);sh.set_zoom(85);sh.freeze_panes(1,0);sh.set_row(0,25)
 sh.set_tab_color('#08796C' if name=='CollectOnly' else '#156797')
 for j,k in enumerate(cols):
  sh.set_column(j,j,widths[k],addr if k in (0,10,13,14) else date if k in range(6,10) else center)
 with (p/(filename+'.csv')).open(encoding='utf-8-sig') as f:
  for i,r in enumerate(csv.DictReader(f),1):
   band=r['other_tx_band'];n=int(r['sbt'])
   row=[r['wallet'],n,labels[r['group']],yn[r['before']],yn[r['after']],int(band) if band.isdigit() else band or 'Н/Д',dt(r['first_sbt_utc']),dt(r['last_sbt_utc']),dt(r['example_before_utc']),dt(r['example_after_utc']),r['matching_mint_tx'],int(r['extra_calls_excl_activation'] or 0),'Да' if n>1 else 'Нет',r['before_tx'],r['after_tx'],'Да' if band in ('1','2') else 'Нет' if band else 'Н/Д','Нет истории' if not band else 'Полная' if r['coverage']=='full' else 'По периодам',int(r['days_since_last'])]
   sh.write_row(i,0,[row[k] for k in cols])
 sh.add_table(0,0,i,len(cols)-1,{'name':name,'style':'Table Style Medium 4' if name=='CollectOnly' else 'Table Style Medium 2','columns':[{'header':fields[k]} for k in cols]})
 print(title,i,flush=True)
w.close()
