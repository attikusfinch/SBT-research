from financial_data import *
from zipfile import ZipFile
import xml.etree.ElementTree as ET
ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
for lang in ['EN','RU']:
 with ZipFile(P/f'TON-SBT-Review-{lang}.xlsx') as z:
  assert z.testzip() is None
  ss=[''.join(si.itertext()) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(ns+'si')]
  def val(cell):
   v=cell.findtext(ns+'v')
   return ss[int(v)] if cell.get('t')=='s' else v
  cells={c.get('r'):c for c in ET.fromstring(z.read('xl/worksheets/sheet2.xml')).iter(ns+'c')}
  for j,row in enumerate(counts+[total],6):
   for k,x in zip('BCDEFGH',row+[sum(row)]):
    cell=cells[k+str(j)]
    assert cell.find(ns+'f') is not None and int(val(cell))==x
  assert [int(val(cells['C'+str(j)])) for j in range(16,20)]==[49921,40168,39254,51185]
  labels=[val(cells[k+'5']) for k in 'BCDEFG']
  for n,sel,pos in [(3,lambda r:True,9),(4,lambda r:r['before']=='1',6),(5,lambda r:r['after']=='1',6),(6,lambda r:r['c']==4,8),(7,lambda r:r['other_tx_band'] in ('1','2'),6),(8,lambda r:r['c']==5,5),(9,None,5)]:
   exp=[r for r in rows if sel(r)] if sel else read('mint_evidence')
   i=0
   with z.open('xl/worksheets/sheet%d.xml'%(n+1)) as f:
    for _,el in ET.iterparse(f,events=['end']):
     if el.tag!=ns+'row' or el.get('r') in ('1','2'):continue
     cells=el.findall(ns+'c')
     r=exp[i];assert val(cells[pos])==r['wallet']
     if n!=9: assert int(val(cells[0]))==r['id'] and int(val(cells[1]))==r['n']
     if n==3:assert val(cells[2])==bands[r['b']] and val(cells[3])==labels[r['c']]
     if n==9:assert val(cells[7])==r['transaction']
     i+=1;el.clear()
   assert i==len(exp);print(lang,n,i)
   tbl=ET.fromstring(z.read('xl/tables/table%d.xml'%(n-2)))
   assert tbl.find(ns+'autoFilter').get('ref')==tbl.get('ref')


  assert len([n for n in z.namelist() if n.startswith('xl/drawings/drawing') and n.endswith('.xml')])==14
  assert b'Google Sans' in z.read('xl/styles.xml')
  finance={c.get('r'):c for c in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter(ns+'c')}
  for i,v in enumerate(amount,9):
   assert Decimal(val(finance['G'+str(i)]))==v and int(val(finance['E'+str(i)]))==units[i-9]
   assert finance['G'+str(i)].find(ns+'f') is not None
  assert [int(val(finance['H'+str(j)])) for j in range(18,23)]==[16190,1230,17420,16222,32]
  for n,expected,pos,field in [(11,paid,9,'message_hash'),(12,pilot,6,'wallet'),(13,samples,4,'root_tx')]:
   entries=ET.fromstring(z.read(f'xl/worksheets/sheet{n}.xml')).find(ns+'sheetData').findall(ns+'row')[2:]
   assert len(entries)==len(expected)
   for row,r in zip(entries,expected):
    fields={c.get('r')[0]:val(c) for c in row.findall(ns+'c')}
    assert fields[chr(65+pos)]==r[field]
    if n==11:assert int(fields['A'])==int(r['utc_time'][8:10]) and int(fields['B'])==10
    if n==12:assert int(fields['D'])==int(r['sent_ton'])
  print('Validated',lang,'14 sheets, rates, pilot and evidence')
