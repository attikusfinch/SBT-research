'use strict';
const $ = id => document.getElementById(id);
const {views, cols, trees} = window.csbtData;
const ru = new URLSearchParams(location.search).get('lang') === 'ru';
const loc = ru ? 'ru' : 'en';
const t = (en, russian) => ru ? russian : en;
const format = new Intl.NumberFormat(loc, {useGrouping: 'always'});
const num = n => format.format(n);
const share = (a,b) => (100*a/b).toLocaleString(loc,{maximumFractionDigits:2})+'%';
function element(tag, text) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  return node;
}
const menu = document.querySelector('.menu');
const lang = document.querySelector('.language');
function toggle(open) {
  $('nav').classList.toggle('open', open);
  menu.setAttribute('aria-expanded', String(open));
  if (open) $('nav').querySelector('a').focus({preventScroll:true});
}
menu.addEventListener('click', () => toggle(!$('nav').classList.contains('open')));
document.addEventListener('click', e => { if (!menu.contains(e.target)) toggle(false); });
document.addEventListener('focusin', e => { if (!menu.contains(e.target) && !$('nav').contains(e.target)) toggle(false); });
document.addEventListener('keydown', e => {
  if (e.key==='Escape' && $('nav').classList.contains('open')) { toggle(false); menu.focus(); }
});
if (ru) {
  document.documentElement.lang = loc;
  document.title = 'Сжатые SBT в сети TON — независимое исследование';
  document.querySelectorAll('[data-ru]').forEach(el => el.textContent=el.dataset.ru);
  document.querySelectorAll('[data-home]').forEach(a => a.search='?lang=ru');
  lang.querySelector('span').textContent = 'RU';
  lang.setAttribute('aria-label','Switch to English');
  menu.setAttribute('aria-label','Меню');
  $('nav').setAttribute('aria-label','Навигация');
}
lang.addEventListener('click', () => {
  const url = new URL(location.href);
  if (ru) url.searchParams.delete('lang');
  else url.searchParams.set('lang','ru');
  location.href = url;
});
$('search').placeholder = t('Name, ID or collection address','Название, ID или адрес коллекции');
for (const [id,label] of Object.entries({
  search:$('search').placeholder, filter:t('Filter collections','Фильтр коллекций'),sort:t('Sort by','Сортировка'),
  csv:t('Export matches to CSV','Скачать результаты в CSV'),size:t('Addresses per network','Адресов в сети'),
  prev:t('Previous page','Предыдущая страница'),next:t('Next page','Следующая страница'),
  back:t('Previous network','Предыдущая сеть'),forward:t('Next network','Следующая сеть')
})) $(id).setAttribute('aria-label',label);

const labels = [t('No record','Нет записи'),'0',t('0 < x < 0.1','0 < x < 0,1'),t('0.1 ≤ x < 1','0,1 ≤ x < 1'),'1 ≤ x < 10','≥ 10'];
const colors = ['#8396ac','#bdacff','#5098ec','#31cafb','#64dfc2','#ffd385'];
const intervals = ['1','2–9','10–49','50–99','100–199','200+'];
function stats(){
  const v=views[$('scope').value];
  for (const id of ['wallets','pairs','collections']) $(id).textContent=num(v[id]);
  $('heavy').textContent=num(v.heavy.wallets);
  $('delta').textContent=v===views.all ? t('Full registry','Полный реестр') :
    t('Excluded ','Исключено · ')+num(views.all.wallets-v.wallets)+t(' addresses · ',' адресов · ')+num(views.all.pairs-v.pairs)+t(' pairs',' пар');
  const funded=num(v.funded)+' ('+share(v.funded,v.wallets)+')';
  $('summary').textContent=t(funded+' have at least 0.1 GRAM. The chart shows balances in GRAM for all selected addresses.',
    'Баланс от 0,1 GRAM имеют '+funded+' адресов. На графике показаны балансы в GRAM по всей выборке.');
  const scale=element('div'), legend=element('div');
  scale.className='scale';
  legend.className='legend';
  v.balances.forEach((value,i)=>{
    const bar=element('i'), dot=element('i'), line=element('div'), label=element('span',labels[i]);
    bar.style.background=dot.style.background=colors[i];
    bar.style.width=100*value/v.wallets+'%';
    bar.title=labels[i]+' · '+num(value);
    label.prepend(dot);
    line.append(label,element('b',num(value)),element('small',share(value,v.wallets)));
    scale.append(bar);
    legend.append(line);
  });
  $('bands').replaceChildren(scale,legend);
  $('status').textContent=t('TON Center marked '+num(v.active)+' accounts as active. A missing record leaves the balance and past activity unknown.',
    'По данным TON Center, статус active имеют '+num(v.active)+' аккаунтов. Если запись отсутствует, баланс и история активности неизвестны.');
  const h=v.heavy;
  $('concentration').textContent=t('Addresses with 50+ collections represent '+share(h.wallets,v.wallets)+' of addresses and '+share(h.pairs,v.pairs)+' of pairs. Of these, '+num(h.funded)+' have at least 0.1 GRAM.',
    'У '+share(h.wallets,v.wallets)+' адресов есть 50 и более коллекций. На них приходится '+share(h.pairs,v.pairs)+' всех пар. У '+num(h.funded)+' из них есть хотя бы 0,1 GRAM.');
  const headers=document.querySelectorAll('.breakdown th');
  $('cohorts').replaceChildren(...v.groups.map((g,i)=>{
    const tr=element('tr');
    [intervals[i],num(g.wallets),num(g.active),num(g.balances[0]),num(g.funded),share(g.funded,g.wallets)].forEach((value,j)=>{
      const td=element('td',value);
      td.dataset.label=headers[j].textContent;
      tr.append(td);
    });
    tr.style.setProperty('--pct',100*g.funded/g.wallets+'%');
    return tr;
  }));
}
const include = {all:()=>true, flag:r=>!r[5], one:r=>r[3]>1, five:r=>r[3]>5, ten:r=>r[3]>10};
const filters = {all:()=>true, flag:r=>!!r[5],test:r=>r[5]==='test',placeholder:r=>r[5]==='placeholder',
  one:r=>r[3]===1, small:r=>r[3]<=10, missing:r=>!r[2]};
