from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
root=Path(__file__).parent
for weight in [400,500,600]:
 font=TTFont(root/f'sans{weight}.woff2')
 cyr=instantiateVariableFont(TTFont(root/'cyr.woff2'),{'wght':weight})
 gs=cyr.getGlyphSet()
 for code,key in cyr.getBestCmap().items():
  if code in font.getBestCmap():continue
  name='ru%04x'%code
  rec=DecomposingRecordingPen(gs);gs[key].draw(rec);pen=TTGlyphPen(None);rec.replay(pen)
  font['glyf'][name]=pen.glyph();font['hmtx'][name]=cyr['hmtx'][key]
  for tab in font['cmap'].tables:
   if tab.isUnicode():tab.cmap[code]=name
 font.flavor=None
 font.save(root/f'GoogleSans{weight}.ttf')
 print(weight,len(font.getBestCmap()),font['name'].getDebugName(6))
