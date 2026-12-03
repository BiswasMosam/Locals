// Small against large tap targets (study/replications.md 3.3), after Parhi, Karlson and Bederson (2006): tap the square
// marked x in a block of nine with no gaps between them, the block moving around the screen between trials. Both
// versions use the same positions; only the size of a square differs (57 or 23 CSS px: 9.6 or 3.8 mm).
//
// One change from the study, on purpose: no Start button before each trial. In the study, Start fixed how far the thumb
// travelled to the target. A local's slip does not depend on travel (town/limits.py: it lands on the nearest control),
// so Start measured nothing here, and on the first real runs (4 Dec) it confused the locals: the study's people had 45
// practice trials, a local has none.
//
// A run does a few trials (?trials=, default 6, starting at ?from=, default 1), not all ten: a local's patience is
// counted in steps. The bench rotates ?from= across runs.
const TRIALS = [ // [row of the screen, column of the screen, which of the nine squares is x]
  [0, 0, 4], [1, 2, 0], [2, 1, 7], [0, 2, 5], [1, 0, 2],
  [2, 2, 1], [0, 1, 8], [1, 1, 3], [2, 0, 6], [1, 2, 4],
];
const OTHERS = 'abcdefgh';

function tapSize(exp, version, size) {
  Bench.start(exp, version, { size });
  const say = document.getElementById('say');
  const block = document.getElementById('block');
  const side = size * 3;
  const q = new URLSearchParams(location.search);
  const count = Math.max(1, +q.get('trials') || 6), first = Math.max(1, +q.get('from') || 1) - 1;
  let n = 0;

  function trial() {
    if (n >= count) {
      block.hidden = true;
      say.textContent = 'All the trials are done. Thank you.';
      say.className = 'done';
      Bench.log('finished', { trials: n });
      return;
    }
    const [row, col, x] = TRIALS[(first + n) % TRIALS.length];
    const W = innerWidth, H = innerHeight;
    block.style.left = Math.round([16, (W - side) / 2, W - side - 16][col]) + 'px';
    block.style.top = Math.round([150, (H - side) / 2, H - side - 40][row]) + 'px';
    block.innerHTML = '';
    let k = 0;
    for (let i = 0; i < 9; i++) {
      const b = document.createElement('button');
      b.className = 'sq';
      b.style.width = b.style.height = size + 'px';
      b.style.fontSize = Math.round(size * 0.5) + 'px';
      b.textContent = i === x ? 'x' : OTHERS[k++];
      b.addEventListener('click', () => {
        Bench.log('tap', { trial: n + 1, position: (first + n) % TRIALS.length + 1, meant: 'x', hit: b.textContent, ok: b.textContent === 'x' });
        n++;
        trial();
      });
      block.append(b);
    }
    say.textContent = `Trial ${n + 1} of ${count}: tap the square marked x.`;
  }
  trial();
}
