'use strict';

// Each table owns its ordering. Headers, selectors and exports use the same state.
const tableSort = (() => {
  function headers(table, onChange, ascendingFirst = []) {
    const ru = document.documentElement.lang === 'ru';
    const cells = Array.from(table.tHead.rows[0].cells);
    const buttons = cells.map((cell, index) => {
      cell.scope = 'col';
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'column-sort';
      const label = document.createElement('span');
      label.textContent = cell.textContent.trim();
      button.append(label);
      cell.replaceChildren(button);
      button.onclick = () => onChange(index, nextDescending(index));
      return button;
    });

    function nextDescending(index) {
      const current = cells[index].getAttribute('aria-sort');
      return current ? current === 'ascending' : !ascendingFirst.includes(index);
    }
    return (column, descending) => {
      cells.forEach((cell, index) => {
        if (index === column) cell.setAttribute('aria-sort', descending ? 'descending' : 'ascending');
        else cell.removeAttribute('aria-sort');
        buttons[index].title = nextDescending(index)
          ? (ru ? 'Сортировать по убыванию' : 'Sort descending')
          : (ru ? 'Сортировать по возрастанию' : 'Sort ascending');
      });
    };
  }

  // Sort the full directory before paging, keeping absent values last in both directions.
  function directory(table, select, columns, query) {
    const collator = new Intl.Collator(document.documentElement.lang, {numeric:true, sensitivity:'base'});
    const sync = headers(table, (index, desc) => {
      select.value = columns[index][desc ? 'down' : 'up'];
      query();
    }, [0, 1]);
    const options = new Map();
    columns.forEach(({up,down,read}, index) => {
      for (const key of [up,down]) {
        const desc = key === down;
        options.set(key, {index,desc,read});
        if (!select.querySelector('option[value="'+key+'"]')) {
          const title = table.tHead.rows[0].cells[index].textContent;
          select.add(new Option(title + (desc ? ' ↓' : ' ↑'), key));
        }
      }
    });
    return rows => {
      const {index,desc,read} = options.get(select.value);
      sync(index, desc);
      rows.sort((a,b) => {
        const x = read(a), y = read(b);
        if (x == null || y == null) return (x == null) - (y == null) || a[0]-b[0];
        const diff = typeof x === 'string' ? collator.compare(x,y) : x-y;
        return (desc ? -diff : diff) || a[0]-b[0];
      });
    };
  }

  // The first column is an ordered range. Keep its original rank, including on ties.
  function ranges(table, values) {
    const body = table.tBodies[0];
    const rows = Array.from(body.rows, (row, rank) => ({
      row, rank, values: [rank, ...values(row,rank)],
    }));
    const sync = headers(table, (column, desc) => {
      rows.sort((a,b) => (desc ? -1 : 1)*(a.values[column]-b.values[column]) || a.rank-b.rank);
      body.replaceChildren(...rows.map(r => r.row));
      sync(column, desc);
    }, [0]);
    sync(0, false);
  }

  return {headers,directory,ranges};
})();

const activityTable = document.querySelector('.act-table');
if (activityTable) {
  tableSort.ranges(activityTable, row => Array.from(row.cells).slice(1)
    .map(cell => Number(cell.textContent.replace(/\s/g,''))));
}
