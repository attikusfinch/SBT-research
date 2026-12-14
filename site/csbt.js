(() => {
const $ = id => document.getElementById(id);
const {views} = window.csbtData;
const ru = new URLSearchParams(location.search).get('lang') === 'ru';
const loc = ru ? 'ru' : 'en';
const t = (en, russian) => ru ? russian : en;
const format = new Intl.NumberFormat(loc, {useGrouping: 'always'});
const num = n => format.format(n);
const share = (a,b) => (100*a/b).toLocaleString(loc,{maximumFractionDigits:2})+'%';
function element(tag, text) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  return node;
}
const labels = [t('No record','Нет записи'),'0',t('0 < x < 0.1','0 < x < 0,1'),t('0.1 ≤ x < 1','0,1 ≤ x < 1'),'1 ≤ x < 10','≥ 10'];
const colors = ['#8396ac','#bdacff','#5098ec','#31cafb','#64dfc2','#ffd385'];
const intervals = ['1','2–9','10–49','50–99','100–199','200+'];
function stats(){
  const v=views.all;
  for (const id of ['wallets','pairs','collections']) $(id).textContent=num(v[id]);
  $('heavy').textContent=num(v.heavy.wallets);
  const funded=num(v.funded)+' ('+share(v.funded,v.wallets)+')';
  $('summary').textContent=t(funded+' have at least 0.1 GRAM. The chart shows balances in GRAM for the full registry.',
    'Баланс от 0,1 GRAM имеют '+funded+' адресов. На графике показаны балансы в GRAM по всему реестру.');
  const scale=element('div'), legend=element('div');
  scale.className='scale';
  legend.className='legend';
  v.balances.forEach((value,i)=>{
    const bar=element('i'), dot=element('i'), line=element('div'), label=element('span',labels[i]);
    bar.style.background=dot.style.background=colors[i];
    bar.style.width=100*value/v.wallets+'%';
    bar.title=labels[i]+' · '+num(value);
    label.prepend(dot);
    line.append(label,element('b',num(value)),element('small',share(value,v.wallets)));
    scale.append(bar);
    legend.append(line);
  });
  $('bands').replaceChildren(scale,legend);
  $('status').textContent=t('TON Center marked '+num(v.active)+' accounts as active. A missing record leaves the balance and past activity unknown.',
    'По данным TON Center, статус active имеют '+num(v.active)+' аккаунтов. Если запись отсутствует, баланс и история активности неизвестны.');
  const h=v.heavy;
  $('concentration').textContent=t('Addresses with 50+ collections represent '+share(h.wallets,v.wallets)+' of addresses and '+share(h.pairs,v.pairs)+' of pairs. Of these, '+num(h.funded)+' have at least 0.1 GRAM.',
    'У '+share(h.wallets,v.wallets)+' адресов есть 50 и более коллекций. На них приходится '+share(h.pairs,v.pairs)+' всех пар. У '+num(h.funded)+' из них есть хотя бы 0,1 GRAM.');
  const headers=document.querySelectorAll('.breakdown th');
  $('cohorts').replaceChildren(...v.groups.map((g,i)=>{
    const tr=element('tr');
    [intervals[i],num(g.wallets),num(g.active),num(g.balances[0]),num(g.funded),share(g.funded,g.wallets)].forEach((value,j)=>{
      const td=element('td',value);
      td.dataset.label=headers[j].textContent;
      tr.append(td);
    });
    tr.style.setProperty('--pct',100*g.funded/g.wallets+'%');
    return tr;
  }));
}
stats();
tableSort.ranges($('cohorts').closest('table'), (_,i) => {
  const g = views.all.groups[i];
  return [g.wallets, g.active, g.balances[0], g.funded, g.funded/g.wallets];
});
document.querySelector('.breakdown').hidden = false;
})();
