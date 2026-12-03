// Date fields (study/replications.md 3.4, 3.5 and 3.6), after Bargas-Avila et al. (2011): copy five given dates, one per
// screen, then Next. Four ways to enter a date, as in the study:
//   dropdowns: Day, Month and Year drop-downs (years 1900 to 2007), starting at 01, 01, 1900
//   beside:    one text box with "dd.mm.yyyy" to its left
//   inside:    one text box with "dd.mm.yyyy" inside it, gone once the box is clicked
//   calendar:  one text box and a calendar button beside it; the calendar has a month, a year and a grid of days
// Next never refuses an entry: the study counted what people entered, it did not correct them.
// A run copies a few of the five dates (?dates=, default 2, starting at ?from=, default 1): a local's patience is
// counted in steps, and five dates through drop-downs are twenty. The bench rotates ?from= across runs.
const DATES = ['17.05.1957', '03.11.1984', '21.12.1963', '08.07.2001', '26.02.1972'];
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const pad = n => String(n).padStart(2, '0');

function judge(given, value) {
  const [d, m, y] = given.split('.').map(Number);
  const right = /^\d{2}\.\d{2}\.\d{4}$/.test(value);
  const p = value.trim().match(/^(\d{1,2})\D+(\d{1,2})\D+(\d{2}|\d{4})$/);
  const sameDate = !!p && +p[1] === d && +p[2] === m && (p[3].length === 4 ? +p[3] === y : +p[3] === y % 100);
  return { wrong_format: !right, wrong_date: !sameDate };
}

function select(label, options, chosen) {
  const wrap = document.createElement('div');
  wrap.className = 'pick';
  const id = 'f-' + label.toLowerCase();
  wrap.innerHTML = `<label for="${id}">${label}</label>`;
  const s = document.createElement('select');
  s.id = id;
  options.forEach(o => s.add(new Option(o, o, false, o === chosen)));
  wrap.append(s);
  return { wrap, s };
}

const years = () => Array.from({ length: 2007 - 1900 + 1 }, (_, i) => String(1900 + i));

function calendarFor(box, onPick) {
  const pop = document.createElement('div');
  pop.className = 'calendar';
  pop.hidden = true;
  const month = document.createElement('select');
  month.setAttribute('aria-label', 'Month');
  MONTHS.forEach((name, i) => month.add(new Option(name, String(i + 1), false, i === 4)));
  const year = document.createElement('select');
  year.setAttribute('aria-label', 'Year');
  years().forEach(y => year.add(new Option(y, y, false, y === '2003')));
  const grid = document.createElement('div');
  grid.className = 'days';
  const draw = () => {
    grid.innerHTML = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map(d => `<span>${d}</span>`).join('');
    const y = +year.value, m = +month.value;
    const blank = (new Date(y, m - 1, 1).getDay() + 6) % 7;
    for (let i = 0; i < blank; i++) grid.append(document.createElement('i'));
    for (let day = 1; day <= new Date(y, m, 0).getDate(); day++) {
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = day;
      b.addEventListener('click', () => {
        box.value = `${pad(day)}.${pad(m)}.${y}`;
        pop.hidden = true;
        onPick();
      });
      grid.append(b);
    }
  };
  month.addEventListener('change', draw);
  year.addEventListener('change', draw);
  const head = document.createElement('div');
  head.className = 'head';
  head.append(month, year);
  pop.append(head, grid);
  draw();
  return pop;
}

function dateEntry(exp, version, mode) {
  Bench.start(exp, version, { mode });
  const main = document.querySelector('main');
  const q = new URLSearchParams(location.search);
  const count = Math.max(1, +q.get('dates') || 2), first = Math.max(1, +q.get('from') || 1) - 1;
  let n = 0;

  function screen() {
    main.innerHTML = '';
    if (n >= count) {
      const p = document.createElement('p');
      p.className = 'done';
      p.textContent = 'All the dates are done. Thank you.';
      main.append(p);
      Bench.log('finished', { dates: n });
      return;
    }
    const given = DATES[(first + n) % DATES.length];
    main.insertAdjacentHTML('beforeend', `<p class="note">Date ${n + 1} of ${count}</p><p class="given">Copy this date: <b>${given}</b></p>`);
    const row = document.createElement('div');
    row.className = 'row';
    main.append(row);
    let read, usedCalendar = false;

    if (mode === 'dropdowns') {
      const d = select('Day', Array.from({ length: 31 }, (_, i) => pad(i + 1)), '01');
      const m = select('Month', Array.from({ length: 12 }, (_, i) => pad(i + 1)), '01');
      const y = select('Year', years(), '1900');
      row.append(d.wrap, m.wrap, y.wrap);
      read = () => `${d.s.value}.${m.s.value}.${y.s.value}`;
    } else {
      const box = document.createElement('input');
      box.type = 'text';
      box.id = 'f-date';
      box.autocomplete = 'off';
      if (mode === 'beside') {
        row.insertAdjacentHTML('beforeend', '<label for="f-date" class="beside">dd.mm.yyyy</label>');
      } else if (mode === 'inside') {
        // As in the study: the format sits inside the box and is gone as soon as the box is clicked.
        box.placeholder = 'dd.mm.yyyy';
        box.addEventListener('focus', () => { box.placeholder = ''; });
      } else {
        row.insertAdjacentHTML('beforeend', '<label for="f-date" class="beside">Date</label>');
      }
      row.append(box);
      if (mode === 'calendar') {
        const open = document.createElement('button');
        open.type = 'button';
        open.className = 'cal';
        open.title = 'Calendar';
        open.innerHTML = '<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><rect x="2" y="4" width="16" height="14" fill="none" stroke="currentColor" stroke-width="2"/><rect x="2" y="4" width="16" height="4"/><rect x="6" y="1" width="2" height="5"/><rect x="12" y="1" width="2" height="5"/></svg>';
        const pop = calendarFor(box, () => { usedCalendar = true; Bench.log('calendar', { date: n + 1 }); });
        open.addEventListener('click', () => { pop.hidden = !pop.hidden; Bench.log('calendar-open', { date: n + 1, open: !pop.hidden }); });
        row.append(open);
        main.append(pop);
      }
      read = () => box.value;
    }

    const next = document.createElement('button');
    next.textContent = 'Next';
    next.className = 'next';
    next.addEventListener('click', () => {
      const value = read();
      Bench.log('entry', { date: n + 1, given, value, mode, calendar: usedCalendar, ...judge(given, value) });
      n++;
      screen();
    });
    main.append(next);
  }
  screen();
}
