// Percentages that must add up to 100 (study/replications-2.md 3.4), after Conrad, Couper, Tourangeau and Galesic (2005).
//   a: a Total line that adds up as they type
//   b: the same boxes without it
// In both, a first answer that does not add up is sent back once, and the second is taken as it is, as in the study.
// The study shuffled the kinds of use and kept "other" last; here the first four move round by one a turn.
const USES = ['Email', 'News', 'Shopping', 'Videos and music'];

function total(version) {
  Bench.start('running-total', version);
  const t = turn(USES.length), uses = [...USES.slice(t), ...USES.slice(0, t), 'Everything else'];
  const boxes = uses.map((u, i) => el('input', { id: 'u' + i, type: 'text', inputMode: 'numeric', autocomplete: 'off', className: 'percent' }));
  const number = v => (v.trim() === '' ? 0 : Number(v.replace('%', '').trim()));  // an empty box counts as nothing, words do not count
  const sum = () => boxes.reduce((s, b) => s + number(b.value), 0);
  const line = el('p', { role: 'status', className: 'total' });
  const show = () => { const s = sum(); line.textContent = `Total: ${Number.isNaN(s) ? 'only numbers can be added' : s + '%'}`; };
  boxes.forEach(b => b.addEventListener('input', show));
  show();
  const wrong = el('p', { className: 'error', role: 'alert' });
  let sent = 0;
  page('Your time online', el('p', {}, 'What percentage goes to each? They must add up to 100.'), wrong,
    ...uses.map((u, i) => el('div', { className: 'use' }, el('label', { htmlFor: 'u' + i }, u), boxes[i])),
    version === 'a' ? line : null,
    el('div', { className: 'row' }, el('button', { on: () => {
      const ok = sum() === 100;
      Bench.log('submit', { ok, sum: sum(), values: boxes.map(b => b.value) });
      if (!ok && !sent++) { wrong.textContent = 'Your answers do not add up to 100%. Please change them so that they do.'; scrollTo(0, 0); return; }
      finished('Thank you, your answers are in.');
    } }, 'Next')));
}
