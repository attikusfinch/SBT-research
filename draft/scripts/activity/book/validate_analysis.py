from report_data import *
from zipfile import ZipFile
import xml.etree.ElementTree as ET
ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
for lang in (['RU'] if preview else ['EN','RU']):
 with ZipFile(output/f'TON-SBT-Analysis-{lang}.xlsx') as z:
  assert z.testzip() is None
  ss=[''.join(si.itertext()) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(ns+'si')]
  def val(cell):
   v=cell.findtext(ns+'v')
   return ss[int(v)] if cell.get('t')=='s' else v
  cells={c.get('r'):c for c in ET.fromstring(z.read('xl/worksheets/sheet6.xml')).iter(ns+'c')}
  for j,row in enumerate(counts+[total],6):
   for k,x in zip('BCDEFGH',row+[sum(row)]):
    cell=cells[k+str(j)]
    assert cell.find(ns+'f') is not None and int(val(cell))==x
  assert [int(val(cells['C'+str(j)])) for j in range(16,20)]==[49921,40168,39254,51185]
  labels=[val(cells[k+'5']) for k in 'BCDEFG']
  for n,sel,pos in [(3,lambda r:True,9),(4,lambda r:r['before']=='1',6),(5,lambda r:r['after']=='1',6),(6,lambda r:r['c']==4,8),(7,lambda r:r['other_tx_band'] in ('1','2'),6),(8,lambda r:r['c']==5,5),(9,None,5)]:
   exp=[r for r in rows if sel(r)] if sel else read('mint_evidence')
   i=0
   with z.open('xl/worksheets/sheet%d.xml'%(n+5)) as f:
    for _,el in ET.iterparse(f,events=['end']):
     if el.tag!=ns+'row' or el.get('r') in ('1','2'):continue
     cells=el.findall(ns+'c')
     r=exp[i];assert val(cells[pos])==r['wallet']
     if n!=9: assert int(val(cells[0]))==r['id'] and int(val(cells[1]))==r['n']
     if n==3:assert val(cells[2])==bands[r['b']] and val(cells[3])==labels[r['c']]
     if n==9:assert val(cells[7])==r['transaction']
     i+=1;el.clear()
   assert i==len(exp);print(lang,n,i)
   tbl=ET.fromstring(z.read('xl/tables/table%d.xml'%(n+1)))
   assert tbl.find(ns+'autoFilter').get('ref')==tbl.get('ref')


  assert len([n for n in z.namelist() if n.startswith('xl/drawings/drawing') and n.endswith('.xml')])==18
  assert b'Google Sans' in z.read('xl/styles.xml')
  finance={c.get('r'):c for c in ET.fromstring(z.read('xl/worksheets/sheet5.xml')).iter(ns+'c')}
  for j,i in enumerate([9,15,16,10,17,18]):
   v=amount[j]
   assert Decimal(val(finance['G'+str(i)]))==v and int(val(finance['E'+str(i)]))==units[j]
   assert finance['G'+str(i)].find(ns+'f') is not None
  assert [int(val(finance['H'+str(j)])) for j in range(24,29)]==[16190,1230,17420,16222,32]
  for n,expected,pos,field in [(11,paid,9,'message_hash'),(12,pilot,6,'wallet'),(13,samples,4,'root_tx')]:
   entries=ET.fromstring(z.read(f'xl/worksheets/sheet{n+4}.xml')).find(ns+'sheetData').findall(ns+'row')[2:]
   assert len(entries)==len(expected)
   for row,r in zip(entries,expected):
    fields={c.get('r')[0]:val(c) for c in row.findall(ns+'c')}
    assert fields[chr(65+pos)]==r[field]
    if n==11:assert int(fields['A'])==int(r['utc_time'][8:10]) and int(fields['B'])==10
    if n==12:assert int(fields['D'])==int(r['sent_ton'])
  print('Validated',lang,'18 sheets, rates, pilot and evidence')

  assert 'A1744,22,' in finance['H24'].findtext(ns+'f') and 'A1744,28,' in finance['H25'].findtext(ns+'f')
  for j,expected in enumerate([netgroups,netlinks],3):
   els=ET.fromstring(z.read(f'xl/worksheets/sheet{j}.xml')).find(ns+'sheetData').findall(ns+'row')[2:]
   assert len(els)==len(expected)
   for row,rec in zip(els,expected):
    vs={c.get('r')[0]:val(c) for c in row.findall(ns+'c')}
    if j==3:assert int(vs['A'])==rec['id'] and int(vs['B'])==rec['n'] and int(vs['D'])==rec['strict'] and int(vs['J'])==rec['checked']
    else:assert vs['U']==rec['tx'] and vs['X']==rec['msg'] and int(vs['B'])==rec['sender'] and int(vs['C'])==rec['recipient'] and int(vs['A'])==rec['group'] and (vs['J'] in ['Yes','Да'])==rec['strong']
  with z.open('xl/worksheets/sheet2.xml') as f:
   i=0
   for _,el in ET.iterparse(f,events=['end']):
    if el.tag!=ns+'row' or int(el.get('r'))<3:continue
    r=rows[i];vs={c.get('r')[0]:val(c) for c in el.findall(ns+'c')};i+=1
    assert vs['L']==r['wallet'] and int(vs['B'])==r['n'] and int(vs.get('D') or 0)==r['nt']
    assert (vs['I'] in ('Да','Yes'))==(i in strongids)
    if r['mode']!='over':assert int(vs['F'])+int(vs['G'])==r['nt']
    el.clear()
   assert i==78277
  if not preview:
   cells={c.get('r'):c for c in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter(ns+'c')}
   for j,expected in enumerate(summarytx,6):
    assert [int(val(cells[k+str(j)])) for k in 'BCH']==list(expected)
   for j in [1,2]:
    data=ET.fromstring(z.read(f'xl/charts/chart{j}.xml'))
    assert [int(x.text) for x in data.findall('.//{*}numCache/{*}pt/{*}v')]==[r[j-1] for r in summarytx[:6]]
   from pypdf import PdfReader
   doc=PdfReader(output/f'TON-SBT-Analysis-{lang}.pdf')
   assert len(doc.pages)==len(doc.outline)==10
   for j,page in enumerate(doc.pages,1):
    txt=page.extract_text()
    assert '/XObject' in page['/Resources'] and '@fiscalforever' in txt and '/ 10' in ' '.join(txt.split())
   assert doc.pages[-1].extract_text().strip().endswith('@fiscalforever')
   assert all('***' in doc.pages[6].extract_text() for _ in [1])
   print('Verified 78,277 address counts, charts, all links, PDF',lang)
