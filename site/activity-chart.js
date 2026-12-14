(() => {
  const data = window.activityMonthly;
  const chart = document.getElementById('activity-chart');
  if (!data || !chart) return;
  const t = (en, rus) => document.documentElement.lang === 'ru' ? rus : en;
  const num = n => n.toLocaleString(document.documentElement.lang, {useGrouping: 'always'});
  const colors = ['#e5484d', '#3fb68b', '#4f8ff7', '#8b93a7'];
  const max = Math.max(...data.map(r => r[1] + r[2] + r[3] + r[4]));
  function draw() {
    const labels = [
      t('SBT claims', 'Клеймы SBT'),
      t('Outgoing non-claim', 'Исходящие не-клейм'),
      t('Incoming plain TON', 'Входящие plain TON'),
      t('Notifications / other', 'Уведомления/прочие')
    ];
    chart.replaceChildren();
    data.forEach(row => {
      const month = row[0], vals = row.slice(1);
      const col = document.createElement('div');
      col.className = 'act-col';
      const total = vals.reduce((a, b) => a + b, 0);
      col.title = month + ' · ' + num(total) + ' — ' + labels.map((label, i) => label + ': ' + num(vals[i])).join('; ');
      for (let i = 3; i >= 0; i--) {
        const seg = document.createElement('div');
        seg.style.height = (vals[i] / max * 100) + '%';
        seg.style.background = colors[i];
        col.append(seg);
      }
      chart.append(col);
    });
    const axis = document.getElementById('activity-axis');
    if (axis) {
      axis.replaceChildren();
      const marks = [[0, data[0][0]], [3, '2022-01'], [15, '2023-01'], [27, '2024-01'], [39, '2025-01'], [51, '2026-01'], [62, data[62][0]]];
      marks.forEach(([i, label]) => {
        const s = document.createElement('span');
        s.textContent = label;
        s.style.left = (i / (data.length - 1) * 100) + '%';
        if (i === data.length - 1) s.style.transform = 'translateX(-100%)';
        if (i === 0) s.style.transform = 'none';
        axis.append(s);
      });
    }
    chart.setAttribute('aria-label', t(
      'Monthly messages by type, November 2021 to December 2026 plus January 2020. Peak in September 2024 with 3,857,436 messages.',
      'Сообщения по месяцам по типам, с ноября 2021 по декабрь 2026, плюс январь 2020. Пик — сентябрь 2024: 3 857 436 сообщений.'));
  }
  draw();
  document.addEventListener('langchange', draw);
})();
