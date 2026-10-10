// Speldata och balans. Alla siffror går att justera här utan att röra spellogiken.

export const RES = ['food', 'wood', 'coal', 'iron'];

export const RES_INFO = {
  food: { name: 'Mat', icon: '🍖' },
  wood: { name: 'Trä', icon: '🪵' },
  coal: { name: 'Kol', icon: '🪨' },
  iron: { name: 'Järn', icon: '⚙️' },
  gems: { name: 'Glödsten', icon: '💎' },
  books: { name: 'Fältböcker', icon: '📘' },
};

export const CFG = {
  eat: 0.08,            // mat per överlevare och sekund
  arriveEvery: 18,      // sekunder mellan nya överlevare
  leaveEvery: 25,       // sekunder mellan att någon lämnar vid svält
  sickRate: 0.0005,     // andel friska som blir sjuka per minusgrad och sekund
  baseHeal: 0.004,      // tillfrisknande per sekund utan sjukstuga
  clinicHeal: 0.02,     // extra tillfrisknande per sjukstugenivå
  firstStorm: 480,
  stormEvery: 900,
  stormWarn: 120,
  stormLen: 120,
  stormMinFurnace: 2,
  offlineCap: 8 * 3600,
  chestEvery: 4 * 3600,
  recruitCost: 50,
  pityAt: 30,           // garanterad legendarisk hjälte senast vid denna dragning
  trainTime: 4,         // sekunder per trupp
  freeSpeedup: 60,      // återstående sekunder som går att snabba upp gratis
  secondBuilderAt: 5,   // ugnsnivå som ger en andra byggare
};

const g = (base, growth, L) => Math.round(base * Math.pow(growth, L));

// cost(L) och time(L) gäller uppgradering från nivå L till L+1.
export const BUILDINGS = {
  furnace: {
    name: 'Ugnen', icon: '🔥', unlock: 0, max: 20,
    desc: 'Stadens hjärta. Ger värme och avgör hur högt allt annat kan byggas.',
    cost: L => ({ wood: g(80, 1.75, L), coal: g(30, 1.75, L), iron: L >= 3 ? g(20, 1.8, L) : 0 }),
    time: L => Math.round(20 * Math.pow(1.75, L)),
  },
  shelter: {
    name: 'Skydd', icon: '🛖', unlock: 1, max: 20,
    desc: 'Varje nivå ger plats åt 3 fler överlevare.',
    cost: L => ({ wood: g(50, 1.6, L), food: g(20, 1.6, L) }),
    time: L => Math.round(6 * Math.pow(1.68, L)),
  },
  hunter: {
    name: 'Jägarstuga', icon: '🏹', unlock: 1, max: 20, produces: 'food', base: 1.0,
    desc: 'Jägare förser staden med mat.',
    cost: L => ({ wood: g(40, 1.6, L) }),
    time: L => Math.round(5 * Math.pow(1.68, L)),
  },
  sawmill: {
    name: 'Sågverk', icon: '🪓', unlock: 1, max: 20, produces: 'wood', base: 1.0,
    desc: 'Huggare samlar ved och virke.',
    cost: L => ({ wood: g(30, 1.6, L), food: g(25, 1.6, L) }),
    time: L => Math.round(5 * Math.pow(1.68, L)),
  },
  coalmine: {
    name: 'Kolgruva', icon: '⛏️', unlock: 1, max: 20, produces: 'coal', base: 0.6,
    desc: 'Kol håller ugnen brinnande.',
    cost: L => ({ wood: g(50, 1.6, L), food: g(30, 1.6, L) }),
    time: L => Math.round(6 * Math.pow(1.68, L)),
  },
  storehouse: {
    name: 'Förråd', icon: '📦', unlock: 1, max: 20,
    desc: 'Höjer hur mycket av varje resurs du kan lagra.',
    cost: L => ({ wood: g(60, 1.7, L), iron: L >= 3 ? g(20, 1.7, L) : 0 }),
    time: L => Math.round(8 * Math.pow(1.68, L)),
  },
  barracks: {
    name: 'Kasern', icon: '⚔️', unlock: 2, max: 20,
    desc: 'Tränar trupper. Varje nivå gör dem 8 % starkare och träningen snabbare.',
    cost: L => ({ wood: g(120, 1.65, L), food: g(80, 1.65, L), iron: L >= 2 ? g(25, 1.7, L) : 0 }),
    time: L => Math.round(10 * Math.pow(1.7, L)),
  },
  clinic: {
    name: 'Sjukstuga', icon: '🏥', unlock: 2, max: 20,
    desc: 'Botar sjuka överlevare snabbare och räddar fler sårade efter strid.',
    cost: L => ({ wood: g(100, 1.6, L), coal: g(40, 1.6, L) }),
    time: L => Math.round(8 * Math.pow(1.68, L)),
  },
  ironmine: {
    name: 'Järngruva', icon: '⚒️', unlock: 3, max: 20, produces: 'iron', base: 0.35,
    desc: 'Järn behövs för avancerade byggen och skyttar.',
    cost: L => ({ wood: g(150, 1.6, L), coal: g(60, 1.6, L) }),
    time: L => Math.round(10 * Math.pow(1.68, L)),
  },
  herohall: {
    name: 'Hjältehall', icon: '⭐', unlock: 4, max: 20,
    desc: 'Rekrytera hjältar. Varje nivå stärker alla hjältars bonus med 5 %.',
    cost: L => ({ wood: g(400, 1.7, L), iron: g(120, 1.7, L), coal: g(150, 1.7, L) }),
    time: L => Math.round(20 * Math.pow(1.7, L)),
  },
};

