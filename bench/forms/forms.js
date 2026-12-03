// Sign-up forms for two experiments, after Seckler et al. (2014):
//   rules-first (study/replications.md 3.7): the username and password rules said beside the fields (a), or only in
//     the error after Create account (b). The errors themselves are the same in both.
//   error-place (3.8): a form taller than a laptop screen whose errors appear beside each field (a), or as one block at
//     the top of the form (b). The page stays where it is after Create account, as a form checked in the page does.
// Every press of Create account is logged with what the form held, so a resubmission with nothing changed can be counted.

function field(form, { id, label, type = 'text', rule = '', help = '' }) {
  const wrap = document.createElement('div');
  wrap.className = 'field';
  wrap.dataset.field = id;
  wrap.innerHTML = `<label for="f-${id}">${label}${rule ? ` <span class="rule">(${rule})</span>` : ''}</label>`
    + `<input type="${type}" id="f-${id}" name="${id}" autocomplete="off">`
    + (help ? `<p class="note">${help}</p>` : '');
  form.append(wrap);
  return wrap;
}

function values(form) {
  const out = {};
  for (const el of form.elements) if (el.name) out[el.name] = el.type === 'checkbox' ? el.checked : el.value;
  return out;
}

function clearErrors(form) {
  form.querySelectorAll('.error, .errors').forEach(e => e.remove());
  form.querySelectorAll('.bad').forEach(e => e.classList.remove('bad'));
}

function welcome(main) {
  main.innerHTML = '<p class="done">Your account is ready. Welcome to City Daily.</p>';
  Bench.log('finished', {});
}

const USERNAME = { test: v => /^[A-Za-z0-9]{6,12}$/.test(v), rule: '6 to 12 letters or numbers' };
const PASSWORD = { test: v => /^(?=.*\d)\S{8,16}$/.test(v), rule: '8 to 16 characters, at least one number' };
const EMAIL = v => /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v.trim());

function rulesFirst(exp, version) {
  Bench.start(exp, version);
  const main = document.querySelector('main');
  main.insertAdjacentHTML('beforeend', '<h1>Create your free account</h1><p>Read every story on City Daily for free.</p>');
  const form = document.createElement('form');
  form.noValidate = true;
  main.append(form);
  const stated = version === 'a';
  field(form, { id: 'name', label: 'Full name' });
  field(form, { id: 'email', label: 'Email', type: 'email' });
  field(form, { id: 'username', label: 'Username', rule: stated ? USERNAME.rule : '' });
  field(form, { id: 'password', label: 'Password', type: 'password', rule: stated ? PASSWORD.rule : '' });
  form.insertAdjacentHTML('beforeend', '<button type="submit">Create account</button>');
  let tries = 0;
  form.addEventListener('submit', e => {
    e.preventDefault();
    clearErrors(form);
    const v = values(form);
    const errors = {};
    if (!v.name.trim()) errors.name = 'Full name: please write your name.';
    if (!EMAIL(v.email)) errors.email = 'Email: this does not look like an email address.';
    if (!USERNAME.test(v.username)) errors.username = `Username: use ${USERNAME.rule}.`;
    if (!PASSWORD.test(v.password)) errors.password = `Password: use ${PASSWORD.rule}.`;
    tries++;
    const rule = ['username', 'password'].filter(k => errors[k]);
    Bench.log('submit', { try: tries, ok: !Object.keys(errors).length, errors: Object.keys(errors), rule_errors: rule, values: v });
    if (!Object.keys(errors).length) return welcome(main);
    for (const [k, msg] of Object.entries(errors)) {
      const wrap = form.querySelector(`[data-field="${k}"]`);
      wrap.classList.add('bad');
      wrap.insertAdjacentHTML('beforeend', `<p class="error" role="alert">${msg}</p>`);
    }
  });
}

function errorPlace(exp, version) {
  Bench.start(exp, version);
  const main = document.querySelector('main');
  main.insertAdjacentHTML('beforeend',
    '<div class="masthead">City Daily</div>'
    + '<h1>Create your free account</h1>'
    + '<p>With an account you can read every story, save stories for later and get the morning headlines by email. '
    + 'We will never share your details. You can close your account at any time from your settings.</p>');
  const form = document.createElement('form');
  form.noValidate = true;
  main.append(form);
  const top = document.createElement('div');
  top.className = 'top-of-form';
  form.append(top);
  form.insertAdjacentHTML('beforeend', '<h2>Your details</h2>');
  field(form, { id: 'name', label: 'First name', help: 'As you would like us to greet you in our emails.' });
  field(form, { id: 'email', label: 'Email', type: 'email', help: 'We send a link here to confirm your account.' });
  field(form, { id: 'birth', label: 'Date of birth', help: 'You must be 16 or older to have an account.' });
  form.insertAdjacentHTML('beforeend', '<h2>Your password</h2>');
  field(form, { id: 'password', label: 'Password', type: 'password', help: 'At least 6 characters. Keep it to yourself.' });
  form.insertAdjacentHTML('beforeend',
    '<div class="field" data-field="terms"><label class="tick"><input type="checkbox" name="terms"> I accept the terms of use</label></div>'
    + '<button type="submit">Create account</button>');
  main.insertAdjacentHTML('beforeend', '<footer class="foot"><p>City Daily is the news site of the city, written by reporters who live here.</p>'
    + '<p>About us · Contact · Advertise with us · Terms of use · Privacy</p><p>Help: if you already have an account, sign in from the top of any page.</p></footer>');
  let tries = 0;
  form.addEventListener('submit', e => {
    e.preventDefault();
    clearErrors(form);
    const v = values(form);
    const errors = {};
    if (!v.name.trim()) errors.name = 'First name: please write your first name.';
    if (!EMAIL(v.email)) errors.email = 'Email: this does not look like an email address.';
    if (!/^\d{2}\.\d{2}\.\d{4}$/.test(v.birth.trim())) errors.birth = 'Date of birth: write it as dd.mm.yyyy, for example 21.06.1985.';
    if (v.password.length < 6) errors.password = 'Password: use at least 6 characters.';
    if (!v.terms) errors.terms = 'Terms of use: please tick the box to accept them.';
    tries++;
    Bench.log('submit', { try: tries, ok: !Object.keys(errors).length, errors: Object.keys(errors), values: v });
    if (!Object.keys(errors).length) return welcome(main);
    if (version === 'a') {
      for (const [k, msg] of Object.entries(errors)) {
        const wrap = form.querySelector(`[data-field="${k}"]`);
        wrap.classList.add('bad');
        wrap.insertAdjacentHTML('beforeend', `<p class="error" role="alert">&#9888; ${msg}</p>`);
      }
    } else {
      top.innerHTML = '<div class="errors" role="alert"><p>Please correct the following:</p><ul>'
        + Object.values(errors).map(m => `<li>${m}</li>`).join('') + '</ul></div>';
    }
  });
}
