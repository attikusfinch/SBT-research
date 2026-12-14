(() => {
  const data = window.activityMonthly;
  const chart = document.getElementById('activity-chart');
  const tooltip = document.getElementById('activity-tooltip');
  if (!data || !chart) return;
  const t = (en, rus) => document.documentElement.lang === 'ru' ? rus : en;
  const num = n => n.toLocaleString(document.documentElement.lang, {useGrouping: 'always'});
  const colors = ['#e5484d', '#3fb68b', '#4f8ff7', '#8b93a7'];
  const max = Math.max(...data.map(r => r[1] + r[2] + r[3] + r[4]));
  const labels = () => [
    t('Claim messages', 'Сообщения о клеймах'),
    t('Outgoing non-claim', 'Исходящие не-клейм'),
    t('Incoming plain TON', 'Входящие plain TON'),
    t('Notifications / other', 'Уведомления/прочие')];
  function position(x, y, col) {
    if (!tooltip) return;
    const r = tooltip.getBoundingClientRect(), pad = 12;
    const rect = col.getBoundingClientRect();
    let left = (x != null ? x : rect.left + rect.width / 2) + 14;
    let top = (y != null ? y : rect.top) + 14;
    if (left + r.width > window.innerWidth - pad) left = (x != null ? x : rect.left + rect.width / 2) - r.width - 14;
    if (top + r.height > window.innerHeight - pad) top = window.innerHeight - r.height - pad;
    left = Math.max(pad, Math.min(left, window.innerWidth - r.width - pad));
    top = Math.max(pad, top);
    tooltip.style.left = left + 'px';
    tooltip.style.top = top + 'px';
  }
  function show(col, row, x, y) {
    if (!tooltip) return;
    const vals = row.slice(1), total = vals.reduce((a, b) => a + b, 0), names = labels();
    tooltip.innerHTML = '<div class="tt-title">' + row[0] + ' · ' + num(total) + '</div>' + names.map((label, k) =>
      '<div class="tt-row"><span><i style="background:' + colors[k] + '"></i>' + label + '</span><b>' + num(vals[k]) + '</b></div>').join('');
    tooltip.hidden = false;
    chart.querySelectorAll('.act-col.active').forEach(c => c.classList.remove('active'));
    col.classList.add('active');
    position(x, y, col);
  }
  function hide() {
    if (tooltip) tooltip.hidden = true;
    chart.querySelectorAll('.act-col.active').forEach(c => c.classList.remove('active'));
  }
  function draw() {
    const names = labels();
    chart.replaceChildren();
    hide();
    data.forEach(row => {
      const month = row[0], vals = row.slice(1);
      const total = vals.reduce((a, b) => a + b, 0);
      const col = document.createElement('div');
      col.className = 'act-col';
      col.tabIndex = 0;
      col.setAttribute('aria-label', month + ' · ' + num(total) + ' — ' + names.map((label, k) => label + ': ' + num(vals[k])).join('; '));
      col.addEventListener('mouseenter', e => show(col, row, e.clientX, e.clientY));
      col.addEventListener('mousemove', e => { if (tooltip && !tooltip.hidden) position(e.clientX, e.clientY, col); });
      col.addEventListener('mouseleave', hide);
      col.addEventListener('click', () => { const r = col.getBoundingClientRect(); show(col, row, r.left + r.width / 2, r.top); });
      col.addEventListener('focus', () => { const r = col.getBoundingClientRect(); show(col, row, r.left + r.width / 2, r.top); });
      col.addEventListener('blur', hide);
      for (let k = 3; k >= 0; k--) {
        const seg = document.createElement('div');
        seg.style.height = (vals[k] / max * 100) + '%';
        seg.style.background = colors[k];
        col.append(seg);
      }
      chart.append(col);
    });
    const axis = document.getElementById('activity-axis');
    if (axis) {
      axis.replaceChildren();
      const marks = [];
      for (let y = 2022; y <= 2026; y++) {
        const k = data.findIndex(r => r[0] === y + '-01');
        if (k >= 0) marks.push([k, String(y)]);
      }
      marks.push([data.length - 1, data[data.length - 1][0]]);
      marks.forEach(([k, label]) => {
        const s = document.createElement('span');
        s.textContent = label;
        s.style.left = (k / (data.length - 1) * 100) + '%';
        if (k === data.length - 1) s.style.transform = 'translateX(-100%)';
        axis.append(s);
      });
    }
    chart.setAttribute('aria-label', t(
      'Monthly messages by type, November 2021 to December 2026 plus January 2020. Hover or focus a column for its breakdown. Peak in September 2024 with 3,857,436 messages.',
      'Сообщения по месяцам по типам, с ноября 2021 по декабрь 2026, плюс январь 2020. Наведите курсор или сфокусируйтесь на столбце, чтобы увидеть разбивку. Пик — сентябрь 2024: 3 857 436 сообщений.'));
  }
  draw();
  document.addEventListener('langchange', draw);
  document.addEventListener('scroll', hide, {passive: true});
})();
