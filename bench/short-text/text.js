// A travel page at full length and at about half the words (study/replications-2.md 3.5), after Morkes and Nielsen (1997).
//   a: the short page    b: the full page
// One text, so the facts, their order, the headings and the boastful style cannot drift apart: a sentence or a whole
// paragraph that starts with ~ is only on the full page. Kelara and everything in it are invented.
const TEXT = [
  ['Welcome to Kelara', [
    ['Kelara is the most beautiful corner of the coast.', 'Its golden beaches and proud old towns win the heart of every visitor.', 'Writers have run out of words for it, painters have run out of blue, and people who came for a weekend have been known to stay for the rest of their lives.'],
    ['~There is truly something for everyone here, from the tiniest traveller to the grandest grandparent, and no two days are ever the same.', '~Whether you dream of sunlit walks, splendid suppers or simply doing nothing at all in magnificent surroundings, Kelara has been waiting for you.'],
  ]],
  ['The coast', [
    ['The sands at Merrin Bay run on for miles.', 'They are widely called the finest in the country.', '~The water is as clear as glass, the breeze is always gentle, and the sunsets are so spectacular that strangers have been seen to applaud them.'],
    ['Climb 214 steps to the Point Sorrel lighthouse.', 'The unforgettable view from the top is worth every one.', 'On a fine morning the whole glittering coastline lies at your feet like a map drawn by a generous hand, and brave visitors say they can feel the great tower hum in the wind.'],
  ]],
  ['The towns', [
    ['Old Denby is a treasure from another age.', 'Its crooked lanes and famous clock tower delight everyone.', '~Every doorway seems to hide a story, every window box overflows with flowers, and the townspeople are rightly proud of having changed almost nothing in three hundred years.'],
    ['Thursday is market day in Old Denby.', 'The square fills with the best cheese, bread and honey anywhere.', 'Arrive hungry, for the stallholders are famously generous with their samples, and nobody has ever been known to leave this marvellous occasion with an empty basket or an empty stomach.'],
    ['~Nearby Tolland is every bit as charming, with its handsome harbour, its celebrated brass band and a row of painted cottages that must be among the most photographed in the world.'],
  ]],
  ['The hills', [
    ['The Arden Hills are a walker\'s paradise.', 'Splendid paths lead past waterfalls and ancient oaks.', '~Gentle enough for a family stroll and grand enough for the most seasoned adventurer, they reward every step with yet another breathtaking view that no photograph could ever do justice.'],
    ['~Birdwatchers will be in heaven, for the skies above these noble hills are alive with wings from the first light of spring to the last golden days of autumn.'],
  ]],
  ['The islands', [
    ['Take the 40 minute ferry to Marrow Island.', 'The crossing is a joy, and dolphins often join in.', 'Stand at the rail with the wind in your hair, a hot drink in your hand and the spray on your face, and you will understand at once why the islanders would never live anywhere else.'],
    ['~Once ashore, the island\'s secret coves, friendly seals and legendary tea room make it the kind of place that people talk about for years after they have gone home.'],
  ]],
  ['Food and drink', [
    ['Kelara\'s kitchens are the envy of the region.', 'Fresh fish and warm welcomes are served all day.', '~From humble harbour cafes to candlelit dining rooms, our remarkable cooks turn the gifts of sea and soil into dishes that visitors describe, quite seriously, as life changing.'],
    ['~Do leave room for the plum cake, made to a recipe so treasured that it is said to be known by only two people, who are never allowed to travel in the same boat.'],
  ]],
  ['The lake', [
    ['At 62 metres deep, Lake Osmere is magnificent.', 'Its still, dark water mirrors the hills perfectly.', 'Legend speaks of a silver bell that rings from the bottom on midsummer night, and although no one can quite agree on who has heard it, everyone agrees that the lake casts a spell.'],
    ['~Hire a little wooden boat, pack a generous picnic and let an entire glorious afternoon drift by, as happy visitors have been doing here for well over a century.'],
  ]],
  ['Come and see', [
    ['Kelara is waiting to amaze you.', 'Come once, and you will surely come again.', '~Our helpful guides, comfortable hotels and world class welcome will make sure that your stay is nothing less than perfect from the very first moment to the last.'],
  ]],
];
// Each question's right answer is one number or day, in the first words of its own paragraph above.
const QUESTIONS = [
  [['96', '148', '214', '302'], '214'],
  [['Monday', 'Tuesday', 'Thursday', 'Saturday'], 'Thursday'],
  [['15 minutes', '25 minutes', '40 minutes', '90 minutes'], '40 minutes'],
  [['18 metres', '35 metres', '62 metres', '110 metres'], '62 metres'],
];

function travel(version) {
  Bench.start('short-text', version);
  document.body.classList.add('reading');
  const says = p => p.filter(s => version === 'b' || !s.startsWith('~')).map(s => s.replace('~', '')).join(' ');
  page('', ...TEXT.flatMap(([heading, paras], i) => [el(i ? 'h2' : 'h1', {}, heading), ...paras.map(says).filter(Boolean).map(t => el('p', {}, t))]));
  answers(...QUESTIONS[turn(QUESTIONS.length)]);
}