export const BUILD_ORDER = ['shelter', 'hunter', 'sawmill', 'coalmine', 'storehouse', 'barracks', 'clinic', 'ironmine', 'herohall'];

// Infanteri slår lansiärer, lansiärer slår skyttar, skyttar slår infanteri.
export const TROOPS = {
  inf: { name: 'Infanteri', icon: '🛡️', atk: 3, hp: 14, cost: { food: 12, wood: 6 }, beats: 'lan' },
  lan: { name: 'Lansiärer', icon: '🔱', atk: 5, hp: 9, cost: { food: 10, wood: 10 }, beats: 'mk' },
  mk: { name: 'Skyttar', icon: '🎯', atk: 7, hp: 6, cost: { food: 10, wood: 5, iron: 3 }, beats: 'inf' },
};
export const TROOP_ORDER = ['inf', 'lan', 'mk'];

export const RARITY = {
  c: { name: 'Vanlig', bonus: 0.05, weight: 55, color: '#9fb3c8' },
  r: { name: 'Sällsynt', bonus: 0.10, weight: 30, color: '#4aa3ff' },
  e: { name: 'Episk', bonus: 0.18, weight: 12, color: '#b36bff' },
  l: { name: 'Legendarisk', bonus: 0.28, weight: 3, color: '#ffb12b' },
};

export const HEROES = [
  { id: 'nils', name: 'Nils', title: 'Pälsjägaren', type: 'lan', rarity: 'c', emoji: '🧔', eco: { res: 'food', pct: 0.05 } },
  { id: 'runa', name: 'Runa', title: 'Vedhuggerskan', type: 'inf', rarity: 'c', emoji: '👩', eco: { res: 'wood', pct: 0.05 } },
  { id: 'ivar', name: 'Ivar', title: 'Spejaren', type: 'mk', rarity: 'c', emoji: '🧑' },
  { id: 'sigrid', name: 'Sigrid', title: 'Sköldmön', type: 'inf', rarity: 'r', emoji: '👱‍♀️' },
  { id: 'gorm', name: 'Gorm', title: 'Gruvfogden', type: 'lan', rarity: 'r', emoji: '👨‍🦳', eco: { res: 'coal', pct: 0.08 } },
  { id: 'hedda', name: 'Hedda', title: 'Isbågen', type: 'mk', rarity: 'r', emoji: '🧝‍♀️' },
  { id: 'torvald', name: 'Torvald', title: 'Järnviljan', type: 'inf', rarity: 'e', emoji: '🧙‍♂️', eco: { res: 'iron', pct: 0.08 } },
  { id: 'astrid', name: 'Astrid', title: 'Nordanvinden', type: 'mk', rarity: 'e', emoji: '🧝' },
  { id: 'freja', name: 'Freja', title: 'Glödens väktare', type: 'lan', rarity: 'l', emoji: '👸' },
  { id: 'ylva', name: 'Ylva', title: 'Vargdrottningen', type: 'inf', rarity: 'l', emoji: '🐺' },
];

// Huvuduppdrag som också fungerar som introduktion.
// t: b = byggnad, tr = tränade trupper, st = klarad expedition, pop = överlevare, h = hjältar, storm = stormar
export const QUESTS = [
  { t: 'b', k: 'sawmill', n: 2, r: { wood: 150 } },
  { t: 'b', k: 'hunter', n: 2, r: { food: 150 } },
  { t: 'b', k: 'shelter', n: 2, r: { wood: 200, gems: 10 } },
  { t: 'b', k: 'coalmine', n: 2, r: { coal: 100 } },
  { t: 'b', k: 'furnace', n: 2, r: { gems: 30, coal: 100 } },
  { t: 'b', k: 'barracks', n: 1, r: { food: 300, wood: 200 } },
  { t: 'tr', n: 20, r: { food: 200, wood: 200 } },
  { t: 'st', n: 1, r: { gems: 30 } },
  { t: 'b', k: 'storehouse', n: 2, r: { wood: 300 } },
  { t: 'b', k: 'clinic', n: 1, r: { gems: 20 } },
  { t: 'b', k: 'furnace', n: 3, r: { gems: 50 } },
  { t: 'b', k: 'ironmine', n: 1, r: { iron: 100 } },
  { t: 'pop', n: 12, r: { food: 500, gems: 20 } },
  { t: 'st', n: 3, r: { gems: 40, books: 20 } },
  { t: 'storm', n: 1, r: { gems: 40 } },
  { t: 'b', k: 'furnace', n: 4, r: { gems: 80 } },
  { t: 'b', k: 'herohall', n: 1, r: { gems: 100 } },
  { t: 'h', n: 2, r: { books: 40 } },
  { t: 'st', n: 5, r: { gems: 60 } },
  { t: 'b', k: 'furnace', n: 5, r: { gems: 100 } },
  { t: 'tr', n: 200, r: { gems: 50 } },
  { t: 'b', k: 'furnace', n: 6, r: { gems: 120 } },
];

export const DAILY = [
  { id: 'build', text: 'Starta 2 uppgraderingar', n: 2, r: 10 },
  { id: 'train', text: 'Träna 30 trupper', n: 30, r: 10 },
  { id: 'win', text: 'Vinn 2 expeditioner', n: 2, r: 15 },
  { id: 'chest', text: 'Öppna förrådslådan', n: 1, r: 10 },
  { id: 'recruit', text: 'Rekrytera en hjälte', n: 1, r: 10 },
];
export const DAILY_BONUS = 40;

// Inloggningskalender. Den nollställs aldrig om man missar en dag.
export const LOGIN = [
  { gems: 20 },
  { food: 500, wood: 500 },
  { gems: 30, books: 10 },
  { coal: 400, iron: 150 },
  { gems: 40 },
  { books: 30 },
  { gems: 80 },
];
