// Twenty search results, grouped or in one list (study/replications-2.md 3.2), after Dumais, Cutrell and Chen (2001).
//   a: under five category names, the best two of each shown, "More in" a category for its other two
//   b: one list in rank order, ten shown, "More results" for the other ten
// The same results, titles and summaries in both (data.js). The right page is 3rd, 8th, 13th or 18th of the twenty; the
// order of the other nineteen is shuffled once, the same for everyone.
const PLACES = [3, 8, 13, 18];

function ranked(search, place) {
  const all = search.groups.flatMap(([group, items]) => items.map(([title, text]) => ({ group, title, text })));
  const target = all.find(r => r.title === search.target);
  const rest = all.filter(r => r !== target);
  let x = 2001 + place;  // a small fixed random sequence, so every run sees the same order
  const next = n => { x = (x * 48271) % 2147483647; return x % n; };
  for (let i = rest.length - 1; i > 0; i--) { const j = next(i + 1); [rest[i], rest[j]] = [rest[j], rest[i]]; }
  rest.splice(place - 1, 0, target);
  return rest;
}

function results(version) {
  Bench.start('grouped-results', version);
  const t = turn(SEARCHES.length), search = SEARCHES[t], list = ranked(search, PLACES[t]);

  if (Q.get('open')) {
    const r = list[+Q.get('open') - 1], right = r.title === search.target;
    Bench.log('opened', { place: +Q.get('open'), group: r.group, ok: right });
    if (right) Bench.log('finished');
    return page(r.title, el('p', {}, r.text), right ? el('p', {}, 'You can stop here.') : el('p', {}, el('a', { href: at() }, 'Back to the results')));
  }

  const result = r => el('div', { className: 'result' }, el('a', { href: at({ open: list.indexOf(r) + 1 }) }, r.title), el('p', {}, r.text));
  const more = (key, label) => el('a', { href: '#', className: 'more', on: e => {
    e.preventDefault();
    Bench.log('more', { key });
    keep.set('more', [...keep.get('more', []), key]);
    draw();
  } }, label);
  const draw = () => {
    const opened = keep.get('more', []), y = scrollY, kids = [];
    if (version === 'b') {
      kids.push(...list.slice(0, opened.length ? 20 : 10).map(result), opened.length ? null : more('all', 'More results'));
    } else {
      for (const group of new Set(list.map(r => r.group))) {  // in the order of each group's best result
        const of = list.filter(r => r.group === group), all = opened.includes(group);
        kids.push(el('h2', {}, group), ...(all ? of : of.slice(0, 2)).map(result), all ? null : more(group, `More in ${group}`));
      }
    }
    page(`Results for "${search.word}"`, ...kids);
    scrollTo(0, y);
  };
  draw();
}
