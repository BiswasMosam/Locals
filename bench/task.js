// Shared by the second eight (study/replications-2.md): where a page is, which turn this run takes, and how it ends.
// Every state of a page has its own address (?from=, ?p=), so a local's "back" works as it does on any site.
const Q = new URLSearchParams(location.search);
// Which of an experiment's n questions this run asks. The question itself is in the card's story (tasks/bench/).
const turn = n => ((parseInt(Q.get('from')) || 1) - 1) % n;

function el(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k === 'on') e.addEventListener('click', v);
    else if (k in e) e[k] = v;
    else e.setAttribute(k, v);
  }
  e.append(...kids.filter(k => k !== null && k !== undefined));
  return e;
}

// The same page in another state, keeping this run's turn.
const at = (params = {}) => `${location.pathname}?${new URLSearchParams({ from: Q.get('from') || 1, ...params })}`;
const go = params => { location.href = at(params); };

// What the page has to remember between its states, for this tab only.
const keep = {
  get: (k, other) => JSON.parse(sessionStorage.getItem('keep-' + k) ?? JSON.stringify(other)),
  set: (k, v) => sessionStorage.setItem('keep-' + k, JSON.stringify(v)),
};

function page(title, ...kids) {
  const main = el('main', {}, title ? el('h1', {}, title) : null, ...kids);
  document.querySelectorAll('main').forEach(m => m.remove());
  document.body.prepend(main);
  return main;
}

// The end of a run, the same words whatever they did: never whether it was right. (Where the task is to find a page, the
// right page itself says "You can stop here.")
function finished(words, data = {}) {
  Bench.log('finished', data);
  document.querySelectorAll('.answers').forEach(a => a.remove());
  page('', el('p', { className: 'done' }, words), el('p', {}, 'You can stop here.'));
  scrollTo(0, 0);
}

// Choices that stay in view at the bottom of the window while the text scrolls.
function answers(choices, right) {
  document.body.classList.add('has-answers');
  document.body.append(el('div', { className: 'answers' }, el('strong', {}, 'Your answer:'),
    ...choices.map(c => el('button', { on: () => {
      Bench.log('answer', { value: c, ok: c === right });
      finished('Thank you, your answer is in.');
    } }, c))));
}
