const $ = id => document.getElementById(id);
const ru = new URLSearchParams(location.search).get('lang') === 'ru';
const loc = ru ? 'ru' : 'en';
const t = (en, russian) => ru ? russian : en;
const lang = document.querySelector('.language');
if (ru) {
  document.documentElement.lang = loc;
  document.title = 'Хронология SBT и XP · The Open League';
  document.querySelectorAll('[data-ru]').forEach(el => el.textContent=el.dataset.ru);
  document.querySelectorAll('[data-home],[data-history]').forEach(a => a.search='?lang=ru');
  lang.querySelector('span').textContent = 'RU';
  lang.setAttribute('aria-label','Switch to English');
  document.querySelector('.research').setAttribute('aria-label','Страницы исследования');
  $('nav').setAttribute('aria-label','На этой странице');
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
function selectMode(mode, save=false) {
  if (!modes.some(button=>button.dataset.mode===mode)) mode=defaultMode;
  for (const button of modes) button.setAttribute('aria-pressed',button.dataset.mode===mode);
  for (const event of events) event.hidden=mode!=='all'&&!event.dataset.topics.split(' ').includes(mode);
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
modes.forEach(button=>button.addEventListener('click',()=>selectMode(button.dataset.mode,true)));
for(const link of document.querySelectorAll('.route a')) {
  link.onclick=()=>{
    if(document.querySelector(link.hash).hidden) selectMode('all',true);
  };
}
function restore(){
  selectMode(new URLSearchParams(location.search).get('view'));
  const target=$(location.hash.slice(1));
  if(target?.matches('.road article[hidden]')) selectMode('all');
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
