import fs from 'node:fs/promises';
import { Workbook,SpreadsheetFile } from '@oai/artifact-tool';
const records=JSON.parse(await fs.readFile('records.json','utf8'));
const partial=process.argv.includes('--partial');
const wb=Workbook.create(), s=wb.worksheets.add('Сводка');
const ink='#132F47',blue='#0A578B',teal='#087966',light='#E7F2F8',navy='#173D5A';
const font={name:'Arial',size:10,color:ink};
const heading={fill:navy,font:{...font,bold:true,color:'#FFFFFF'},horizontalAlignment:'center',verticalAlignment:'center',rowHeight:23};
const col=(s,i,w)=>{s.getCell(0,i).format.columnWidthPx=w};
const text=(s,r,x)=>{s.getRange(r).values=[[x]]};
const sh=['До','После','Только сбор','Все адреса'].map(k=>wb.worksheets.add(k));
const fields=['Адрес TON','SBT','Группа','До','После','Другие транз.','Первый SBT','Последний SBT','Операция до','Операция после','Хеш выпуска SBT','Только сбор','Прочие вызовы'];
const width=[642,77,168,72,82,142,163,163,163,163,610,100,155];
const choices=[[0,1,8,6,4],[0,1,7,9,3],[0,1,2,12,6,7,10],[0,1,2,3,4,5,6,7]];
const subsets=[records.filter(v=>v[3]==='Да'),records.filter(v=>v[4]==='Да'),records.filter(v=>v[11]===1),records];
for(let i=0;i<sh.length;i++){
 const sheet=sh[i], source=subsets[i], cols=choices[i], n=source.length, nc=cols.length;
 sheet.showGridLines=false;
 if(i===2)sheet.tabColor=teal;
 let head=sheet.getRangeByIndexes(0,0,1,nc);
 head.values=[cols.map(k=>fields[k])];
 const table=sheet.tables.add('A1:'+String.fromCharCode(64+nc)+(n+1),true,['BeforeSBT','AfterSBT','CollectOnly','Registry'][i]);
 table.showFilterButton=true;
 table.style='TableStyleMedium2';
 for(let j=0;j<n;j+=4000){
   let data=source.slice(j,j+4000).map(r=>cols.map(k=>r[k]));
   sheet.getRangeByIndexes(j+1,0,data.length,nc).values=data;
 }
 head.format=heading;
 cols.forEach((k,j)=>{col(sheet,j,width[k]);if(k>=6&&k<=9)sheet.getRangeByIndexes(1,j,n,1).setNumberFormat('yyyy-mm-dd hh:mm:ss')});
 cols.forEach((k,j)=>{if(k!==0&&k!==10&&k!==2)sheet.getRangeByIndexes(1,j,n,1).format.horizontalAlignment='center'});
 sheet.freezePanes.freezeRows(1);
 console.log(i,n,Math.round(process.memoryUsage().rss/1e6));
}
s.showGridLines=false;s.tabColor=navy;
[314,115,118,125,137].forEach((w,i)=>col(s,i,w));
s.getRange('A1:E28').format={font,verticalAlignment:'center',rowHeight:20};
text(s,'A2','Активность владельцев SBT');
s.getRange('A2').format.font={...font,size:15,bold:true};
s.getRange('A2:E2').format.rowHeight=26;
s.getRange('A2:E2').format.borders={bottom:{style:'thin',color:blue}};
text(s,'A3','TON Society и TON ID. История по 11.12.2026 включительно, время UTC.');
s.getRange('A3').format.font={...font,italic:true};
const end=records.length+1,rg=c=>"'Все адреса'!$"+c+"$2:$"+c+'$'+end;
const g=rg('C'), b=rg('B');
s.getRange('A5:E5').values=[['Выборка','Адреса','Доля всех','Из них 50+ SBT','С одним SBT']];
s.getRange('A5:E5').format=heading;
const rows=[['Все адреса',null,null],['До первого SBT','D','Да'],['После последнего SBT','E','Да'],['Только сбор SBT или NFT','C','Только SBT','SBT и другие NFT'],['До и после','C','До и после'],['Только до','C','Только до'],['Только после','C','Только после'],['Только в период сбора','C','В период сбора'],['Только SBT','C','Только SBT'],['SBT и другие NFT','C','SBT и другие NFT'],['Остальные адреса',null,null],['Одна или две другие транзакции','F','1','2']];
function formula(rec,extra) {
 if(!rec[1])return '=COUNTIFS('+b+',"'+(extra||'>=1')+'")';
 return '='+rec.slice(2).map(val=>'COUNTIFS('+rg(rec[1])+',"'+val+'"'+(extra?','+b+',"'+extra+'"':'')+')').join('+');
}
const at=[6,7,8,9,12,13,14,15,16,17,18,20];
for(let i=0;i<rows.length;i++){
 const j=at[i],rec=rows[i];text(s,'A'+j,rec[0]);
 const fx=(c,extra)=>j===18?'='+c+'6-SUM('+c+'12:'+c+'17)':formula(rec,extra);
 s.getRange('B'+j+':E'+j).formulas=[[fx('B',''),'=B'+j+'/$B$6',fx('D','>=50'),fx('E','=1')]];
}
s.getRange('A11:E11').values=[['Без пересечений','Адреса','Доля всех','Из них 50+ SBT','С одним SBT']];
s.getRange('A11:E11').format=heading;
for(let j of [6,9,20]){s.getRange('A'+j+':E'+j).format.fill=j===9?'#DAF3EC':light;s.getRange('A'+j+':E'+j).format.font={...font,bold:true};}
for(const [a,b] of [[6,9],[12,18],[20,20]]){
 s.getRange('B'+a+':E'+b).setNumberFormat('#,##0');
 s.getRange('C'+a+':C'+b).setNumberFormat('0.00%');
}
const notes=[
 'Адреса в выборках «До» и «После» могут совпадать. В разделе «Без пересечений» каждый адрес учтён один раз.',
 'Другие операции включают исходящие переводы и вызовы контрактов, кроме выпусков по коду 0x013a3ca6.',
 'Входящие сообщения, автоматические возвраты и переводы себе не учитывались.',
 'В реестре «3+» означает как минимум три другие транзакции. Н/Д означает, что нет истории кошелька.',
 '«Прочие вызовы» в группе сбора учитывают вызовы без отправки средств, кроме активации кошелька.' ,
 'Источники данных — TON ETL на AWS, TON Center v3 и TonAPI. Подробная методика приведена в PDF.',
 '@fiscalforever'];
notes.forEach((v,i)=>text(s,'A'+(22+i),v));
s.getRange('A28').format.font={...font,bold:true,color:blue};
wb.recalculate();
const check=await wb.inspect({kind:'region',sheetId:'Сводка',range:'A5:E9',maxChars:550});console.log(check.ndjson);
const errs=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:8},maxChars:280});console.log(errs.ndjson);
for(const [i,w] of [s,...sh].entries()){
 const im=await wb.render({sheetName:w.name,range:['A1:E28','A1:E5','A1:E5','A1:G5','A1:H5'][i],scale:1,format:'png'});
 await fs.writeFile('check'+i+'.png',new Uint8Array(await im.arrayBuffer()));
}
const file=await SpreadsheetFile.exportXlsx(wb);
await file.save(partial?'draft.xlsx':'../results/TON-SBT-wallets.xlsx');
