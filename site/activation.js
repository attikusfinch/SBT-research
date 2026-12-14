(() => {
const $ = id => document.getElementById(id);
const trees = window.activationTrees;
if (!trees || !$('tree')) return;
const t = (en, rus) => document.documentElement.lang === 'ru' ? rus : en;
const num = n => n.toLocaleString(document.documentElement.lang, {useGrouping: 'always'});
let networks = [], pos = 0;
function draw() {
  const id = networks[pos], parents = trees[id];
  const children = parents.map(() => []), depths = [0], slots = [];
  parents.forEach((p, i) => { if (i) { children[p].push(i); depths[i] = depths[p] + 1; } });
  let leaves = 0;
  function visit(i) {
    const kids = children[i];
    kids.forEach(visit);
    slots[i] = kids.length ? (slots[kids[0]] + slots[kids[kids.length - 1]]) / 2 : leaves++;
  }
  visit(0);
  const depth = Math.max(...depths);
  const points = parents.map((_, i) => depth === 1 && parents.length > 3 ?
    (i === 0 ? [250, 140] : [250 + 202 * Math.cos(2 * Math.PI * i / leaves), 140 + 110 * Math.sin(2 * Math.PI * i / leaves)]) :
    [42 + 416 * depths[i] / depth, leaves === 1 ? 140 : 12 + 256 * slots[i] / (leaves - 1)]);
  const tree = $('tree');
  tree.replaceChildren();
  function add(type, props) {
    const shape = document.createElementNS('http://www.w3.org/2000/svg', type);
    Object.entries(props).forEach(([k, v]) => shape.setAttribute(k, v));
    tree.append(shape);
  }
  points.forEach(([x, y], i) => {
    if (!i) return;
    const [a, b] = points[parents[i]];
    add('line', {x1: a, y1: b, x2: x, y2: y, stroke: '#386b96', 'stroke-width': 1.8});
  });
  points.forEach(([cx, cy], i) => add('circle', {cx, cy, r: i ? Math.min(9, 115 / leaves) : 11, fill: i ? '#24b5ff' : '#77edd0'}));
  const count = num(parents.length);
  $('caption').textContent = t('Network ', 'Сеть ') + num(id + 1) + ' · ' + t('Addresses ', 'Адресов ') + count + ' · ' + num(pos + 1) + ' / ' + num(networks.length);
  tree.setAttribute('aria-label', $('caption').textContent);
  $('back').disabled = !pos;
  $('forward').disabled = pos === networks.length - 1;
}
$('size').onchange = () => {
  const min = Number($('size').value);
  networks = trees.map((_, i) => i).filter(i => trees[i].length >= min && trees[i].length <= ({0: 30, 2: 2, 3: 5, 6: 10, 11: 30})[min]);
  pos = 0;
  draw();
};
$('back').onclick = () => { pos--; draw(); };
$('forward').onclick = () => { pos++; draw(); };
function localize() {
  for (const [id, label] of Object.entries({
    size: t('Addresses per network', 'Адресов в сети'),
    back: t('Previous network', 'Предыдущая сеть'), forward: t('Next network', 'Следующая сеть')
  })) $(id).setAttribute('aria-label', label);
  draw();
}
$('size').onchange();
localize();
document.addEventListener('langchange', localize);
$('net').hidden = false;
})();
