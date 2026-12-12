from cohorts import *
import xml.etree.ElementTree as ET
from pypdf import PdfReader
import gzip,base64
from zipfile import ZipFile,ZIP_DEFLATED
P=base.parent/'results'
ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
files=[]
for lang in ['RU','EN']:
 pdf=P/f'TON-SBT-Brief-{lang}.pdf';book=P/f'TON-SBT-Brief-{lang}.xlsx'
 files.extend([pdf,book])
 doc=PdfReader(pdf)
 assert len(doc.pages)==len(doc.outline)==4
 for i,p in enumerate(doc.pages):
  txt=p.extract_text()
  assert '@fiscalforever' in txt and '/XObject' in p['/Resources']
  links0=[a.get_object()['/A']['/URI'] for a in p['/Annots']]
  assert book.name in links0 and (i>1 or 'TON-SBT-Atlas.html' in links0)
  if i==2:
   line=txt.replace(',','').replace(' ','').replace('.','')
   assert all(x in line for x in ['19246720','19231335','19184075','782770','781040','780170'])
 assert txt.strip().endswith('@fiscalforever')
 with ZipFile(book) as z:
  assert z.testzip() is None
  strings=[''.join(si.itertext()) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(ns+'si')]
  def readv(c):
   val=c.findtext(ns+'v')
   return strings[int(val)] if c.get('t')=='s' else val
  def stream(j):
   with z.open('xl/worksheets/sheet%d.xml'%j) as handle:
    for _,r in ET.iterparse(handle,events=['end']):
     if r.tag!=ns+'row':continue
     yield int(r.get('r')),{c.get('r')[0]:readv(c) for c in r.findall(ns+'c')};r.clear()
  vals=dict(stream(1));assert [[int(vals[k][x]) for x in 'BC'] for k in range(5,12)]==bins
  vals=dict(stream(2))
  for j,col in enumerate('DEF'):
   assert [Decimal(vals[k][col]) for k in range(11,16)]==payouts[j]
   assert [int(vals[k][col]) for k in range(5,9)]==units3[j]
  assert z.read('xl/worksheets/sheet2.xml').count(b'<f>')==15
  for j,n in enumerate([34,40,13,260,78277,445,2846,1742],3):
   for i,r in stream(j):
    if i<3:continue
    if j==3:assert r['A']==nets[i-3]['id'] and int(r['D'])==nets[i-3]['sbt']
    if j==4:assert r['I']==origin[i-3]['latest']['src'] and r['J']==origin[i-3]['latest']['h']
    if j==5:assert r['F']==sources[i-3]['a']
    if j in (6,7):
     ix=int(r['A']);rec=rows[ix-1]
     assert r['L']==rec['wallet'] and int(r['B'])==rec['n'] and int(r.get('G') or 0)==counts[r['L']][0]
     assert (r.get('C') or '')==(byid[ix]['id'] if ix in byid else '')
     if j==7:assert ix==i-2
    if j==8:assert r['O']==links[i-3]['tx']
    if j==9:assert r['L'] in {x['h'] for x in ss[r['K']][int(r['C'])]}
    if j==10:assert r['E']==paid[i-3]['sending_tx']
   assert i==n+2,(i,n)
  print(lang,'validated',flush=True)
a=P/'TON-SBT-Atlas.html';files.append(a);src=a.read_text('utf8')
record=orjson.loads(gzip.decompress(base64.b64decode(src.split('id="packed">')[1].split('<')[0])))
assert len(record['reg'])==78278 and len(record['moves'])==57901
assert all(r['n']==len(record['reg'][r['id']][3]) and r['wallet']==record['reg'][r['id']][0] for r in rows)
data=orjson.loads(src.split('id="d">')[1].split('<')[0]);assert data['nets']==nets and data['roots']==origin
assert len(data['links'])==445 and len(data['sources'])==13 and len(data['members'])==602
for i in ss[members[28170]['address']]:
 v=ss[members[28170]['address']][i][-1];assert stamp(v['at'])[:10]=='2024-04-30' and v['pre']==0 and v['v']==v['post']==120000000
assert len(ss[members[28170]['address']])==27
archive=P/'TON-SBT-Brief-RU-EN.zip'
with ZipFile(archive,'w',ZIP_DEFLATED,compresslevel=5) as z:
 for f in files:z.write(f,f.name)
with ZipFile(archive) as z:assert len(z.namelist())==5 and z.testzip()==None
print(archive,archive.stat().st_size)
