// City Daily: a small news site for the two navigation experiments (study/replications.md 3.1 and 3.2).
// The same six sections, stories and search in every version; only how the section links are shown changes:
//   visible: all six as words in the top bar
//   hidden:  all six behind an icon button named "Menu"
//   combo:   News, Food and Sport as words, the other three behind "More"
const SECTIONS = {
  news: { name: 'News', stories: [
    ['New flyover opens to traffic', 'The flyover over the railway crossing opened on Monday after three years of work. Buses now take the new route in both directions.'],
    ['Ward offices change their hours', 'Ward offices will open at 9 and close at 5 from next month, with a lunch break from 1 to 2.'],
  ] },
  business: { name: 'Business', stories: [
    ['Small shops see a busy festival season', 'Traders in the old market say sales were up on last year, with clothes and sweets selling fastest.'],
    ['A new bank branch near the bus depot', 'The branch opens next week and will have two cash machines open all day and night.'],
  ] },
  sport: { name: 'Sport', stories: [
    ['City under-16 side wins the district final', 'The team won by four wickets in the last over, watched by a full ground.'],
    ['Marathon route announced', 'The city marathon will start at the sea face and end at the sports ground; roads close from 4 in the morning.'],
  ] },
  weather: { name: 'Weather', stories: [
    ['A dry week ahead', 'No rain is expected until Sunday, with days around 33 degrees and cooler nights.'],
    ['Why the mornings are hazy', 'Dust and smoke hang low on still mornings; it clears by noon on most days.'],
  ] },
  food: { name: 'Food', stories: [
    ['The farmers\' market is back', 'The weekly farmers\' market returns to the school ground this Saturday. Gates open at 6:30 am and the stalls stay until noon. Bring your own bags.'],
    ['Three new places for a quick lunch', 'A thali counter, a dosa cart and a juice bar have opened near the station, all under 150 rupees.'],
  ] },
  travel: { name: 'Travel', stories: [
    ['Weekend trains to the hills', 'Two extra trains will run on Saturdays and Sundays until the end of the month, leaving at 7 and 9.'],
    ['The fort reopens after repairs', 'The old fort is open again from 9 to 5, closed on Mondays, with a small fee at the gate.'],
  ] },
};
const ORDER = ['news', 'business', 'sport', 'weather', 'food', 'travel'];
const SHOWN_IN_COMBO = ['news', 'food', 'sport'];

const sectionUrl = key => `/news/section.html?s=${key}`;

function navLink(key) {
  const a = document.createElement('a');
  a.href = sectionUrl(key);
  a.textContent = SECTIONS[key].name;
  a.addEventListener('click', () => Bench.log('nav', { to: key }));
  return a;
}

function menuButton(label, iconOnly, panel) {
  const b = document.createElement('button');
  b.className = iconOnly ? 'burger' : 'more';
  b.setAttribute('aria-expanded', 'false');
  if (iconOnly) {
    b.setAttribute('aria-label', label);
    b.innerHTML = '<svg width="22" height="18" viewBox="0 0 22 18" aria-hidden="true"><rect y="1" width="22" height="2.6"/><rect y="7.7" width="22" height="2.6"/><rect y="14.4" width="22" height="2.6"/></svg>';
  } else {
    b.textContent = label;
  }
  b.addEventListener('click', () => {
    const open = panel.hidden;
    panel.hidden = !open;
    b.setAttribute('aria-expanded', String(open));
    Bench.log('menu', { open });
  });
  return b;
}

function header(nav) {
  const top = document.createElement('header');
  top.className = 'top ' + nav;
  const name = document.createElement('a');
  name.className = 'name';
  name.href = '/news/home.html';
  name.textContent = 'City Daily';
  name.addEventListener('click', () => Bench.log('link', { to: 'home' }));
  top.append(name);

  const panel = document.createElement('nav');
  panel.className = 'panel';
  panel.hidden = true;
  if (nav === 'visible') {
    const bar = document.createElement('nav');
    bar.className = 'bar';
    ORDER.forEach(k => bar.append(navLink(k)));
    top.append(bar);
  } else if (nav === 'combo') {
    const bar = document.createElement('nav');
    bar.className = 'bar';
    SHOWN_IN_COMBO.forEach(k => bar.append(navLink(k)));
    ORDER.filter(k => !SHOWN_IN_COMBO.includes(k)).forEach(k => panel.append(navLink(k)));
    bar.append(menuButton('More', false, panel));
    top.append(bar);
  } else {
    ORDER.forEach(k => panel.append(navLink(k)));
    top.prepend(menuButton('Menu', true, panel));
  }

  const search = document.createElement('form');
  search.className = 'search';
  search.action = '/news/search.html';
  search.innerHTML = '<input type="text" name="q" aria-label="Search" placeholder="Search"><button>Search</button>';
  search.addEventListener('submit', () => Bench.log('search', { q: search.q.value }));
  top.append(search);
  document.body.prepend(panel);
  document.body.prepend(top);
}

function story(key, [title, text], full) {
  const box = document.createElement('article');
  const h = document.createElement('h2');
  if (full) {
    h.textContent = title;
    const p = document.createElement('p');
    p.textContent = text;
    box.append(h, p);
  } else {
    const a = document.createElement('a');
    a.href = sectionUrl(key);
    a.textContent = title;
    a.addEventListener('click', () => Bench.log('link', { to: key }));
    h.append(a);
    const p = document.createElement('p');
    p.className = 'note';
    p.textContent = SECTIONS[key].name;
    box.append(h, p);
  }
  return box;
}

// The home page: the latest from four sections, never the Food section, so the answer is always one page away.
function home(main) {
  const h = document.createElement('h1');
  h.textContent = 'Today in the city';
  main.append(h);
  ['news', 'sport', 'business', 'travel'].forEach(k => main.append(story(k, SECTIONS[k].stories[0], false)));
}

function section(main, key) {
  const s = SECTIONS[key] || SECTIONS.news;
  const h = document.createElement('h1');
  h.textContent = s.name;
  main.append(h);
  s.stories.forEach(st => main.append(story(key, st, true)));
}

// Search results give a story's title and section, never its text, so finding the answer still means opening the section.
function results(main, q) {
  const words = (q || '').toLowerCase().split(/\W+/).filter(w => w.length > 2);
  const h = document.createElement('h1');
  h.textContent = q ? `Results for "${q}"` : 'Search';
  main.append(h);
  let found = 0;
  for (const key of ORDER) {
    for (const st of SECTIONS[key].stories) {
      const hay = (st[0] + ' ' + st[1]).toLowerCase();
      if (words.length && words.some(w => hay.includes(w))) { main.append(story(key, st, false)); found++; }
    }
  }
  if (!found) {
    const p = document.createElement('p');
    p.textContent = 'Nothing found. Try other words.';
    main.append(p);
  }
}

// kind: home, section or search. A first page (a.html, b.html) passes its experiment, version and kind of navigation.
function cityDaily(kind, first) {
  const w = first ? (Bench.start(first.exp, first.version, { nav: first.nav }), Bench.where()) : Bench.page();
  const nav = w.nav || 'visible';
  const main = document.createElement('main');
  document.body.append(main);
  header(nav);
  const q = new URLSearchParams(location.search);
  if (kind === 'section') section(main, q.get('s'));
  else if (kind === 'search') results(main, q.get('q'));
  else home(main);
}
