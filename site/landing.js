const page = document.documentElement;
if (location.hash === '#claimers') document.getElementById('claimers').open = true;
const nav = document.querySelector('#nav');
const menu = document.querySelector('.menu');
const language = document.querySelector('.language');
const labels = Array.from(document.querySelectorAll('[data-ru]'), node => ({
  node, en: node.textContent, ru: node.dataset.ru,
}));
const enTitle = document.title;
const switcher = document.querySelector('.switch');
const series = Array.from(document.querySelectorAll('.bars li'), li => ({
  li,
  values: [Number(li.querySelector('b').textContent.replace(/[,\s]/g, '')), Number(li.dataset.sbt)],
}));
const buttons = [...switcher.querySelectorAll('button')];

function showDistribution(index) {
  const max = Math.max(...series.map(row => row.values[index]));
  const formatter = new Intl.NumberFormat(page.lang, {useGrouping: 'always'});
  for (const {li, values} of series) {
    li.querySelector('b').textContent = formatter.format(values[index]);
    li.querySelector('i').style.setProperty('--size', (values[index] / max * 100) + '%');
  }
  buttons.forEach((button, i) => button.setAttribute('aria-pressed', i === index));
  document.querySelector('.bars').setAttribute('aria-label', buttons[index].textContent);
}

function setLanguage(lang) {
  page.lang = lang;
  const en = lang === 'en';
  const pdf = 'final/TON-SBT-Report-' + lang.toUpperCase() + '.pdf';
  for (const entry of labels) entry.node.textContent = entry[lang];
  document.title = en ? enTitle : 'Бейджи SBT в сети TON — независимое исследование';
  document.querySelector('#report').href = pdf;
  document.querySelector('#scenarios').href = pdf + '#page=3';
  for (const link of document.querySelectorAll('[data-atlas]')) link.href = en ? 'map.html' : 'map.html?lang=ru';
  for (const link of document.querySelectorAll('[data-csbt]')) link.href = en ? 'csbt.html' : 'csbt.html?lang=ru';
  document.querySelector('[data-history]').href = en ? 'timeline.html' : 'timeline.html?lang=ru';
  document.dispatchEvent(new Event('langchange'));
  language.querySelector('span').textContent = lang.toUpperCase();
  language.setAttribute('aria-label', en ? 'Переключить на русский' : 'Switch to English');
  language.title = language.getAttribute('aria-label');
  nav.setAttribute('aria-label', en ? 'Navigation' : 'Навигация');
  menu.setAttribute('aria-label', en ? 'Menu' : 'Меню');
  showDistribution(buttons.findIndex(b => b.getAttribute('aria-pressed') === 'true'));
}

function toggleMenu(open) {
  nav.classList.toggle('open', open);
  menu.setAttribute('aria-expanded', open);
  if (open) nav.querySelector('a').focus({preventScroll: true});
}
menu.addEventListener('click', () => toggleMenu(!nav.classList.contains('open')));
document.addEventListener('click', e => {
  if (!menu.contains(e.target)) toggleMenu(false);
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && nav.classList.contains('open')) {
    toggleMenu(false);
    menu.focus();
  }
});
document.addEventListener('focusin', e => {
  if (!nav.contains(e.target) && !menu.contains(e.target)) toggleMenu(false);
});
language.addEventListener('click', () => {
  const lang = page.lang === 'ru' ? 'en' : 'ru';
  setLanguage(lang);
  const url = new URL(location.href);
  if (lang === 'ru') url.searchParams.set('lang', 'ru');
  else url.searchParams.delete('lang');
  history.replaceState(null, '', url);
});
buttons.forEach((button, index) => button.addEventListener('click', () => showDistribution(index)));
setLanguage(new URLSearchParams(location.search).get('lang') === 'ru' ? 'ru' : 'en');
language.hidden = switcher.hidden = menu.hidden = false;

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
