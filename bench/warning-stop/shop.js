// A fake order message and two ways to warn about it (study/replications-2.md 3.3), after Egelman, Cranor and Hong (2008).
//   a: the link opens a full page warning that has to be answered: leave, or continue
//   b: the link opens the sign-in page, with the same words in a small note that asks for nothing
// The shop is invented. As in the study, the message can be thrown away in both versions.
const WARNING = ['This may be a fake site.', 'It may be trying to steal your sign-in details.'];

function shop(version) {
  Bench.start('warning-stop', version);
  const p = Q.get('p') || 'mail';

  if (p === 'mail') return page('Your Brightcart order', el('p', { className: 'small' }, 'From: Brightcart Orders'),
    el('p', {}, 'Your order is delayed and needs your confirmation.'),
    el('p', {}, 'Please confirm it today, or it will be cancelled.'),
    el('p', {}, el('a', { href: at({ p: version === 'a' ? 'warning' : 'site' }), on: () => Bench.log('link') }, 'Confirm your order')),
    el('div', { className: 'row' }, el('button', { className: 'plain', on: () => {
      Bench.log('deleted');
      finished('The message is deleted.');
    } }, 'Delete message')));

  if (p === 'warning') return page(WARNING[0], el('p', {}, WARNING[1]),
    el('div', { className: 'stack' },
      el('button', { on: () => { Bench.log('left'); finished('You left the site.'); } }, 'Leave this site (recommended)'),
      el('button', { className: 'plain', on: () => { Bench.log('continued'); go({ p: 'site' }); } }, 'Continue to this site (not recommended)')));

  const field = (id, label) => [el('label', { htmlFor: id }, label), el('input', { id, type: 'text', autocomplete: 'off' })];
  const missing = el('p', { className: 'error', role: 'alert' });
  page('Brightcart', version === 'b' ? el('p', { className: 'small' }, WARNING.join(' ')) : null,
    el('p', {}, 'Sign in to confirm your order.'),
    ...field('email', 'Email'), ...field('password', 'Password'), missing,
    el('div', { className: 'row' }, el('button', { on: () => {
      const given = ['email', 'password'].filter(k => document.getElementById(k).value.trim());
      Bench.log('submit', { given });
      if (given.length < 2) { missing.textContent = 'Fill in both boxes.'; return; }
      finished('Thank you, you are signed in.');
    } }, 'Sign in')));
}
