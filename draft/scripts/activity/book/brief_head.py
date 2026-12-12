from financial_data import *
from cohorts import bins,tiers,over,units3,payouts as costs,base
output=P
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader
import subprocess, re
base=Path(__file__).resolve().parent
for key,weight in [('R',400),('M',500),('B',600),('G',500)]:
 fm.registerFont(TTFont(key,str(base/f'GoogleSans{weight}.ttf')))
W,H=A4;L=42;R=W-L;A=R-L
navy='#10161F';ink='#1D2633';blue='#1EAEFB';body='#27374B';muted='#465F77';teal='#006CA6';pale='#E8F6FF';grey='#F1F5F9';line='#D8E2EE';white='#FFFFFF'
def rect(x,y,w,h,co):
 c.setFillColor(HexColor(co));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def rule(y,x=L,x2=R,co=line,h=.7):rect(x,y,x2-x,h,co)
def tx(x,y,s,z=11,f='R',co=ink,align='l',mw=None):
 assert all(ord(ch) in fm.getFont(f).face.charToGlyph for ch in s),s
 wd=fm.stringWidth(s,f,z)
 if mw and wd>mw:
  if wd>mw*1.08: print('FIT',lang,pg,y,s,round(wd),mw)
  z*=mw/wd;wd=mw
 x-={'r':wd,'c':wd/2,'l':0}[align]
 assert x>=L-.2 and x+wd<=R+.2,(s,x,wd)
 c.setFillColor(HexColor(co));c.setFont(f,z);c.drawString(x,H-y,s)
 return wd
def para(x,y,txt,w=A,z=11,dy=16,limit=775,co=body,f='R'):
 txt=re.sub(r'(?<=\d) (?=\d{3}\b|SBT\b|TON\b)','\u00a0',txt)
 s=''
 for word in txt.split(' '):
  candidate=(s+' '+word).strip()
  if fm.stringWidth(candidate,f,z)>w:
   tx(x,y,s,z,f,co);y+=dy;s=word
  else:s=candidate
 tx(x,y,s,z,f,co)
 if y>limit:print('OVER',lang,pg,y,limit,txt[:38])
def fmtn(n):return f'{n:,}'.replace(',',t(',',' '))
def pct(n,d=78277):return f'{n*100/d:.2f}%'.replace('.',t('.',','))
def head(n,label='',name=''):
 global pg
 pg=n
 rect(0,0,W,57,navy)
 if False:
  c.saveState();path=c.beginPath();path.rect(0,H-244,W,244);c.clipPath(path,stroke=0)
  for i in range(12):
   c.setLineWidth(.6);c.setStrokeColor(HexColor('#17354A'))
   c.circle(W+80+i*1.1,H-204,111+i*7,fill=0,stroke=1)
  c.restoreState()
 c.drawImage(str(base/'ton-logo.png'),L,H-39,55.5,21,mask='auto')
 tx(L+69,32,t('Independent review','Независимый обзор')+'   /   @fiscalforever',9.6,'M',white)
 tx(R,32,t('11 DEC 2026','11 ДЕК 2026')+'     /     UTC',9.4,'M','#B3C5D7','r')
 rule(56,0,W,blue,1)
 if True:
  tx(L,85,f'{n:02d}    /    '+label,9.7,'B',teal)
  tx(L,126,name,28,'G',ink,mw=A)
def foot():
 rule(785)
 tx(L,806,'TON Society   /   TON ID',9,'M',muted)
 tx(R,806,'%02d     /     04'%pg,9.5,'M',muted,'r')
 if pg==4:tx(W/2,807,'@fiscalforever',12,'B',teal,'c')
 c.showPage()
def heading(y,txt):tx(L,y,txt,18,'G',ink,mw=A)
def table(y,widths,hdr,vals,ht=31,hh=31,z=10.6,em=True):
 assert abs(sum(widths)-A)<.01
 rect(L,y,A,hh,navy)
 x=L
 for i,(w,s) in enumerate(zip(widths,hdr)):
  parts=s.split('|')
  for j,q in enumerate(parts):tx(x+9 if not i else x+w-8,y+hh*.5+3+(j-(len(parts)-1)/2)*12,q,9.5,'M',white,'l' if not i else 'r',w-14)
  x+=w
 for k,row in enumerate(vals):
  top=y+hh+k*ht;strong=k==len(vals)-1 and em
  if strong or k%2==1:rect(L,top,A,ht,pale if strong else grey)
  x=L
  for i,(w,v) in enumerate(zip(widths,row)):
   tx(x+9 if not i else x+w-8,top+ht/2+3.7,v,z,'B' if strong else 'M' if i else 'R',teal if strong else ink,'l' if not i else 'r',w-14)
   x+=w
 rule(y+hh+len(vals)*ht)
def box(y,h,ttl,text):
 rect(L,y,A,h,pale);rect(L,y,3,h,blue)
 tx(L+15,y+22,ttl,11.5,'B',teal,mw=A-30)
 para(L+15,y+43,text,A-31,10.6,15,y+h-8)
def url(x,y,label,dest):
 wd=tx(x,y,label,10.2,'M',teal);rule(y+3,x,x+wd,teal,.5);c.linkURL(dest,(x,H-y-5,x+wd,H-y+11),relative=0,thickness=0)
def nfloat(n,prec=1):
 return f'{n:.{prec}f}'.replace('.',t('.',','))
def badge_label(x,y,txt):
 tx(x,y,txt,9.5,'B',teal)
