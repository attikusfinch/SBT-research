(() => {
const $ = id => document.getElementById(id);
const cols=window.onchainCollections;
const t=(en,rus)=>document.documentElement.lang==='ru'?rus:en;
const num=n=>n.toLocaleString(document.documentElement.lang,{useGrouping:'always'});
function element(tag, text) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  return node;
}
const gap = r => r[4] - r[3];
const repeatCollections = cols.filter(r => gap(r) > 0);
const extraBadges = repeatCollections.reduce((total,r) => total + gap(r), 0);
const filters = {all:()=>true, repeats:r=>gap(r)>0, flag:r=>!!r[5],
  one:r=>r[3]===1, small:r=>r[3]<=10, missing:r=>!r[2]};
let matches=[], page=0;
const perPage=10;
const sortMatches = tableSort.directory($('rows').closest('table'), $('sort'), [
  {up:'id', down:'id-down', read:r=>r[0]},
  {up:'name', down:'name-down', read:r=>r[2] || null},
  {up:'small', down:'big', read:r=>r[3]},
  {up:'gap-up', down:'gap', read:gap},
], query);
function query(){
  const term=$('search').value.trim().toLowerCase();
  const url=new URL(location.href);
  if ($('filter').value==='all') url.searchParams.delete('filter');
  else url.searchParams.set('filter',$('filter').value);
  if (!document.getElementById('chain').hidden && url.href!==location.href) history.replaceState(null,'',url);
  matches=cols.filter(r=>filters[$('filter').value](r) &&
    (!term || r[1].toLowerCase().includes(term) || r[2].toLowerCase().includes(term) || String(r[0])===term));
  sortMatches(matches);
  page=0;
  list();
}
function list(){
  const start=page*perPage, end=Math.min(start+perPage,matches.length);
  const onlyRepeats = $('filter').value === 'repeats';
  $('repeats').setAttribute('aria-pressed', onlyRepeats);
  $('repeats').textContent = onlyRepeats ? t('Show all','Показать все') : t('Show discrepancies','Показать расхождения');
  $('rows').replaceChildren(...matches.slice(start,end).flatMap(([id,addr,name,n,tokens,reason,affected])=>{
    const tr=element('tr');
    const title=element('td',name||t('Untitled','Без названия'));
    if (reason) title.append(element('small',t('Possible test','Возможный тест')));
    const link=element('a',addr.slice(0,7)+'…'+addr.slice(-6)+' ↗');
    link.href='https://getgems.io/collection/'+addr;
    link.title=addr;
    link.target='_blank';
    link.rel='noopener noreferrer';
    title.append(link);
    const counts=element('td',num(n));
    const difference=element('td');
    tr.append(element('td',id),title,counts,difference);
    if (tokens === n) {
      difference.textContent='—';
      return [tr];
    }

    counts.append(element('span',' / '),element('strong',num(tokens)));
    const delta='+'+num(tokens-n);
    const button=element('button',delta);
    button.type='button';
    button.className='gap-button';
    button.setAttribute('aria-label',t('Extra badges','Дополнительные бейджи')+' '+delta+' · '+(name||id));
    button.setAttribute('aria-expanded','false');
    difference.append(button);

    const detail=element('tr');
    detail.className='gap-detail';
    detail.hidden=true;
    detail.id='gap-'+id;
    const cell=element('td');
    cell.colSpan=3;
    const label=element('b',t('Possible repeat mint','Возможный повторный минт'));
    cell.append(label,element('span',t(
      'Addresses holding multiple badges from this collection: '+num(affected)+'. Each address counts once. Extra badges: ',
      'Адресов с несколькими бейджами этой коллекции — '+num(affected)+'. Каждый адрес учитывается один раз. Дополнительных бейджей — '
    )+num(tokens)+' − '+num(n)+' = '+num(tokens-n)+'.'));
    detail.append(element('td'),cell);
    button.setAttribute('aria-controls',detail.id);
    button.onclick=()=>{
      detail.hidden=!detail.hidden;
      button.setAttribute('aria-expanded',!detail.hidden);
    };
    return [tr,detail];
  }));
  $('range').textContent=matches.length ? num(start+1)+'–'+num(end)+t(' of ',' из ')+num(matches.length) :
    t('No matches. Check the scope and filters.','Нет совпадений. Проверьте выборку и фильтры.');
  $('prev').disabled=page===0;
  $('next').disabled=end===matches.length;
  $('csv').disabled=!matches.length;
}

$('repeats').onclick=()=>{
  $('filter').value=$('filter').value==='repeats'?'all':'repeats';
  query();
};
$('filter').onchange=$('sort').onchange=$('search').oninput=query;
$('prev').onclick=()=>{page--;list()};
$('next').onclick=()=>{page++;list()};
$('csv').onclick=()=>{
  const escape=value=>{
    let s=String(value);
    if (/^\s*[=+@-]/.test(s)) s="'"+s;
    return '"'+s.replaceAll('"','""')+'"';
  };
  const content=['collection_id,address,title,holders,badges,review,repeat_holders,extra_badges',...matches.map(r=>[...r,gap(r)].map(escape).join(','))];
  const a=element('a');
  a.href=URL.createObjectURL(new Blob(['\ufeff'+content.join('\r\n')],{type:'text/csv;charset=utf-8'}));
  a.download='onchain-'+$('filter').value+'.csv';
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),2000);
};

function localize(){
  const affected=num(window.onchainRepeatOwners);
  const total=num(extraBadges);
  const count=num(repeatCollections.length);
  $('repeat-total').textContent=t(
    total+' extra badges across '+count+' collections. '+affected+' addresses hold multiple badges from the same collection.',
    'В '+count+' коллекциях у '+affected+' адресов есть повторные SBT. Всего дополнительных бейджей — '+total+'.'
  );
  $('search').placeholder=t('Name, ID or address','Название, ID или адрес');
  for(const [id, label] of Object.entries({
    search:$('search').placeholder, filter:t('Filter collections','Фильтр коллекций'),sort:t('Sort by','Сортировка'),
    csv:t('Export matches to CSV','Скачать результаты в CSV'),prev:t('Previous page','Предыдущая страница'),next:t('Next page','Следующая страница')
  })) $(id).setAttribute('aria-label',label);
  list();
}
const queryFilter = !document.getElementById('chain').hidden && new URLSearchParams(location.search).get('filter');
if (Object.hasOwn(filters,queryFilter)) $('filter').value=queryFilter;
query();
localize();
document.addEventListener('langchange',localize);
$('directory').hidden=false;
})();
