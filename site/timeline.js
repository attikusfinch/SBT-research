const $ = id => document.getElementById(id);
const ru = new URLSearchParams(location.search).get('lang') === 'ru';
const loc = ru ? 'ru' : 'en';
const t = (en, russian) => ru ? russian : en;
const lang = document.querySelector('.language');
if (ru) {
  document.documentElement.lang = loc;
  document.title = 'Хронология SBT и XP · The Open League';
  document.querySelectorAll('[data-ru]').forEach(el => el.textContent=el.dataset.ru);
  document.querySelectorAll('[data-home],[data-tab]').forEach(a => { const u=new URL(a.href); u.searchParams.set('lang','ru'); a.href=u.href; });
  lang.querySelector('span').textContent = 'RU';
  lang.setAttribute('aria-label','Switch to English');
  document.querySelector('.research').setAttribute('aria-label','Страницы исследования');
}
lang.addEventListener('click', () => {
  const url = new URL(location.href);
  if (ru) url.searchParams.delete('lang');
  else url.searchParams.set('lang','ru');
  location.href = url;
});

const modes = [...document.querySelectorAll('[data-mode]')];
const defaultMode = modes.find(button => button.getAttribute('aria-pressed') === 'true').dataset.mode;
const events = [...document.querySelectorAll('.road article')];
const search = $('event-search');
search.placeholder = t('Search all events','Поиск по всем событиям');
search.setAttribute('aria-label',search.placeholder);
function selectMode(mode, save=false) {
  if (!modes.some(button=>button.dataset.mode===mode)) mode=defaultMode;
  for (const button of modes) button.setAttribute('aria-pressed',button.dataset.mode===mode);
  const term = search.value.trim().toLowerCase();
  for (const event of events) {
    event.hidden = (mode!=='all' && !event.dataset.topics.split(' ').includes(mode)) ||
      !event.textContent.toLowerCase().includes(term);
  }
  $('society-note').hidden=mode!=='society';
  const count=events.filter(event=>!event.hidden).length;
  $('counter').textContent=t('Events','Событий')+' · '+count+' / '+events.length;
  if(save){
    const url=new URL(location.href);
    if(mode===defaultMode) url.searchParams.delete('view');
    else url.searchParams.set('view',mode);
    url.hash='events';
    history.replaceState(null,'',url);
  }
}
search.oninput=()=>selectMode(search.value ? 'all' : defaultMode,true);
modes.forEach(button=>button.addEventListener('click',()=>{
  search.value='';
  selectMode(button.dataset.mode,true);
}));
for(const link of document.querySelectorAll('.route a, a[href="#late-ledger"]')) {
  link.onclick=()=>{
    if(document.querySelector(link.hash).closest('article[hidden]')) { search.value=''; selectMode('all',true); }
  };
}
function restore(){
  selectMode(new URLSearchParams(location.search).get('view'));
  const target=$(location.hash.slice(1));
  if(target?.closest('.road article[hidden]')) selectMode('all');
}
window.addEventListener('popstate',restore);
restore();
lang.hidden=$('events').hidden=false;

// The MP4 fragment remains usable when scripts are disabled.
const keynote = $('keynote');
document.querySelectorAll('[data-seek]').forEach(link => {
  link.addEventListener('click', event => {
    if (event.button || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    keynote.currentTime = Number(link.dataset.seek);
    keynote.scrollIntoView({block:'center'});
    keynote.focus({preventScroll:true});
    keynote.play().catch(() => {
      if (keynote.error) location.assign(link.href);
    });
  });
});
