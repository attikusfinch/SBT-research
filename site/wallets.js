'use strict';
const $ = id => document.getElementById(id);
const ru = new URLSearchParams(location.search).get('lang')==='ru';
const t = (en, russian) => ru ? russian : en;
const fmt = new Intl.NumberFormat(ru?'ru':'en',{maximumFractionDigits:9,useGrouping:'always'});
const num = n => fmt.format(n);
const language = document.querySelector('.language');
language.hidden=false;
language.setAttribute('aria-label',t('Переключить на русский','Switch to English'));
if(ru) {
  document.documentElement.lang='ru';
  document.title='Отбор кошельков · SBT Research';
  document.querySelectorAll('[data-ru]').forEach(el=>el.textContent=el.dataset.ru);
  document.querySelectorAll('[data-tab],.brand').forEach(a=>{
    const target=new URL(a.href);
    target.searchParams.set('lang','ru');
    a.href=target.href;
  });
  language.querySelector('span').textContent='RU';
}
language.onclick=()=>{
  const u=new URL(location.href);
  if(ru) u.searchParams.delete('lang');
  else u.searchParams.set('lang','ru');
  location.href=u;
};
function node(tag,text='') {
  const el=document.createElement(tag);
  el.textContent=text;
  return el;
}
const fields=[
  [t('Balance · GRAM','Баланс · GRAM'),10000,true],
  [t('Registry collections','Коллекции в реестре'),2756],
  [t('On-chain collections','Ончейн-коллекции'),747],
  [t('Volume · TON','Объём · TON'),10000,true],
  [t('Transactions','Транзакции'),10000],
  [t('Active days','Активные дни'),365],
  [t('Recipients','Получатели'),10000]
];
const limits=fields.map(()=>0);
let worker, offset=0, desc=true, timer, revision=0;
const known=node('input');
known.type='checkbox';
known.setAttribute('role','switch');
function query() {
  return {revision,key:Number($('order').value),desc,csbt:$('compressed').checked,sbt:$('regular').checked,known:known.checked,limits};
}
function update() {
  revision++;
  $('save').disabled=$('prev').disabled=$('next').disabled=true;
  clearTimeout(timer);
  timer=setTimeout(()=>worker.postMessage({query:query()}),90);
}
const resets=[];
$('heading').append(node('th',t('Address','Адрес')));
fields.forEach(([title,max,money],i)=>{
  if(i===0 || i===3) {
    const intro=node('div');
    intro.className='filter-title';
    intro.append(node('h3',i===0?t('Snapshot · December 14, 2026','Срез · 14 декабря 2026'):t('Year · Dec 12, 2025 – Dec 11, 2026','Год · 12.12.2025 – 11.12.2026')));
    if(i===3) {
      const label=node('label');
      label.append(known,t(' Only complete histories',' Только с полной историей'));
      intro.append(label);
    }
    $('filters').append(intro);
  }
  const option=node('option',title);
  option.value=i;
  $('order').append(option);
  $('heading').append(node('th',title));
  const wrap=node('div'), name=node('label',title+(money?' >':' ≥')), range=node('input'), value=node('input');
  name.htmlFor='field-'+i;
  value.id=name.htmlFor;
  wrap.className='slider';
  range.type='range';
  value.type='number';
  value.min=range.min=0;
  value.step=money?'any':'1';
  value.max=max;
  value.inputMode=money?'decimal':'numeric';
  range.max=money?1000:max;
  range.setAttribute('aria-label',title);
  const sync=(v,typing=false)=>{
    const n=Math.min(max,Math.max(0,money?v:Math.round(v)));
    limits[i]=n;
    if(!typing) value.value=n;
    range.value=money?Math.round(1000*Math.log1p(n)/Math.log1p(max)):n;
    range.setAttribute('aria-valuetext',num(n));
    range.style.setProperty('--at',(range.value/range.max*100)+'%');
  };
  range.oninput=()=>{
    sync(money?Math.round(100*Math.expm1(range.value/1000*Math.log1p(max)))/100:Number(range.value));
    update();
  };
  value.oninput=()=>{sync(Number(value.value),true);update();};
  value.onchange=()=>sync(limits[i]);
  resets.push(()=>sync(0));
  sync(0);
  wrap.append(name,value,range,node('small','0'),node('small',num(max)));
  $('filters').append(wrap);
});
function direction() {
  $('direction').textContent=desc?t('Descending ↓','По убыванию ↓'):t('Ascending ↑','По возрастанию ↑');
}
$('compressed').onchange=$('regular').onchange=known.onchange=$('order').onchange=update;
$('direction').onclick=()=>{desc=!desc;direction();update();};
$('reset').onclick=()=>{
  resets.forEach(fn=>fn());
  known.checked=false;
  $('compressed').checked=$('regular').checked=true;
  $('order').value='0';
  desc=true;
  direction();
  update();
};
$('prev').ariaLabel=t('Previous page','Предыдущая страница');
$('next').ariaLabel=t('Next page','Следующая страница');
$('prev').onclick=()=>worker.postMessage({page:offset-25});
$('next').onclick=()=>worker.postMessage({page:offset+25});
$('save').onclick=()=>{
  $('save').disabled=true;
  worker.postMessage({csv:true});
};
function render(data) {
  offset=data.offset;
  $('matches').textContent=num(data.selected);
  $('basis').textContent=t('Of ','Из ')+num(data.universe)+t(' addresses',' адресов')+' · '+
    num(+(100*data.selected/Math.max(1,data.universe)).toFixed(2))+'%';
  $('help').textContent=!$('compressed').checked&&!$('regular').checked?t('Select a badge type.','Выберите тип бейджа.'):data.year?t('Yearly filters require complete histories.','Годовые фильтры требуют полной истории.'):
    t('A dash means no complete yearly record.','Прочерк означает неполную или отсутствующую историю.');
  $('rows').replaceChildren(...data.rows.map(([address,...row])=>{
    const tr=node('tr');
    const addr=node('td'), a=node('a',address.slice(0,6)+'…'+address.slice(-5)+' ↗');
    a.href='https://tonviewer.com/'+address;
    a.title=address;
    a.target='_blank';
    a.rel='noopener noreferrer';
    addr.append(a);
    tr.append(addr);
    row.forEach((value,i)=>{
      const text=value===''?'—':num(Number(value));
      const td=node('td',text);
      td.dataset.label=fields[i][0];
      if(value==='') td.className='unknown';
      tr.append(td);
    });
    return tr;
  }));
  $('range').textContent=data.selected?num(offset+1)+'–'+num(offset+data.rows.length)+t(' of ',' из ')+num(data.selected):t('No matches. Lower a threshold.','Нет совпадений. Уменьшите порог.');
  $('prev').disabled=offset===0;
  $('next').disabled=offset+data.rows.length>=data.selected;
  $('save').disabled=!data.selected;
}
function fail(message) {
  worker?.terminate();
  $('workspace').hidden=true;
  $('loader').hidden=false;
  $('progress').hidden=true;
  $('status').textContent=t('Could not load data. Retry in a current browser. ','Не удалось загрузить данные. Повторите в современном браузере. ')+message;
  $('load').hidden=false;
  $('load').disabled=false;
}
function start(restoreOnly) {
  $('load').disabled=true;
  $('load').hidden=restoreOnly;
  $('progress').value=0;
  $('progress').hidden=restoreOnly;
  $('status').textContent=restoreOnly ? '' : t('Loading…','Загрузка…');
  try {
    worker=new Worker('site/wallet-worker.js?v=20261214r6');
    worker.onerror=e=>fail(e.message||'Worker');
    worker.onmessage=({data})=>{
      if (data.miss) {
        worker.terminate();
        $('status').textContent='';
        $('progress').hidden=true;
        $('load').disabled=false;
        $('load').hidden=false;
        return;
      }
      if(data.error) return fail(data.error);
      if(data.progress!==undefined) {
        $('progress').hidden=false;
        $('progress').value=data.progress;
        $('status').textContent=(restoreOnly ? t('Restoring saved data','Открываем сохранённые данные') :
          data.progress<80?t('Downloading','Загрузка'):t('Checking and indexing','Проверка и сортировка'))+' · '+data.progress+'%';
      }
      if(data.exported) $('save').textContent=t('Preparing ','Подготовка ')+num(data.exported);
      if(data.csv) {
        const link=node('a');
        link.href=URL.createObjectURL(data.csv);
        link.download='SBT-wallets-2026-12-14.csv';
        link.click();
        setTimeout(()=>URL.revokeObjectURL(link.href),60000);
        $('save').textContent=t('Export CSV','Скачать CSV');
        $('save').disabled=false;
      }
      if(data.rows && data.revision===revision) {
        $('loader').hidden=true;
        $('workspace').hidden=false;
        render(data);
      }
    };
    worker.postMessage({load:true,restoreOnly,query:query()});
  } catch(e) {fail(e.message);}
}
$('load').onclick=()=>start(false);
start(true);
