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
const kind=$('kind'), kindControl=kind.parentElement, stateNote=$('state-note');
const periods=$('periods'), scopeNote=$('scope-note');
const periodButtons = document.querySelectorAll('[data-period]');
let year=false;
const fieldsForPeriod=()=>[
  [t('Balance · GRAM','Баланс · GRAM'),10000,true],
  ['Seqno',384347],
  [t('Wallet type','Тип кошелька')],
  [t('Registry collections','Коллекции в реестре'),2756],
  [t('On-chain collections','Ончейн-коллекции'),747],
  ...(year ? [] : [[t('Volume · TON','Объём · TON'),10000,true]]),
  [t('Transactions','Транзакции'),year?10000:3560389],
  [t('Active days','Активные дни'),year?365:1710]
];
let fields,limits,syncHeaders;
let worker, offset=0, desc=true, timer, revision=0;
const known=node('input');
known.type='checkbox';
known.setAttribute('role','switch');
function query() {
  return {revision,year,kind:kind.value,key:Number($('order').value),desc,csbt:$('compressed').checked,sbt:$('regular').checked,known:known.checked,search:$('search').value.trim(),limits};
}
function update() {
  syncHeaders(Number($('order').value)+2,desc);
  revision++;
  $('save').disabled=$('prev').disabled=$('next').disabled=true;
  clearTimeout(timer);
  timer=setTimeout(()=>worker.postMessage({query:query()}),90);
}
const resets=[];
function buildFields() {
  const previous=limits?.slice(0,5);
  fields=fieldsForPeriod();
  limits=fields.map((_,i)=>previous?.[i]??0);
  resets.length=0;
  $('heading').replaceChildren();
  $('filters').replaceChildren();
  $('order').replaceChildren();
  for (const button of periodButtons) {
    button.setAttribute('aria-pressed',String(year===(button.dataset.period==='year')));
  }
  const address = t('Address','Адрес');
  $('heading').append(node('th','#'),node('th',address));
  $('order').add(new Option(address,'-1'));
  fields.forEach(([title,max,money],i)=>{
    if(i===0 || i===5) {
      const intro=node('div');
      intro.className='filter-title';
      if (i===0) {
        intro.append(node('h3',t('Snapshot · December 14, 2026','Срез · 14 декабря 2026')),
          node('span',t('Status · active','Статус · active')));
      }
      else {
        intro.append(periods);
        scopeNote.textContent=year ?
          t('Dec 12, 2025 – Dec 11, 2026 · activity for 60,845 addresses',
            '12.12.2025 – 11.12.2026 · активность 60 845 адресов') :
          t('2,038,325 addresses with activity data. Volume includes incoming and outgoing TON.',
            'Данные об активности есть для 2 038 325 адресов. Объём включает входящие и исходящие TON.');
      }
      if(i===5) {
        const label=node('label');
        label.append(known,t(' Only with data',' Только с данными'));
        intro.append(label);
      }
      if (i===5) $('filters').append(stateNote);
      $('filters').append(intro);
      if (i===5) $('filters').append(scopeNote);
    }
    const option=node('option',title);
    option.value=i;
    $('order').append(option);
    $('heading').append(node('th',title));
    if (i===2) {
      $('filters').append(kindControl);
      return;
    }
    const wrap=node('div'), name=node('label',title+(money?' >':' ≥')), range=node('input'), value=node('input');
    name.htmlFor='field-'+i;
    value.id=name.htmlFor;
    wrap.className='slider';
    range.type='range';
    value.type='number';
    value.min=range.min=0;
    value.step=money?'any':'1';
    const ceiling=money?Number.MAX_SAFE_INTEGER:max;
    if (!money) value.max=max;
    value.inputMode=money?'decimal':'numeric';
    const logScale=money || max>10000;
    range.max=logScale?1000:max;
    range.setAttribute('aria-label',title);
    const sync=(v,typing=false)=>{
      const n=Math.min(ceiling,Math.max(0,money?v:Math.round(v)));
      limits[i]=n;
      if(!typing) value.value=n;
      range.value=logScale?Math.round(1000*Math.log1p(n)/Math.log1p(max)):n;
      range.setAttribute('aria-valuetext',num(n));
      range.style.setProperty('--at',(range.value/range.max*100)+'%');
    };
    range.oninput=()=>{
      const raw=logScale?Math.expm1(range.value/1000*Math.log1p(max)):Number(range.value);
      sync(money?Math.round(100*raw)/100:raw);
      update();
    };
    value.oninput=()=>{sync(Number(value.value),true);update();};
    value.onchange=()=>sync(limits[i]);
    resets.push(()=>sync(0));
    sync(limits[i]);
    wrap.append(name,value,range,node('small','0'),node('small',num(max)));
    $('filters').append(wrap);
  });
  const firstOption=node('option',t('First transaction','Первая транзакция'));
  firstOption.value=String(fields.length);
  $('order').append(firstOption);
  $('heading').append(node('th',t('First transaction','Первая транзакция')));
  $('order').value='5';
  syncHeaders=tableSort.headers($('heading').closest('table'), (column, descending)=>{
    if (!column) return;
    $('order').value=String(column-2);
    desc=descending;
    direction();
    update();
  }, [1,4]);
  syncHeaders(7,desc);
  const rankHead=$('heading').cells[0];
  rankHead.querySelector('button')?.remove();
  rankHead.textContent='#';
}
buildFields();
for (const button of periodButtons) {
  button.onclick=()=>{
    const next=button.dataset.period==='year';
    if (year===next) return;
    year=next;
    buildFields();
    button.focus({preventScroll:true});
    update();
  };
}
function amount(value) {
  const [whole,frac]=String(value).split('.');
  return num(Number(whole))+(frac?(ru?',':'.')+frac:'');
}
function direction() {
  $('direction').textContent=desc?t('Descending ↓','По убыванию ↓'):t('Ascending ↑','По возрастанию ↑');
}
kind.onchange=$('compressed').onchange=$('regular').onchange=known.onchange=$('order').onchange=update;
$('search').placeholder=t('EQ… or full address','EQ… или адрес целиком');
$('search').oninput=update;
$('direction').onclick=()=>{desc=!desc;direction();update();};
$('reset').onclick=()=>{
  resets.forEach(fn=>fn());
  kind.value='';
  $('search').value='';
  known.checked=false;
  $('compressed').checked=$('regular').checked=true;
  $('order').value='5';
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
const dateFormat=new Intl.DateTimeFormat(ru?'ru':'en-GB',{
  timeZone:'UTC',year:'numeric',month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'
});
function datesButton(address,dates) {
  const button=node('button',t('Dates','Даты'));
  button.className='dates-button';
  button.setAttribute('aria-haspopup','dialog');
  button.setAttribute('aria-label',t('Activity dates for ','Даты активности ')+address);
  button.onclick=()=>{
    $('dates-address').textContent=address;
    $('dates').querySelector('button').ariaLabel=t('Close','Закрыть');
    $('dates').querySelectorAll('time').forEach((el,i)=>{
      el.dateTime=dates[i];
      el.textContent=dateFormat.format(new Date(dates[i]));
    });
    $('dates').showModal();
  };
  return button;
}
function render(data) {
  offset=data.offset;
  $('matches').textContent=num(data.selected);
  $('basis').textContent=t('Of ','Из ')+num(data.universe)+t(' addresses',' адресов')+' · '+
    num(+(100*data.selected/Math.max(1,data.universe)).toFixed(2))+'% · '+num(data.collectionsTotal||0)+' SBT';
  $('help').textContent=data.selected===data.comparable ? '' :
    t('With activity data · ','С данными об активности · ')+num(data.comparable);
  $('rows').replaceChildren(...data.rows.map(({cells:[address,...row],observed,dates,firstTx},pos)=>{
    const tr=node('tr');
    const rank=node('td',(offset+pos+1)+'.');
    rank.className='rank';
    rank.dataset.label='#';
    tr.append(rank);
    const addr=node('td'), a=node('a',address.slice(0,5)+'…'+address.slice(-5)+' ↗');
    a.href='https://tonviewer.com/'+address;
    a.title=address;
    a.target='_blank';
    a.rel='noopener noreferrer';
    addr.append(a);
    if (dates) addr.append(datesButton(address,dates));
    tr.append(addr);
    row.forEach((value,i)=>{
      const td=node('td');
      td.dataset.label=fields[i][0];
      if (value==='') {
        td.className='unknown';
        td.textContent=i===2 && observed ? t('Unrecognized','Не распознан') : '—';
      } else if (i===2) {
        td.textContent=value.replace('wallet ','').toUpperCase();
      } else td.textContent=amount(value);
      tr.append(td);
    });
    const firstCell=node('td',firstTx||'—');
    firstCell.dataset.label=t('First transaction','Первая транзакция');
    if (!firstTx) firstCell.className='unknown';
    tr.append(firstCell);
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
    worker=new Worker('site/wallet-worker.js?v=20261216h5');
    worker.onerror=e=>fail(e.message||'Worker');
    worker.onmessage=({data})=>{
      if (data.miss) {
        const mb=num(Math.round(data.missing/1e5)/10);
        $('load').textContent=t('Load data · '+mb+' MB','Загрузить данные · '+mb+' МБ');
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
        link.download=year?'SBT-wallets-year-2026-12-11.csv':'SBT-wallets-history.csv';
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
