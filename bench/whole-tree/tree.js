// Finding one industry four levels down (study/replications-2.md 3.8), after Zaphiris, Shneiderman and Norman (2002).
//   a: each choice opens a page with only the next level, and a trail back at the top
//   b: one page; each choice opens its next level underneath, in place, and everything else stays in the list; what is
//      open is bold, and choosing it again closes it
// Both hold the same tree, about the size of the study's: 6, 20, 140 and 459 names (industries.js).
const name = n => (typeof n === 'string' ? n : n[0]);
const under = path => path.reduce((list, i) => list[i][1], INDUSTRIES);
const node = path => under(path.slice(0, -1))[path[path.length - 1]];
// Workers are invented, the same for an industry every time.
const workers = path => (1200 + (path.reduce((s, i) => s * 13 + i + 1, 7) % 970) * 100).toLocaleString('en');

function tree(version) {
  Bench.start('whole-tree', version);
  const path = (Q.get('path') || '').split('.').filter(Boolean).map(Number);
  const target = TARGETS[turn(TARGETS.length)].join('.');
  const trail = () => el('p', { className: 'trail' }, el('a', { href: at() }, 'All industries'),
    ...(version === 'a' ? path.slice(0, -1).flatMap((_, i) => [' > ', el('a', { href: at({ path: path.slice(0, i + 1).join('.') }) }, name(node(path.slice(0, i + 1))))]) : []));

  if (path.length === 4) {  // an industry's own page
    const right = path.join('.') === target;
    Bench.log('industry', { name: node(path), ok: right });
    if (right) Bench.log('finished');
    return page(node(path), trail(), el('p', {}, `${workers(path)} people work in this industry.`),
      right ? el('p', {}, 'You can stop here.') : null);
  }
  if (version === 'a') return page(path.length ? name(node(path)) : 'All industries', path.length ? trail() : null,
    el('div', { className: 'stack tree' }, ...under(path).map((n, i) => el('a', { href: at({ path: [...path, i].join('.') }),
      on: () => Bench.log('choice', { path: [...path, i].join('.'), on: target.startsWith([...path, i].join('.') + '.') || target === [...path, i].join('.') }) }, name(n)))));

  const open = new Set(keep.get('open', []));
  const draw = () => {
    const rows = [];
    const list = (nodes, above) => nodes.forEach((n, i) => {
      const here = [...above, i], key = here.join('.');
      const log = () => Bench.log('choice', { path: key, on: target === key || target.startsWith(key + '.'), closed: open.has(key) });
      rows.push(here.length === 4 ? el('a', { href: at({ path: key }), className: 'level3', on: log }, n)
        : el('a', { href: '#', className: `level${above.length}${open.has(key) ? ' active' : ''}`, on: e => {
          e.preventDefault();
          log();
          open.has(key) ? open.delete(key) : open.add(key);
          keep.set('open', [...open]);
          draw();
        } }, n[0]));
      if (here.length < 4 && open.has(key)) list(n[1], here);
    });
    list(INDUSTRIES, []);
    const y = scrollY;
    page('All industries', el('div', { className: 'stack tree' }, ...rows));
    scrollTo(0, y);
  };
  draw();
}