let matches=[], page=0;
const perPage=10;
function query(){
  const term=$('search').value.trim().toLowerCase();
  const order=$('sort').value;
  matches=cols.filter(r=>include[$('scope').value](r) && filters[$('filter').value](r) &&
    (!term || r[1].toLowerCase().includes(term) || r[2].toLowerCase().includes(term) || String(r[0])===term));
  matches.sort((a,b)=>(order==='big'?b[3]-a[3]:order==='small'?a[3]-b[3]:0)||a[0]-b[0]);
  page=0;
  list();
}
function list(){
  const start=page*perPage, end=Math.min(start+perPage,matches.length);
  $('rows').replaceChildren(...matches.slice(start,end).map(([id,addr,name,n,both,reason])=>{
    const tr=element('tr');
    const title=element('td',name||t('Untitled','Без названия'));
    if (reason) title.append(element('small',reason==='test'?t('Test term','Признак теста'):t('Placeholder','Шаблон')));
    const link=element('a',addr.slice(0,7)+'…'+addr.slice(-6)+' ↗');
    link.href='https://tonviewer.com/'+addr;
    link.title=addr;
    link.target='_blank';
    link.rel='noopener noreferrer';
    title.append(link);
    tr.append(element('td',id),title,element('td',num(n)),element('td',num(both)));
    return tr;
  }));
  $('range').textContent=matches.length ? num(start+1)+'–'+num(end)+t(' of ',' из ')+num(matches.length) :
    t('No matches. Check the scope and filters.','Нет совпадений. Проверьте выборку и фильтры.');
  $('prev').disabled=page===0;
  $('next').disabled=end===matches.length;
  $('csv').disabled=!matches.length;
}
$('scope').onchange=()=>{stats();query()};
$('filter').onchange=$('sort').onchange=$('search').oninput=query;
$('prev').onclick=()=>{page--;list()};
$('next').onclick=()=>{page++;list()};
$('csv').onclick=()=>{
  const escape=value=>{
    let s=String(value);
    if (/^\s*[=+@-]/.test(s)) s="'"+s;
    return '"'+s.replaceAll('"','""')+'"';
  };
  const content=['collection_id,address,title,holders,onchain_matches,review',...matches.map(r=>r.map(escape).join(','))];
  const a=element('a');
  a.href=URL.createObjectURL(new Blob(['\ufeff'+content.join('\r\n')],{type:'text/csv;charset=utf-8'}));
  a.download='csbt-'+$('scope').value+'-'+$('filter').value+'.csv';
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),2000);
};

let networks=[], pos=0;
function draw(){
  const id=networks[pos], parents=trees[id];
  const children=parents.map(()=>[]), depths=[0], slots=[];
  parents.forEach((p,i)=>{if(i){children[p].push(i);depths[i]=depths[p]+1}});
  let leaves=0;
  function visit(i){
    const kids=children[i];
    kids.forEach(visit);
    slots[i]=kids.length?(slots[kids[0]]+slots[kids[kids.length-1]])/2:leaves++;
  }
  visit(0);
  const depth=Math.max(...depths);
  const points=parents.map((_,i)=>depth===1 && parents.length>3 ?
    (i===0?[250,140]:[250+202*Math.cos(2*Math.PI*i/leaves),140+110*Math.sin(2*Math.PI*i/leaves)]) :
    [42+416*depths[i]/depth,leaves===1?140:12+256*slots[i]/(leaves-1)]);
  const tree=$('tree');
  tree.replaceChildren();
  function add(type,props){
    const shape=document.createElementNS('http://www.w3.org/2000/svg',type);
    Object.entries(props).forEach(([k,v])=>shape.setAttribute(k,v));
    tree.append(shape);
  }
  points.forEach(([x,y],i)=>{
    if(!i)return;
    const [a,b]=points[parents[i]];
    add('line',{x1:a,y1:b,x2:x,y2:y,stroke:'#386b96','stroke-width':1.8});
  });
  points.forEach(([cx,cy],i)=>add('circle',{cx,cy,r:i?Math.min(9,115/leaves):11,fill:i?'#24b5ff':'#77edd0'}));
  const count=num(parents.length);
  $('caption').textContent=t('Network ','Сеть ')+num(id+1)+' · '+t('Addresses ','Адресов ')+count+' · '+num(pos+1)+' / '+num(networks.length);
  tree.setAttribute('aria-label',$('caption').textContent);
  $('back').disabled=!pos;
  $('forward').disabled=pos===networks.length-1;
}
$('size').onchange=()=>{
  const min=Number($('size').value);
  networks=trees.map((_,i)=>i).filter(i=>trees[i].length>=min&&trees[i].length<=({0:30,2:2,3:5,6:10,11:30})[min]);
  pos=0;
  draw();
};
$('back').onclick=()=>{pos--;draw()};
$('forward').onclick=()=>{pos++;draw()};
const queryFilter = new URLSearchParams(location.search).get('filter');
if (Object.hasOwn(filters,queryFilter)) $('filter').value=queryFilter;
stats();
query();
$('size').onchange();
for(const el of [menu,lang,$('net'),$('directory'),document.querySelector('.scope-tools'),document.querySelector('.breakdown')]) el.hidden=false;
