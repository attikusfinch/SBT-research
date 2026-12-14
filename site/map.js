const $ = selector => document.querySelector(selector);
const field = $('#bubbles');
const search = $('#search');
const group = $('#group');
const step = $('#step');
const labels = Array.from(document.querySelectorAll('[data-ru]'), node => ({
  node, en: node.textContent, ru: node.dataset.ru,
}));
let ru = new URLSearchParams(location.search).get('lang') === 'ru';
let scope = 'all';
let selected, chain, timer;
const tr = (en, russian) => ru ? russian : en;
const plural = (n, one, few, many) => ({one, few, many})[new Intl.PluralRules('ru').select(n)];
const wallets = n => n + ' ' + tr(n === 1 ? 'wallet' : 'wallets', plural(n, 'кошелёк', 'кошелька', 'кошельков'));
const badges = n => n + ' ' + tr(n === 1 ? 'SBT' : 'SBTs', 'SBT');
const stats = n => wallets(n.count) + ' · ' + badges(n.sbt);
const linkedMints = n => tr('Mints linked to transfers · ' + n.linked + ' of ' + n.sbt,
  'Выпуски в цепочках · ' + n.linked + ' из ' + n.sbt);
const isMain = n => n.longest >= 5;

function el(tag, text, className) {
  const node = document.createElement(tag);
  if (text != null) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function svg(tag, attributes) {
  const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
  return node;
}

function localize() {
  const lang = ru ? 'ru' : 'en';
  document.documentElement.lang = lang;
  document.title = tr('Wallet map', 'Карта кошельков') + ' · TON SBT Research';
  for (const label of labels) label.node.textContent = label[lang];
  $('#explore').href = './wallets.html' + (ru ? '?lang=ru' : '');
  $('#home').href = $('#return').href = './index.html' + (ru ? '?lang=ru' : '') + '#networks';
  $('#archive').href = 'draft/TON-SBT-Atlas.html' + (ru ? '' : '#en');
  $('.language span').textContent = lang.toUpperCase();
  search.placeholder = tr('Network, wallet ID or address', 'Сеть, ID кошелька или адрес');
  for (const [selector, label] of [
    ['.language', tr('Переключить на русский', 'Switch to English')],
    ['#return', tr('Overview', 'К обзору')], ['#search', search.placeholder],
    ['#group', tr('Group', 'Группа')], ['#step', tr('Transfer', 'Перевод')],
    ['#prev', tr('Previous transfer', 'Предыдущий перевод')],
    ['#next', tr('Next transfer', 'Следующий перевод')],
  ]) {
    $(selector).setAttribute('aria-label', label);
    $(selector).title = label;
  }
}

// Accept both raw addresses and user-friendly TON addresses with a valid CRC16.
function query() {
  const value = search.value.trim().replace(/^#/, '');
  if (/^[EU]Q[A-Za-z0-9+/_-]{46}$/.test(value)) {
    const bytes = atob(value.replaceAll('-', '+').replaceAll('_', '/'));
    let crc = 0;
    for (const ch of bytes) {
      crc ^= ch.charCodeAt(0) << 8;
      for (let i = 0; i < 8; i++) crc = ((crc << 1) ^ (crc & 32768 ? 0x1021 : 0)) & 65535;
    }
    if (!crc) return '0:' + Array.from(bytes.slice(2, 34), ch =>
      ch.charCodeAt(0).toString(16).padStart(2, '0')).join('');
  }
  return value.toLowerCase();
}

function matches(w, q) {
  return String(w.id) === q || (q.length >= 6 && w.address.toLowerCase().includes(q));
}

function results() {
  const q = query();
  return networks.filter(n => (scope === 'all' || isMain(n) === (scope === 'main')) &&
    (!q || n.id.toLowerCase().startsWith(q) || n.chains.some(c => c.wallets.some(w => matches(w, q))) ||
    n.collections.some(name => name.toLowerCase().includes(q))));
}

// Pack from the centre outwards. Try tangent positions, favouring the long axis.
function pack(items, width, height) {
  const placed = [];
  const ratio = width / height;
  for (const item of [...items].sort((a, b) => b.count - a.count)) {
    const r = Math.sqrt(item.count) + .94;
    let best = Infinity, x = 0, y = 0;
    for (const p of placed) {
      for (let i = 0; i < 72; i++) {
        const angle = i * Math.PI / 36 + .31;
        const u = p.x + (p.r + r) * Math.cos(angle);
        const v = p.y + (p.r + r) * Math.sin(angle);
        const score = (u / ratio) ** 2 + v ** 2;
        if (score >= best || placed.some(c =>
          (c.x - u) ** 2 + (c.y - v) ** 2 < (c.r + r) ** 2 - 1e-6)) continue;
        best = score;
        x = u;
        y = v;
      }
    }
    placed.push({item, x, y, r});
  }
  const min = key => Math.min(...placed.map(p => p[key] - p.r));
  const max = key => Math.max(...placed.map(p => p[key] + p.r));
  const scale = Math.min(width / (max('x') - min('x')), height / (max('y') - min('y')), 30);
  const offset = key => (min(key) + max(key)) / 2;
  const cx = offset('x'), cy = offset('y');
  return placed.map(p => ({
    item: p.item, x: width / 2 + scale * (p.x - cx), y: height / 2 + scale * (p.y - cy),
    size: 2 * (p.r - .32) * scale,
  }));
}

function position(button, x, y, size) {
  Object.assign(button.style, {left: x + 'px', top: y + 'px', width: size + 'px', height: size + 'px'});
}

function cluster(n) {
  const radius = Math.sqrt(n.count) + .62;
  const dots = svg('svg', {viewBox: [-radius, -radius, 2 * radius, 2 * radius].join(' '), 'aria-hidden': true});
  dots.append(svg('circle', {class: 'halo', r: radius}));
  for (let i = 0; i < n.count; i++) {
    const angle = i * 2.399963 + n.count;
    const d = Math.sqrt(i + .5) * .93;
    dots.append(svg('circle', {class: 'dot', cx: d * Math.cos(angle), cy: d * Math.sin(angle), r: .57}));
  }
  return dots;
}

function highlight(n) {
  for (const b of document.querySelectorAll('[data-id]')) b.classList.toggle('lit', b.dataset.id === n?.id);
  $('#hint').textContent = n ? n.id + ' · ' + stats(n) : tr(
    'One dot per wallet. Select a bubble to see transfers.',
    'Точка — кошелёк. Нажмите на круг, чтобы увидеть переводы.');
}

function networkButton(n, row) {
  const b = el('button', null, (row ? 'network-row' : 'network') + (isMain(n) ? '' : ' short'));
  b.dataset.id = n.id;
  b.setAttribute('aria-label', n.id + ' · ' + stats(n));
  if (row) {
    const arrow = svg('svg', {viewBox: '0 0 24 24', 'aria-hidden': true});
    arrow.append(svg('path', {d: 'm9 5 7 7-7 7'}));
    b.append(el('span', n.id), el('small', wallets(n.count)), el('span', badges(n.sbt)), arrow);
  } else b.append(cluster(n));
  b.onpointerenter = b.onfocus = () => highlight(n);
  b.onpointerleave = b.onblur = () => highlight();
  b.onclick = () => openNetwork(n);
  return b;
}

function overview() {
  const items = results();
  const count = items.length;
  const name = tr(count === 1 ? 'network' : 'networks', plural(count, 'сеть', 'сети', 'сетей'));
  const sum = key => items.reduce((total, n) => total + n[key], 0);
  $('#totals').textContent = count + ' ' + name + ' · ' + stats({count: sum('count'), sbt: sum('sbt')});
  if (count) $('#totals').append(el('br'), linkedMints({linked: sum('linked'), sbt: sum('sbt')}));
  $('#empty').hidden = count > 0;
  $('#hint').hidden = !count;
  for (const b of document.querySelectorAll('[data-scope]')) b.setAttribute('aria-pressed', b.dataset.scope === scope);
  $('#list').replaceChildren(...items.map(n => networkButton(n, true)));
  field.replaceChildren(...items.map(n => networkButton(n, false)));
  highlight();
  layout();
}

// Use equal arc lengths so wallets at either end of a wide ellipse stay apart.
function ring(count, width, height, diameter) {
  const rx = (width - diameter - 16) / 2, ry = (height - diameter - 16) / 2;
  const points = [];
  let length = 0;
  for (let i = 0; i <= 720; i++) {
    const angle = i * Math.PI / 360;
    const x = width / 2 + rx * Math.sin(angle), y = height / 2 - ry * Math.cos(angle);
    if (i) length += Math.hypot(x - points[i - 1].x, y - points[i - 1].y);
    points.push({x, y, length});
  }
  return Array.from({length: count}, (_, i) => points.find(p => p.length >= length * i / count));
}

function layout() {
  const {clientWidth: width, clientHeight: height} = field;
  if (!selected) {
    for (const {item, x, y, size} of pack(results(), width, height)) {
      position(field.querySelector('[data-id="' + item.id + '"]'), x, y, size);
    }
    return;
  }
  const count = chain.wallets.length;
  const size = Math.min(72, width / 5, height / 5, Math.max(24, (width + height - 32) / (count + 2)));
  const points = ring(count, width, height, size);
  const coords = new Map();
  chain.wallets.forEach((w, i) => {
    const {x, y} = points[i];
    position($('#w' + w.id), x, y, size);
    coords.set(w.id, {x, y, i});
  });
  const paths = $('.paths');
  paths.replaceChildren();
  // Bend skipped links inwards so a branch never looks like an extra hop.
  for (const link of chain.links) {
    const a = coords.get(link.sender), b = coords.get(link.recipient);
    const dx = b.x - a.x, dy = b.y - a.y;
    const gap = Math.abs(a.i - b.i);
    const bend = count >= 7 && Math.min(gap, count - gap) > 1 ? Math.sign(b.i - a.i) * (count > 10 ? .48 : .18) : 0;
    const cx = (a.x + b.x) / 2, cy = (a.y + b.y) / 2;
    const d = ['M', a.x, a.y, 'Q', cx - dy * bend, cy + dx * bend, b.x, b.y].join(' ');
    paths.append(svg('path', {d, class: 'edge'}));
  }
  const active = paths.children[step.value];
  paths.append(active);
  active.classList.add('active');
  const mid = active.getPointAtLength(active.getTotalLength() / 2);
  const {sender, recipient} = chain.links[step.value];
  const a = coords.get(sender), b = coords.get(recipient);
  const angle = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI;
  const transform = 'translate(' + mid.x + ' ' + mid.y + ') rotate(' + angle + ')';
  paths.append(svg('path', {d: 'M-3 -4L2 0L-3 4', transform, class: 'active'}));
}

function viewer(path, label) {
  const a = el('a', label);
  a.href = 'https://tonviewer.com/' + path;
  a.target = '_blank';
  a.rel = 'noopener';
  return a;
}

function route(id, role, label) {
  const {address, sbt} = chain.wallets.find(w => w.id === id);
  const row = el('div', null, 'route');
  const title = el('span', label + ' #' + id);
  title.prepend(el('i', null, role));
  const link = viewer(address, address.slice(0, 7) + '…' + address.slice(-5));
  link.title = address;
  row.append(title, link, el('small', badges(sbt)));
  return row;
}

function showTransfer(index, updateUrl = true) {
  step.value = index;
  const link = chain.links[step.value];
  const amount = (link.amount / 1e9).toLocaleString(ru ? 'ru' : 'en', {maximumFractionDigits: 9}) + ' TON';
  const date = new Date(link.at * 1000).toLocaleString(ru ? 'ru' : 'en-GB', {
    dateStyle: 'medium', timeStyle: 'medium', timeZone: 'UTC',
  }) + ' UTC';
  const tx = viewer('transaction/' + link.tx, tr('View on Tonviewer ↗', 'Открыть в Tonviewer ↗'));
  tx.className = 'tx';
  $('#payment').replaceChildren(el('strong', amount), el('small', date),
    route(link.sender, 'sender', tr('From', 'От')), route(link.recipient, 'recipient', tr('To', 'Кому')), tx);
  for (const w of chain.wallets) {
    const b = $('#w' + w.id);
    b.classList.toggle('sender', w.id === link.sender);
    b.classList.toggle('recipient', w.id === link.recipient);
  }
  const caption = $('#transfer');
  caption.replaceChildren(el('span', '#' + link.sender, 'from'), ' → ', el('span', '#' + link.recipient, 'to'),
    el('strong', amount));
  $('#progress').textContent = (+step.value + 1) + ' / ' + chain.links.length;
  $('#prev').disabled = step.value === step.min;
  $('#next').disabled = step.value === step.max;
  if ($('#next').disabled) pause();
  layout();
  if (updateUrl) saveTransfer();
}

function saveTransfer() {
  const hash = selected.id + '/' + (+group.value + 1) + '/' + (+step.value + 1);
  if (location.hash !== '#' + hash) history.replaceState(history.state, '', '#' + hash);
}

function pause() {
  clearInterval(timer);
  timer = null;
  $('#play').textContent = tr('Play', 'Пуск');
}

function goTo(index) {
  pause();
  showTransfer(index);
}

function showGroup(groupIndex, index) {
  chain = selected.chains[groupIndex] || selected.chains[0];
  group.value = selected.chains.indexOf(chain);
  step.max = chain.links.length - 1;
  field.replaceChildren(svg('svg', {class: 'paths', 'aria-hidden': true}));
  for (const w of chain.wallets) {
    const b = el('button', w.sbt, 'wallet');
    b.id = 'w' + w.id;
    b.title = '#' + w.id + ' · ' + badges(w.sbt);
    b.setAttribute('aria-label', b.title);
    b.onclick = () => {
      const related = chain.links.flatMap((t, i) => t.sender === w.id || t.recipient === w.id ? [i] : []);
      goTo(related[(related.indexOf(+step.value) + 1) % related.length]);
    };
    field.append(b);
  }
  const caption = el('div');
  caption.id = 'transfer';
  field.classList.toggle('compact', chain.wallets.length < 7);
  field.append(caption);
  $('#hint').textContent = tr('Each circle counts TON Society SBTs in one wallet.', 'В круге — число SBT от TON Society на одном кошельке.');
  goTo(index);
}

function openNetwork(n) {
  const q = query();
  const g = n.chains.findIndex(c => c.wallets.some(w => matches(w, q)));
  const w = n.chains[g]?.wallets.find(w => matches(w, q));
  const i = w ? n.chains[g].links.findIndex(t => t.sender === w.id || t.recipient === w.id) : 0;
  history.pushState({fromMap: true}, '', '#' + n.id + '/' + (Math.max(0, g) + 1) + '/' + (i + 1));
  render();
  $('#back').focus({preventScroll: true});
  if ($('.workspace').getBoundingClientRect().top < 0) $('.workspace').scrollIntoView({block: 'start'});
}

function render() {
  pause();
  const [id, g, i] = location.hash.slice(1).split('/');
  selected = networks.find(n => n.id === id);
  for (const selector of ['#drill', '#controls', '#detail']) $(selector).hidden = !selected;
  $('#filters').hidden = $('#summary').hidden = !!selected;
  field.classList.remove('compact');
  if (!selected) return overview();
  $('#empty').hidden = true;
  $('#hint').hidden = false;
  $('#name').textContent = tr('Network ', 'Сеть ') + id;
  $('#networkId').textContent = id;
  $('#networkId').hidden = selected.chains.length > 1;
  $('#totals').textContent = id + ' · ' + stats(selected);
  const total = selected.chains.reduce((sum, c) => sum + c.links.length, 0);
  $('#counts').textContent = total + ' ' + tr('transfers', plural(total, 'перевод', 'перевода', 'переводов'));
  $('#counts').append(el('br'), linkedMints(selected));
  const collections = $('#collections');
  collections.replaceChildren();
  if (selected.collections.length <= 3) collections.textContent = selected.collections.join(' · ');
  else {
    const more = el('details');
    more.append(el('summary', tr('Collections held', 'Коллекции на кошельках') + ' (' + selected.collections.length + ')'),
      el('p', selected.collections.join(' · ')));
    collections.append(more);
  }
  group.hidden = selected.chains.length === 1;
  group.replaceChildren(...selected.chains.map((c, k) =>
    new Option(tr('Group ', 'Группа ') + (k + 1) + ' · ' + wallets(c.wallets.length), k)));
  showGroup(+g - 1, Number.isInteger(+i) && i > 0 ? +i - 1 : 0);
}

function clearSelection() {
  const url = new URL(location.href);
  url.hash = '';
  history.replaceState(null, '', url);
}

function back() {
  if (history.state?.fromMap) history.back();
  else {
    clearSelection();
    render();
  }
}
$('#back').onclick = back;
window.addEventListener('popstate', () => {
  const prev = selected;
  syncLanguage();
  render();
  if (prev && !selected) field.querySelector('[data-id="' + prev.id + '"]')?.focus({preventScroll: true});
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && selected) back();
});
group.onchange = () => showGroup(+group.value, 0);
step.oninput = () => {
  pause();
  showTransfer(+step.value, false);
};
step.onchange = saveTransfer;
$('#prev').onclick = () => goTo(+step.value - 1);
$('#next').onclick = () => goTo(+step.value + 1);
$('#play').onclick = () => {
  if (timer) return pause();
  if (step.value === step.max) showTransfer(0);
  $('#play').textContent = tr('Pause', 'Пауза');
  timer = setInterval(() => showTransfer(+step.value + 1), 1500);
};
document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });
for (const b of document.querySelectorAll('[data-scope]')) {
  b.onclick = () => {
    scope = b.dataset.scope;
    overview();
  };
}
search.oninput = () => {
  if (selected) clearSelection();
  if (search.value) scope = 'all';
  render();
};
$('form').onsubmit = event => {
  event.preventDefault();
  const found = results();
  if (!selected && found.length === 1) openNetwork(found[0]);
};
function syncLanguage() {
  const url = new URL(location.href);
  if (ru) url.searchParams.set('lang', 'ru');
  else url.searchParams.delete('lang');
  history.replaceState(history.state, '', url);
}
$('.language').onclick = () => {
  ru = !ru;
  syncLanguage();
  localize();
  render();
};
localize();
render();
new ResizeObserver(layout).observe(field);
