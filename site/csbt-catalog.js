(() => {
const directory = document.getElementById('csbt-directory');
if (!directory || !window.csbtCollections) return;
const $ = id => document.getElementById('reg-' + id);
const cols = window.csbtCollections;
const ru = new URLSearchParams(location.search).get('lang') === 'ru';
const t = (en, russian) => ru ? russian : en;
const num = n => n.toLocaleString(ru ? 'ru' : 'en', {useGrouping: 'always'});
function element(tag, text) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  return node;
}
const filters = {all: () => true, overlap: r => r[4] !== null, only: r => r[4] === null,
  flag: r => !!r[6], one: r => r[3] === 1, small: r => r[3] <= 10, missing: r => !r[2]};
let matches = [], page = 0;
const perPage = 10;
const sortMatches = tableSort.directory($('rows').closest('table'), $('sort'), [
  {up:'id', down:'id-down', read:r=>r[0]},
  {up:'name', down:'name-down', read:r=>r[2] || null},
  {up:'small', down:'big', read:r=>r[3]},
  {up:'onchain-up', down:'onchain', read:r=>r[4]},
  {up:'estimate-up', down:'estimate', read:r=>window.csbtEstimates[r[0]]},
], query);
function query() {
  const term = $('search').value.trim().toLowerCase();
  const url = new URL(location.href);
  if ($('filter').value === 'all') url.searchParams.delete('filter');
  else url.searchParams.set('filter', $('filter').value);
  if (!document.getElementById('registry').hidden && url.href !== location.href) history.replaceState(null, '', url);
  matches = cols.filter(r => filters[$('filter').value](r) &&
    (!term || r[1].toLowerCase().includes(term) || r[2].toLowerCase().includes(term) || String(r[0]) === term));
  sortMatches(matches);
  page = 0;
  list();
}
function list() {
  const start = page * perPage, end = Math.min(start + perPage, matches.length);
  $('rows').replaceChildren(...matches.slice(start, end).flatMap(r => {
    const [id, addr, name, csbt, holders, badges, reason] = r;
    const tr = element('tr');
    const title = element('td', name || t('Untitled', 'Без названия'));
    if (reason) title.append(element('small', reason === 'test' ? t('Possible test', 'Возможный тест') : t('Placeholder title', 'Шаблонное название')));
    const link = element('a', addr.slice(0, 7) + '…' + addr.slice(-6) + ' ↗');
    link.href = 'https://getgems.io/collection/' + addr;
    link.title = addr;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    title.append(link);
    tr.append(element('td', id), title, element('td', num(csbt)));
    const onchain = element('td');
    if (holders === null) {
      onchain.textContent = '—';
    } else if (badges === holders) {
      onchain.textContent = num(holders);
    } else {
      onchain.append(element('span', num(holders) + ' / '), element('strong', num(badges)));
    }
    if (badges > holders) {
      onchain.title = t('Repeated badge for one holder', 'Повторный выпуск одному владельцу');
    }
    tr.append(onchain, element('td', num(window.csbtEstimates[id])));
    return [tr];
  }));
  $('range').textContent = matches.length ? num(start + 1) + '–' + num(end) + t(' of ', ' из ') + num(matches.length) :
    t('No matches. Check the filters.', 'Нет совпадений. Проверьте фильтры.');
  $('prev').disabled = page === 0;
  $('next').disabled = end === matches.length;
  $('csv').disabled = !matches.length;
}
$('filter').onchange = $('sort').onchange = $('search').oninput = query;
$('prev').onclick = () => {page--; list()};
$('next').onclick = () => {page++; list()};
$('csv').onclick = () => {
  const escape = value => {
    let s = String(value);
    if (/^\s*[=+@-]/.test(s)) s = "'" + s;
    return '"' + s.replaceAll('"', '""') + '"';
  };
  const content = ['collection_id,address,title,registry_holders,onchain_holders,onchain_badges,review,estimated_csbt',
    ...matches.map(r => [...r,window.csbtEstimates[r[0]]].map(v => v === null ? '' : v).map(escape).join(','))];
  const a = element('a');
  a.href = URL.createObjectURL(new Blob(['\ufeff' + content.join('\r\n')], {type: 'text/csv;charset=utf-8'}));
  a.download = 'csbt-' + $('filter').value + '.csv';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
};
$('search').placeholder = t('Name, ID or collection address', 'Название, ID или адрес');
for (const [id, label] of Object.entries({
  search: $('search').placeholder, filter: t('Filter collections', 'Фильтр коллекций'), sort: t('Sort by', 'Сортировка'),
  csv: t('Export matches to CSV', 'Скачать результаты в CSV'), prev: t('Previous page', 'Предыдущая страница'), next: t('Next page', 'Следующая страница')
})) $(id).setAttribute('aria-label', label);
const queryFilter = !document.getElementById('registry').hidden && new URLSearchParams(location.search).get('filter');
if (Object.hasOwn(filters, queryFilter)) $('filter').value = queryFilter;
query();
directory.hidden = false;
})();
