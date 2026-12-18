// A short ballot (study/replications-2.md 3.1), after Greene, Byrne and Goggin (2013).
//   a: one contest a screen, Next to the following one, then a review, then Record vote
//   b: a main page with every contest as a link; Record vote can be reached from every screen
// As in the study, going to the Record vote screen does not cast the ballot; its button does.
const CONTESTS = [
  { id: 'treasurer', name: 'Treasurer', people: ['Meena Rao', 'Farid Khan', 'Joseph Dias'] },
  { id: 'secretary', name: 'Secretary', people: ['Anil Shah', 'Lata More', 'Peter Gomes'] },
];
const SLATES = [['Farid Khan', 'Lata More'], ['Joseph Dias', 'Anil Shah'], ['Meena Rao', 'Peter Gomes'], ['Farid Khan', 'Anil Shah']];

function ballot(version) {
  Bench.start('ballot', version);
  const votes = keep.get('votes', {});
  const p = Q.get('p') || (version === 'a' ? '0' : 'main');
  const record = version === 'b' ? el('button', { className: 'plain', on: () => go({ p: 'record' }) }, 'Go to Record vote') : null;
  const list = () => el('div', { className: 'stack' }, ...CONTESTS.map((c, i) =>
    el('a', { href: at({ p: i }) }, `${c.name}: ${votes[c.id] || 'no choice yet'}`)));

  if (p === 'main') return page('Society election', el('p', {}, 'Choose a post to vote for.'), list(), el('div', { className: 'row' }, record));
  if (p === 'review') return page('Review your choices', el('p', {}, 'To change one, choose the post.'), list(),
    el('div', { className: 'row' }, el('button', { on: () => go({ p: 'record' }) }, 'Next')));
  if (p === 'record') return page('Record vote', el('p', {}, 'Once recorded, your vote cannot be changed.'),
    el('div', { className: 'row' },
      el('button', { className: 'plain', on: () => go({ p: version === 'a' ? 'review' : 'main' }) }, version === 'a' ? 'Back' : 'Back to main page'),
      el('button', { on: () => {
        const slate = SLATES[turn(SLATES.length)];
        Bench.log('recorded', { votes, blank: CONTESTS.filter(c => !votes[c.id]).length, of: CONTESTS.length,
          wrong: CONTESTS.filter((c, i) => votes[c.id] && votes[c.id] !== slate[i]).length });
        finished('Your vote is recorded. Thank you.');
      } }, 'Record vote')));

  const i = +p, c = CONTESTS[i];
  const choose = name => { votes[c.id] = name; keep.set('votes', votes); Bench.log('choice', { contest: c.id, name }); draw(); };
  const draw = () => page(c.name, el('p', {}, 'Vote for one.'),
    el('div', { className: 'stack' }, ...c.people.map(n => el('button', { className: 'choice' + (votes[c.id] === n ? ' active' : ''), on: () => choose(n) }, n))),
    version === 'a'
      ? el('div', { className: 'row' }, i ? el('button', { className: 'plain', on: () => go({ p: i - 1 }) }, 'Back') : null,
        el('button', { on: () => go({ p: i + 1 < CONTESTS.length ? i + 1 : 'review' }) }, 'Next'))
      : el('div', { className: 'row' }, el('button', { on: () => go({ p: 'main' }) }, 'Back to main page'), record));
  draw();
}
