// A whole privacy policy, and a one-screen summary that links to it (study/replications-2.md 3.7), after McDonald, Reeder,
// Kelley and Cranor (2009).
//   a: the full policy    b: the summary, with a link to the same full policy
// The summary has something on the subject of every question and the answer to none. Larkway and its facts are invented.
const FULL = [
  ['About this policy', [
    'This policy explains how Larkway collects, uses and protects details about the people who shop with us. It covers our website, our app and any order that you place by telephone. It does not cover the websites of other companies, even where we link to them.',
    'When we say "we" or "Larkway" we mean the company that runs this shop. When we say "you" we mean anyone who visits, opens an account or places an order.',
  ]],
  ['What we collect', [
    'We collect the details that you give us. These include your name, your address, your email, your telephone number and anything that you write to us in a message or a review.',
    'We also collect details about how you use the shop, such as the pages you look at, the things you search for, the kind of device you are using and the time of your visit. This is done automatically by our servers.',
    'We do not keep your full card number. Payments are handled by our bank, which tells us only whether a payment went through and the last four digits of the card that was used.',
  ]],
  ['Who can have an account', [
    'You must be 16 to open an account. We may ask for proof if we have a reason to doubt it. If we learn that an account was opened by someone younger we will close it, cancel any open orders and remove the details that were given to us.',
    'Each account is for one person. Please do not share your password, and tell us at once if you think that somebody else has used your account.',
  ]],
  ['How we use your details', [
    'We use your details to send your orders, to answer your questions and to keep your account safe. We may also use them to work out which products are popular and to decide what to stock next season.',
    'If you have agreed to it, we will send you news about offers. Every message of this kind has a link at the bottom that stops them, and stopping them does not affect your orders or your account in any way.',
  ]],
  ['Who we share them with', [
    'Tarn Couriers get your address for each delivery. They are allowed to use it only for that delivery and have to remove it once the parcel has been handed over or returned to our warehouse.',
    'We share details with the police or a court when the law says that we must. We check every request, give only what was asked for, and tell you about it unless the law forbids us to do so.',
    'We do not sell your details to anyone, and we do not let advertisers see who you are or what you have bought from us.',
  ]],
  ['How long we keep them', [
    'We keep your address for 12 months after closing. That is counted from the day your account is closed, and it lets us deal with returns and repairs. After that it is removed from our records and, within a few weeks, from our backups as well.',
    'Records of payments are kept for longer, because tax rules ask for it. They are held separately from the rest of your details and can be opened only by our accounts team.',
  ]],
  ['Your choices', [
    'Write us a letter to get your data. Include your name and the email that you used, and sign it, so that we know it is really you. We will send everything that we hold about you, free of charge.',
    'You can correct a mistake in your details at any time from your account page. If something there cannot be changed, tell us and we will put it right for you.',
  ]],
  ['Keeping details safe', [
    'Our servers are kept in locked buildings and everything sent between you and the shop is scrambled on the way. Only staff who need your details for their work can see them, and they are trained every year.',
    'No system is perfect. If your details are ever lost or stolen we will tell you quickly, explain what happened and say what you can do about it.',
  ]],
  ['Changes to this policy', [
    'We may change this policy from time to time. When a change is important we will tell you by email before it starts, so that you can decide whether you still want to keep your account with us.',
  ]],
];
const SHORT = [
  ['What we collect', 'The details you give us, and how you use the shop. Children need an adult\'s help to shop here.'],
  ['How we use it', 'To send your orders, answer your questions and keep your account safe.'],
  ['Who we share it with', 'A delivery company gets your address. We never sell your details.'],
  ['How long we keep it', 'Your address is removed some time after you close your account.'],
  ['Your choices', 'You can ask for a copy of your data. You can stop our offers at any time.'],
];
const NONE = 'It does not say';
const QUESTIONS = [
  [['3 months', '12 months', '5 years', NONE], '12 months'],
  [['Pellow Post', 'Tarn Couriers', 'Larkway\'s own vans', NONE], 'Tarn Couriers'],
  [['By telephone', 'By email', 'By letter', NONE], 'By letter'],
  [['13', '16', '18', NONE], '16'],
];

function policy(version) {
  Bench.start('layered', version);
  document.body.classList.add('policy');
  if (version === 'b' && Q.get('p') !== 'full') {
    page('Larkway privacy summary', ...SHORT.flatMap(([h, t]) => [el('h2', {}, h), el('p', {}, t)]),
      el('p', {}, el('a', { href: at({ p: 'full' }), on: () => Bench.log('full') }, 'Full privacy policy')));
  } else {
    page('Larkway privacy policy', ...FULL.flatMap(([h, ts]) => [el('h2', {}, h), ...ts.map(t => el('p', {}, t))]));
  }
  answers(...QUESTIONS[turn(QUESTIONS.length)]);
}
