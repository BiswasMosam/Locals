// Sixteen invented products behind invented categories (study/replications-2.md 3.6), after the unfamiliar site of Galletta,
// Henry, McCoy and Polak (2006).
//   a: two levels of four links    b: four levels of two
// The wide version's categories are the narrow one's second level, as Kiger (1984) and later studies made theirs, so a
// product sits under a name it has in both. The names say nothing about what is inside, on purpose.
const NARROW = [
  ['Novo', [
    ['Belcor', [['Amsel', ['Arvido', 'Cassol']], ['Dorvik', ['Erleta', 'Fenwar']]]],
    ['Ostix', [['Lumane', ['Gravix', 'Hollen']], ['Pettra', ['Irvana', 'Jostik']]]],
  ]],
  ['Tarrin', [
    ['Quenda', [['Sorvane', ['Kelmar', 'Lorvex']], ['Ulmet', ['Mirado', 'Nostal']]]],
    ['Rivane', [['Vexley', ['Ormund', 'Pravia']], ['Zintra', ['Rostav', 'Selkin']]]],
  ]],
];
const flat = n => (typeof n === 'string' ? [n] : n[1].flatMap(flat));
const WIDE = NARROW.flatMap(n => n[1]).map(n => [n[0], flat(n)]);
const PRODUCTS = WIDE.flatMap(flat);
const price = p => 640 + PRODUCTS.indexOf(p) * 35;
const FIND = ['Hollen', 'Mirado', 'Arvido', 'Selkin'];  // one under each of the four names, at four different places in it

function catalogue(version) {
  Bench.start('menu-depth', version);
  const path = (Q.get('path') || '').split('.').filter(Boolean).map(Number);
  let links = version === 'a' ? WIDE : NARROW, here = null;
  for (const i of path) { here = links[i]; links = typeof here === 'string' ? null : here[1]; }
  const home = path.length ? el('p', {}, el('a', { href: at(), on: () => Bench.log('home') }, 'Home')) : null;
  if (here && !links) {
    const right = here === FIND[turn(FIND.length)];
    Bench.log('product', { name: here, ok: right });
    if (right) Bench.log('finished');
    return page(here, home, el('p', {}, `Price: ${price(here)} rupees`), right ? el('p', {}, 'You can stop here.') : null);
  }
  page(here ? here[0] + ' products' : 'Kontor shop', home,
    el('div', { className: 'stack' }, ...links.map((n, i) => el('a', { href: at({ path: [...path, i].join('.') }) }, typeof n === 'string' ? n : n[0] + ' products'))));
}
