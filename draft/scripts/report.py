import csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
rows=list(csv.DictReader((ROOT/'cohorts.csv').open()))
data={int(r['from_inclusive']):[int(r['wallets']),int(r['units'])] for r in rows if r['metric']=='society_items' and not r['to_inclusive']}
html="""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>TON Society и TON ID · расчёт по адресам</title>
<style>
*{box-sizing:border-box}body{margin:0;color:var(--foreground,#18283a);font-family:var(--font-sans,system-ui,sans-serif);font-size:14px;font-variant-numeric:tabular-nums;line-height:1.45}main{max-width:780px;margin:auto}
h2{font-size:18px;letter-spacing:-.4px;margin:4px 0}p{margin:4px 0 12px}small,.muted{color:var(--muted-foreground,#717881);font-size:12px}
button,input,select{font:inherit;color:inherit}button{cursor:pointer} button:focus-visible,select:focus-visible,input:focus-visible{outline:2px solid var(--ring,#168ac5)}
#chart{display:grid;gap:5px;margin:14px 0}
.row{height:38px;display:grid;background:none;grid-template-columns:56px 1fr 52px;gap:8px;align-items:center;border:0;padding:0;text-align:left}
.row b{text-align:right}.row span{font-weight:550}.track{background:var(--secondary,#e7eef4);height:15px;border-radius:5px}.fill{height:15px;background:var(--chart-2,#219c9c);border-radius:5px}
.row[aria-pressed=true] .fill{background:var(--chart-1,#2077dd)}.row[aria-pressed=true] span{text-decoration:underline;text-underline-offset:4px}
.panel{background:var(--card,#f5f8fa);padding:16px;border-radius:var(--radius,14px);border:1px solid var(--border,#d4dce5);margin:8px 0}
.inputs,.results{display:grid;grid-template-columns:1fr 1fr;gap:13px}
label{display:flex;flex-direction:column;font-size:12px;gap:4px}select,input{width:100%;border-radius:7px;border:1px solid var(--border,#ccd6df);background:var(--background,#fff);padding:8px;min-width:0;font-size:14px}
#base{font-size:13px;margin:14px 0 9px}strong{display:block;font-size:clamp(17px,3vw,23px);letter-spacing:-.4px;line-height:1.3} .results{border-top:1px solid var(--border,#d4dce5);padding-top:10px}.results span{font-size:12px;display:block;margin-bottom:4px}
@media(max-width:460px){.results{grid-template-columns:1fr}h2{font-size:16px}.inputs{gap:8px}label{justify-content:space-between}}
</style><main>
<h2>Сколько кошельков накопили 50 и более бейджей</h2>
<p class="muted">TON Society и TON ID · по 11 декабря 2026 года · только отдельные токены в блокчейне</p>
<div id="chart" aria-label="Число адресов с заданным минимумом бейджей"></div>
<small>Группы вложены друг в друга. Нажми на строку, чтобы изменить расчёт.</small>
<section class="panel">
<div class="inputs"><label>Минимум бейджей<select id="threshold"><option value="1">Все кошельки</option><option value="10">10+</option><option selected value="50">50+</option><option value="100">100+</option><option value="200">200+</option></select></label>
<label>TON за кошелёк<input id="rate" type="number" min="0" step="any" value="10"></label></div>
<div aria-live="polite"><p id="base"></p>
<div class="results"><div><span>По ставке за кошелёк</span><strong id="flat"></strong></div>
<div><span>По 0,085 TON за бейдж</span><strong id="cost"></strong></div></div></div>
</section>
<p class="muted">Два отдельных сценария. 10 TON — размер одного перевода Junior Pilot. 0,085 TON — сумма, которую отправляли на контракт в выборке из 54 выпусков. Фактические требования участников и балансы XP неизвестны.</p>
</main>
<script>
const data=DATA_JSON,fmt=n=>n.toLocaleString('ru-RU',{maximumFractionDigits:3}),el=id=>document.getElementById(id);
for(const k of [50,100,200]){
const b=document.createElement('button'); b.className='row';b.dataset.n=k;
b.innerHTML='<span>'+k+'+</span><div class="track"><div class="fill" style="width:'+data[k][0]/data[50][0]*100+'%"></div></div><b>'+fmt(data[k][0])+'</b>';
b.onclick=()=>{el('threshold').value=k;draw()};el('chart').appendChild(b);
}
function draw(){
const k=el('threshold').value,[n,t]=data[k],rate=el('rate').valueAsNumber;
document.querySelectorAll('.row').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.n===k)));
el('base').textContent='Кошельков — '+fmt(n)+' · Бейджей — '+fmt(t);
el('flat').textContent=rate>=0&&Number.isFinite(rate*n)?fmt(n*rate)+' TON':'Проверь ставку';
el('cost').textContent=fmt(t*85/1000)+' TON';
}
el('threshold').onchange=draw;el('rate').oninput=draw;draw();
</script></html>"""
(ROOT/'report.html').write_text(html.replace('DATA_JSON',json.dumps(data)),'utf8')
