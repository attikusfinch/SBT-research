const params = new URLSearchParams(location.search);
const view = ['onchain','csbt'].includes(params.get('view')) ? params.get('view') : 'all';
document.querySelector('[data-tab="' + view + '"]').setAttribute('aria-current','page');
for (const block of document.querySelectorAll('[data-scope]')) {
  block.hidden = !block.dataset.scope.split(' ').includes(view);
}
function setPanel(group, id, update = false) {
  for (const button of group.querySelectorAll('button')) {
    const panel = document.getElementById(button.getAttribute('aria-controls'));
    button.setAttribute('aria-pressed', panel.id === id);
    panel.hidden = panel.id !== id;
  }
  if (update && group.id === 'directories') {
    const url = new URL(location.href);
    url.searchParams.set('directory', id);
    const filter = document.querySelector('#' + id + ' select').value;
    if (filter === 'all') url.searchParams.delete('filter');
    else url.searchParams.set('filter', filter);
    history.replaceState(null, '', url);
  }
}
for (const group of document.querySelectorAll('.segments')) {
  for (const button of group.querySelectorAll('button')) {
    button.onclick = () => setPanel(group, button.getAttribute('aria-controls'), true);
  }
}
const chainFirst = view === 'onchain' || params.get('filter') === 'repeats';
const initial = params.get('directory');
setPanel(document.getElementById('directories'),
  ['registry','chain'].includes(initial) ? initial : chainFirst ? 'chain' : 'registry');
function revealBatch() {
  const target = document.getElementById(location.hash.slice(1));
  if (target?.matches('details.tx')) target.open = true;
}
revealBatch();
window.addEventListener('hashchange', revealBatch);

const page = document.documentElement;
if (location.hash === '#claimers') document.getElementById('claimers').open = true;
const language = document.querySelector('.language');
const labels = Array.from(document.querySelectorAll('[data-ru]'), node => ({
  node, en: node.textContent, ru: node.dataset.ru,
}));
const enTitle = document.title;

function setLanguage(lang) {
  page.lang = lang;
  const en = lang === 'en';
  const pdf = 'final/TON-SBT-Report-' + lang.toUpperCase() + '.pdf';
  for (const entry of labels) entry.node.textContent = entry[lang];
  document.title = en ? enTitle : 'Исследование SBT в TON Society';
  document.querySelector('#report').href = pdf;
  document.querySelector('#scenarios').href = pdf + '#page=3';
  for (const link of document.querySelectorAll('[data-atlas]')) link.href = en ? 'map.html' : 'map.html?lang=ru';
  for (const link of document.querySelectorAll('[data-tab],[data-route]')) {
    const target = new URL(link.href);
    if (!en) target.searchParams.set('lang', 'ru');
    link.href = target.href;
  }
  document.dispatchEvent(new Event('langchange'));
  language.querySelector('span').textContent = lang.toUpperCase();
  language.setAttribute('aria-label', en ? 'Переключить на русский' : 'Switch to English');
  language.title = language.getAttribute('aria-label');
  document.querySelector('.research').setAttribute('aria-label', en ? 'Research pages' : 'Страницы исследования');
}

language.addEventListener('click', () => {
  const lang = page.lang === 'ru' ? 'en' : 'ru';
  const url = new URL(location.href);
  if (lang === 'ru') url.searchParams.set('lang', 'ru');
  else url.searchParams.delete('lang');
  location.href = url;
});
setLanguage(new URLSearchParams(location.search).get('lang') === 'ru' ? 'ru' : 'en');
language.hidden = false;

// 36 views of the same model, rendered in Blender. Load them only on interaction.
const mark = document.querySelector('.ton-mark');
const poster = mark.querySelector('img');
const canvas = mark.querySelector('canvas');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const views = new Image();
const center = 18;
let current = center;
let target = center;
let frame = 0;

function turn() {
  frame = 0;
  if (reducedMotion.matches) current = target = center;
  const step = Math.sign(target - current) * Math.ceil(Math.abs(target - current) * .16);
  current += step;
  const resting = current === center && target === center;
  if (!resting) {
    const context = canvas.getContext('2d');
    if (!context) return;
    const size = canvas.width;
    context.clearRect(0, 0, size, size);
    context.drawImage(views, (current % 6) * size, Math.floor(current / 6) * size,
      size, size, 0, 0, size, size);
  }
  canvas.hidden = resting;
  poster.hidden = !resting;
  if (current !== target) frame = requestAnimationFrame(turn);
}

function aim(angle) {
  target = angle;
  if (views.naturalWidth && !frame) frame = requestAnimationFrame(turn);
}

function orient(event) {
  if (reducedMotion.matches || navigator.connection?.saveData) return;
  if (!views.src) views.src = 'site/angles.webp';
  const box = mark.getBoundingClientRect();
  const x = (event.clientX - box.left) / box.width;
  aim(Math.max(0, Math.min(35, Math.round(x * 35))));
}
views.onload = () => aim(target);
mark.addEventListener('pointermove', orient);
mark.addEventListener('pointerdown', orient);
for (const event of ['pointerleave', 'pointercancel', 'pointerup']) {
  mark.addEventListener(event, () => aim(center));
}
reducedMotion.addEventListener('change', () => aim(center));
