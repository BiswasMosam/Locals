// Four searches for a word with several meanings, as in the study, each with twenty results: five groups of four,
// title and summary wording the same in both versions. The pages are invented; target is the one that answers the story.
const SEARCHES = [
  { word: 'jaguar', target: 'What a wild jaguar eats', groups: [
    ['Animals', [['What a wild jaguar eats', 'Deer, fish and turtles: the jaguar\'s daily food.'], ['Jaguar or leopard?', 'How to tell the two big cats apart.'], ['Where jaguars live', 'A map of the forests that still have them.'], ['Saving the jaguar', 'How one village protects its big cats.']]],
    ['Cars', [['Jaguar saloons, old and new', 'Sixty years of cars in pictures.'], ['Used Jaguar price guide', 'What to pay for an older car.'], ['Jaguar owners\' club', 'Meetings, drives and spare parts.'], ['Repairing a Jaguar gearbox', 'A workshop guide with drawings.']]],
    ['Sport', [['Jaguars win at home', 'Report and score from Sunday\'s match.'], ['Jaguars season tickets', 'Prices and seats for next season.'], ['Jaguars training camp', 'The new players and their coach.'], ['Jaguars team history', 'Every season since the club began.']]],
    ['Music', [['The Jaguars on tour', 'Dates and places for the band.'], ['Jaguar guitar review', 'How the classic guitar sounds today.'], ['Jaguar Sun, the album', 'All eleven songs, with the words.'], ['Guitar strings for a Jaguar', 'Which thickness suits the short neck.']]],
    ['Computing', [['The Jaguar games console', 'A short history of the machine.'], ['Jaguar console games list', 'Every game made for it, by year.'], ['Jaguar, the supercomputer', 'How fast it was, and what replaced it.'], ['Mending a Jaguar console', 'Fixing the power and the sound.']]],
  ] },
  { word: 'mercury', target: 'How long is a day on Mercury?', groups: [
    ['Space', [['How long is a day on Mercury?', 'One day there lasts many of ours.'], ['Seeing Mercury at dusk', 'When and where to look this month.'], ['Probes sent to Mercury', 'What each spacecraft found.'], ['Craters of Mercury', 'Photographs from close up.']]],
    ['Health', [['Mercury in fish', 'Which fish to eat less often.'], ['If a thermometer breaks', 'How to clean up the mercury safely.'], ['Mercury in old fillings', 'What dentists say about them now.'], ['Signs of mercury poisoning', 'When to see a doctor.']]],
    ['Chemistry', [['Mercury, the liquid metal', 'Why it does not go solid in a room.'], ['Mercury in the periodic table', 'Its number, weight and neighbours.'], ['How mercury is mined', 'From red rock to silver drops.'], ['Mercury barometers', 'How they measure the weather.']]],
    ['Music', [['Mercury prize winners', 'The albums that won, by year.'], ['Singing like Mercury', 'A voice teacher explains his range.'], ['Mercury Lounge this week', 'Who is playing, and when.'], ['Mercury Records, a history', 'The label and its early stars.']]],
    ['Myths', [['Mercury, messenger of the gods', 'The story of his winged shoes.'], ['Mercury and Hermes', 'Why one god has two names.'], ['Temples to Mercury', 'Where the Romans built them.'], ['Mercury in paintings', 'How artists showed the god.']]],
  ] },
  { word: 'python', target: 'How to feed a pet python', groups: [
    ['Computing', [['Learn Python in a weekend', 'A first course with small exercises.'], ['Python download page', 'The newest version for your computer.'], ['Sorting a list in Python', 'Two ways, with examples.'], ['Python jobs near you', 'Who is hiring programmers now.']]],
    ['Pets', [['How to feed a pet python', 'What to give it, and how often.'], ['Choosing a tank for a python', 'Size, heat and light.'], ['Is a python a good pet?', 'What to think about before you buy.'], ['When a python sheds its skin', 'What is normal and what is not.']]],
    ['Wildlife', [['The longest python ever found', 'Who measured it, and where.'], ['Pythons of Asia', 'Seven kinds and where they live.'], ['Pythons in the wetlands', 'How an escaped snake spread.'], ['How a python hunts', 'It waits, then it squeezes.']]],
    ['Comedy', [['Python sketches, ranked', 'Fans vote on fifty favourites.'], ['The Python films', 'A guide to all of them.'], ['Python on stage', 'Tickets for the musical.'], ['Python quotes', 'The lines everyone remembers.']]],
    ['Theme parks', [['Riding the Python', 'A review of the double loop coaster.'], ['Python coaster opening hours', 'When the ride is open this week.'], ['How tall for the Python ride?', 'The height rule for children.'], ['Building the Python coaster', 'How the steel went up in a winter.']]],
  ] },
  { word: 'apollo', target: 'Apollo theatre seating plan', groups: [
    ['Space', [['Apollo missions in order', 'Every flight, with its crew.'], ['What Apollo brought back', 'The moon rocks and where they are.'], ['The Apollo computer', 'How little memory it had.'], ['Apollo landing sites', 'A map of all six.']]],
    ['Myths', [['Apollo, god of the sun', 'His family and his stories.'], ['Apollo and Daphne', 'Why she turned into a tree.'], ['The temple of Apollo', 'Visiting the ruins at Delphi.'], ['Apollo\'s lyre', 'How the god got his instrument.']]],
    ['Theatre', [['Apollo theatre seating plan', 'See which seats have the best view.'], ['On at the Apollo tonight', 'Plays and concerts this week.'], ['Getting to the Apollo', 'Buses, trains and parking.'], ['The Apollo\'s first hundred years', 'The stars who played there.']]],
    ['Health', [['Apollo clinic opening hours', 'When the doctors are in.'], ['Book a test at Apollo', 'Blood tests and scans.'], ['Apollo pharmacy near you', 'Shops open late.'], ['Working at Apollo hospital', 'Jobs for nurses and staff.']]],
    ['Butterflies', [['The apollo butterfly', 'A white wing with red spots.'], ['Where the apollo flies', 'Mountain meadows in summer.'], ['Drawing an apollo', 'A lesson in six steps.'], ['Why the apollo is rare', 'What is happening to its meadows.']]],
  ] },
];
