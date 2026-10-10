// Spellogik utan DOM. Allt tillstånd ligger i ett vanligt objekt som sparas som JSON.
import {
  RES, CFG, BUILDINGS, TROOPS, TROOP_ORDER, RARITY, HEROES, QUESTS, DAILY, DAILY_BONUS, LOGIN,
} from './data.js';

export function newGame(now = Date.now()) {
  return {
    v: 1, time: 0, lastReal: now,
    res: { food: 250, wood: 300, coal: 120, iron: 0 },
    gems: 60, books: 0,
    b: { furnace: 1, shelter: 1, hunter: 1, sawmill: 1, coalmine: 1, storehouse: 1, barracks: 0, clinic: 0, ironmine: 0, herohall: 0 },
    queue: [],
    pop: { healthy: 6, sick: 0 }, arrive: 0, leave: 0,
    boost: false, burning: true, starving: false,
    storm: { nextAt: CFG.firstStorm, active: false, endsAt: 0, sickGain: 0 },
    troops: { inf: 0, lan: 0, mk: 0 }, training: null,
    heroes: {}, pity: 0, freeRecruit: '',
    stage: 1, quest: 0,
    daily: { day: '', c: {}, claimed: {}, bonus: false },
    login: { last: '', idx: 0, pending: false },
    chestAt: 0,
    stats: { trained: 0, wins: 0, storms: 0, built: 0, recruits: 0 },
  };
}

// Fyller i fält som saknas i äldre sparfiler.
export function migrate(s) {
  const fresh = newGame();
  for (const k in fresh) if (s[k] === undefined) s[k] = fresh[k];
  for (const k in fresh.b) if (s.b[k] === undefined) s.b[k] = 0;
  for (const k in fresh.stats) if (s.stats[k] === undefined) s.stats[k] = 0;
  return s;
}

// ---------- Härledda värden ----------

export const popTotal = s => s.pop.healthy + s.pop.sick;
export const popCap = s => 4 + 3 * s.b.shelter;
export const storageCap = s => Math.round(500 * Math.pow(1.75, s.b.storehouse));
export const builders = s => (s.b.furnace >= CFG.secondBuilderAt ? 2 : 1);

export function heat(s) {
  const L = s.b.furnace;
  return 15 + 5 * L + (s.boost ? 15 + 3 * L : 0);
}
export function outside(s) {
  const L = s.b.furnace;
  return s.storm.active ? -25 - 5 * L : -10 - 3 * L;
}
export const indoor = s => (s.burning ? heat(s) : 0) + outside(s);
export const burnRate = s => 0.2 * Math.pow(s.b.furnace, 1.15) * (s.boost ? 3 : 1);

export function prodRate(key, L) {
  const d = BUILDINGS[key];
  return L > 0 ? d.base * L * Math.pow(1.12, L - 1) : 0;
}

export function workersNeeded(s) {
  let n = 0;
  for (const k in BUILDINGS) if (BUILDINGS[k].produces && s.b[k] > 0) n += 1 + s.b[k];
  return n;
}
export const efficiency = s => Math.min(1, s.pop.healthy / Math.max(1, workersNeeded(s)));

export function ecoBonus(s, res) {
  let pct = 0;
  for (const h of HEROES) {
    const own = s.heroes[h.id];
    if (own && h.eco && h.eco.res === res) pct += h.eco.pct * own.stars;
  }
  return pct;
}

// Nettoflöde per sekund för varje resurs.
export function rates(s) {
  const r = { food: 0, wood: 0, coal: 0, iron: 0 };
  const eff = efficiency(s);
  for (const k in BUILDINGS) {
    const d = BUILDINGS[k];
    if (d.produces && s.b[k]) r[d.produces] += prodRate(k, s.b[k]) * eff * (1 + ecoBonus(s, d.produces));
  }
  r.food -= popTotal(s) * CFG.eat;
  r.coal -= burnRate(s);
  return r;
}

// ---------- Simulering ----------

export function tick(s, dt, ev = [], offline = false) {
  s.time += dt;
  const cap = storageCap(s);
  const eff = efficiency(s);

  for (const k in BUILDINGS) {
    const d = BUILDINGS[k];
    if (!d.produces || !s.b[k]) continue;
    const add = prodRate(k, s.b[k]) * eff * (1 + ecoBonus(s, d.produces)) * dt;
    const cur = s.res[d.produces];
    // Belöningar får ligga över taket, men produktionen fyller bara upp till det.
    s.res[d.produces] = Math.max(cur, Math.min(cap, cur + add));
  }

  const burn = burnRate(s) * dt;
  if (s.res.coal >= burn) {
    s.res.coal -= burn;
    s.burning = true;
  } else {
    s.res.coal = 0;
    if (s.burning) ev.push('⚠️ Kolet är slut – ugnen har slocknat!');
    s.burning = false;
    if (s.boost) s.boost = false;
  }

  const eat = popTotal(s) * CFG.eat * dt;
  s.starving = s.res.food < eat;
  s.res.food = Math.max(0, s.res.food - eat);

  const t = indoor(s);
  if (t < 0) {
    const n = Math.min(s.pop.healthy, s.pop.healthy * CFG.sickRate * -t * dt);
    s.pop.healthy -= n;
    s.pop.sick += n;
    if (s.storm.active) s.storm.sickGain += n;
  } else if (s.pop.sick > 0) {
    const h = Math.min(s.pop.sick, (CFG.baseHeal + CFG.clinicHeal * s.b.clinic) * dt);
    s.pop.sick -= h;
    s.pop.healthy += h;
  }

  if (popTotal(s) < popCap(s) && !s.starving && t >= 0) {
    s.arrive += dt / CFG.arriveEvery;
    while (s.arrive >= 1 && popTotal(s) + 1 <= popCap(s)) {
      s.pop.healthy += 1;
      s.arrive -= 1;
    }
    s.arrive = Math.min(s.arrive, 1);
  }

  if (s.starving && popTotal(s) > 2) {
    s.leave += dt / CFG.leaveEvery;
    while (s.leave >= 1 && s.pop.healthy >= 1 && popTotal(s) > 2) {
      s.pop.healthy -= 1;
      s.leave -= 1;
      ev.push('🍖 Maten är slut – en överlevare lämnade staden.');
    }
  } else {
    s.leave = 0;
  }

  for (const q of [...s.queue]) {
    if (s.time >= q.endsAt) {
      s.b[q.k] = q.to;
      s.queue.splice(s.queue.indexOf(q), 1);
      s.stats.built++;
      ev.push(`🔨 ${BUILDINGS[q.k].name} är nu nivå ${q.to}!`);
    }
  }

  if (s.training && s.time >= s.training.endsAt) {
    const tr = s.training;
    s.troops[tr.type] += tr.count;
    s.stats.trained += tr.count;
    s.training = null;
    ev.push(`${TROOPS[tr.type].icon} ${tr.count} ${TROOPS[tr.type].name.toLowerCase()} är färdigtränade.`);
  }

  stormStep(s, ev, offline);
  return ev;
}

function stormStep(s, ev, offline) {
  const st = s.storm;
  if (offline) {
    // Stormar ska inte straffa den som är borta: de pausas offline.
    if (st.active) { st.active = false; st.nextAt = s.time + CFG.stormEvery; }
    st.nextAt = Math.max(st.nextAt, s.time + CFG.stormWarn + 60);
    return;
  }
  if (s.b.furnace < CFG.stormMinFurnace) {
    st.nextAt = Math.max(st.nextAt, s.time + CFG.firstStorm);
    return;
  }
  if (!st.active && s.time >= st.nextAt) {
    st.active = true;
    st.endsAt = s.time + CFG.stormLen;
    st.sickGain = 0;
    ev.push('❄️ Snöstormen är här! Håll ugnen varm.');
  } else if (st.active && s.time >= st.endsAt) {
    st.active = false;
    st.nextAt = s.time + CFG.stormEvery;
    s.stats.storms++;
    if (st.sickGain < 1) {
      const gems = 20 + 5 * s.b.furnace;
      s.gems += gems;
      ev.push(`🌤️ Stormen är över och ingen frös! +${gems} 💎`);
    } else {
      ev.push(`🌤️ Stormen är över, men ${Math.round(st.sickGain)} överlevare blev sjuka.`);
    }
  }
}

// Simulerar tiden man varit borta i bitar. Returnerar en sammanfattning.
export function simulateOffline(s, seconds) {
  const secs = Math.min(seconds, CFG.offlineCap);
  const before = { ...s.res, pop: popTotal(s), built: s.stats.built };
  const ev = [];
  if (s.boost) s.boost = false;
  let left = secs;
  while (left > 0) {
    const step = Math.min(10, left);
    tick(s, step, ev, true);
    left -= step;
  }
  const gained = {};
  for (const r of RES) gained[r] = s.res[r] - before[r];
  return { seconds: secs, capped: seconds > CFG.offlineCap, gained, pop: popTotal(s) - before.pop, built: s.stats.built - before.built };
}

// ---------- Hjälpare ----------

export function canAfford(s, cost, mult = 1) {
  for (const k in cost) if ((s.res[k] || 0) < cost[k] * mult) return false;
  return true;
}
function pay(s, cost, mult = 1) {
  for (const k in cost) s.res[k] -= cost[k] * mult;
}
export function grant(s, r) {
  for (const k in r) {
    if (k === 'gems') s.gems += r[k];
    else if (k === 'books') s.books += r[k];
    else s.res[k] = (s.res[k] || 0) + r[k];
  }
}
function bumpDaily(s, id, n = 1) {
  s.daily.c[id] = (s.daily.c[id] || 0) + n;
}

export function speedupCost(remaining) {
  return remaining <= CFG.freeSpeedup ? 0 : Math.ceil(remaining / 60);
}

// ---------- Byggnader ----------

export function upgradeInfo(s, k) {
  const d = BUILDINGS[k];
  const L = s.b[k];
  const cost = d.cost(L);
  for (const r in cost) if (!cost[r]) delete cost[r];
  const info = { L, cost, time: d.time(L), ok: false, reason: '' };
  if (s.b.furnace < d.unlock) info.reason = `Kräver Ugn nivå ${d.unlock}`;
  else if (L >= d.max) info.reason = 'Maxnivå';
  else if (k !== 'furnace' && L > s.b.furnace) info.reason = `Kräver Ugn nivå ${L}`;
  else if (s.queue.some(q => q.k === k)) info.reason = 'Byggs redan';
  else if (s.queue.length >= builders(s)) info.reason = 'Alla byggare är upptagna';
  else if (!canAfford(s, cost)) info.reason = 'För lite resurser';
  else info.ok = true;
  return info;
}

export function upgrade(s, k) {
  const info = upgradeInfo(s, k);
  if (!info.ok) return false;
  pay(s, info.cost);
  s.queue.push({ k, to: info.L + 1, endsAt: s.time + info.time, total: info.time });
  bumpDaily(s, 'build');
  return true;
}

export function speedupBuild(s, k) {
  const q = s.queue.find(x => x.k === k);
  if (!q) return false;
  const cost = speedupCost(q.endsAt - s.time);
  if (s.gems < cost) return false;
  s.gems -= cost;
  q.endsAt = s.time;
  return true;
}

export function toggleBoost(s) {
  if (!s.boost && s.res.coal <= 0) return false;
  s.boost = !s.boost;
  return true;
}

export function openChest(s) {
  if (s.time < s.chestAt) return null;
  const L = s.b.furnace;
  const r = {
    food: Math.round(120 * L * (1 + Math.random())),
    wood: Math.round(120 * L * (1 + Math.random())),
    coal: Math.round(60 * L * (1 + Math.random())),
    gems: 5 + Math.floor(Math.random() * 11),
  };
  if (L >= 3) r.iron = Math.round(30 * L * (1 + Math.random()));
  grant(s, r);
  s.chestAt = s.time + CFG.chestEvery;
  bumpDaily(s, 'chest');
  return r;
}

// ---------- Trupper och strid ----------

export function maxBatch(s) {
  return 10 + 10 * s.b.barracks;
}
export function trainTime(s, n) {
  return Math.max(1, Math.round((n * CFG.trainTime) / (1 + 0.1 * s.b.barracks)));
}
export function affordableTroops(s, type) {
  const cost = TROOPS[type].cost;
  let n = maxBatch(s);
  for (const r in cost) n = Math.min(n, Math.floor((s.res[r] || 0) / cost[r]));
  return Math.max(0, n);
}

export function train(s, type, n) {
  n = Math.floor(n);
  if (!s.b.barracks || s.training || n < 1 || n > maxBatch(s)) return false;
  if (!canAfford(s, TROOPS[type].cost, n)) return false;
  pay(s, TROOPS[type].cost, n);
  const t = trainTime(s, n);
  s.training = { type, count: n, endsAt: s.time + t, total: t };
  bumpDaily(s, 'train', n);
  return true;
}

export function speedupTraining(s) {
  if (!s.training) return false;
  const cost = speedupCost(s.training.endsAt - s.time);
  if (s.gems < cost) return false;
  s.gems -= cost;
  s.training.endsAt = s.time;
  return true;
}

export function heroBonus(s, h) {
  const own = s.heroes[h.id];
  if (!own) return 0;
  return RARITY[h.rarity].bonus * (1 + 0.08 * (own.lvl - 1)) * (1 + 0.3 * (own.stars - 1)) * (1 + 0.05 * s.b.herohall);
}

export function playerMult(s) {
  const base = 1 + 0.08 * Math.max(0, s.b.barracks - 1);
  const m = {};
  for (const t of TROOP_ORDER) {
    let bonus = 0;
    for (const h of HEROES) if (h.type === t) bonus += heroBonus(s, h);
    m[t] = { atk: base * (1 + bonus), hp: base * (1 + bonus) };
  }
  return m;
}

export function troopPower(units, mult) {
  let p = 0;
  for (const t of TROOP_ORDER) {
    const d = TROOPS[t];
    p += units[t] * (d.atk * mult[t].atk + (d.hp * mult[t].hp) / 3);
  }
  return Math.round(p);
}

export function totalPower(s) {
  let p = troopPower(s.troops, playerMult(s));
  for (const k in s.b) p += s.b[k] * 25;
  for (const id in s.heroes) p += s.heroes[id].lvl * s.heroes[id].stars * 10;
  return p;
}

const PATTERNS = [[0.6, 0.2, 0.2], [0.2, 0.6, 0.2], [0.2, 0.2, 0.6], [0.34, 0.33, 0.33]];

export function enemy(n) {
  const boss = n % 5 === 0;
  const total = Math.round((8 * Math.pow(1.27, n - 1) + 2 * n) * (boss ? 1.5 : 1));
  const pat = PATTERNS[(n - 1) % 4];
  const units = {};
  TROOP_ORDER.forEach((t, i) => { units[t] = Math.max(1, Math.round(total * pat[i])); });
  const m = 1 + 0.08 * (n - 1);
  const mult = {};
  for (const t of TROOP_ORDER) mult[t] = { atk: m, hp: m };
  return { n, boss, units, mult, power: troopPower(units, mult) };
}

export function stageRewards(n, replay) {
  const f = Math.pow(1.18, n) * (replay ? 0.5 : 1);
  const r = { food: Math.round(80 * f), wood: Math.round(80 * f), coal: Math.round(40 * f), books: Math.round((2 + n) * (replay ? 0.5 : 1)) };
  if (n >= 3) r.iron = Math.round(30 * f);
  if (!replay) r.gems = n % 5 === 0 ? 40 : 8;
  return r;
}

const alive = u => TROOP_ORDER.reduce((a, t) => a + u[t], 0);

function damage(att, attMult, def) {
  const front = TROOP_ORDER.find(t => def[t] >= 0.5);
  let dmg = 0;
  for (const t of TROOP_ORDER) {
    const bonus = TROOPS[t].beats === front ? 1.3 : 1;
    dmg += att[t] * TROOPS[t].atk * attMult[t].atk * bonus;
  }
  return dmg;
}

function applyDamage(units, mult, dmg) {
  for (const t of TROOP_ORDER) {
    if (dmg <= 0) break;
    const hpEach = TROOPS[t].hp * mult[t].hp;
    const kill = Math.min(units[t], dmg / hpEach);
    units[t] -= kill;
    dmg -= kill * hpEach;
  }
}

// Turordningsbaserad strid där infanteriet står längst fram.
export function battle(A, B) {
  const a = { ...A.units }, b = { ...B.units };
  let rounds = 0;
  while (rounds < 30 && alive(a) >= 0.5 && alive(b) >= 0.5) {
    const da = damage(a, A.mult, b);
    const db = damage(b, B.mult, a);
    applyDamage(b, B.mult, da);
    applyDamage(a, A.mult, db);
    rounds++;
  }
  const win = alive(b) < 0.5 && alive(a) >= 0.5;
  for (const t of TROOP_ORDER) { a[t] = Math.round(a[t]); b[t] = Math.round(b[t]); }
  return { win, a, b, rounds };
}

export function attack(s, replay = false) {
  const n = replay ? s.stage - 1 : s.stage;
  if (n < 1 || alive(s.troops) < 1) return null;
  const foe = enemy(n);
  const res = battle({ units: s.troops, mult: playerMult(s) }, foe);
  const saveRate = s.b.clinic > 0 ? 0.6 : 0.5;
  const lost = {}, back = {};
  for (const t of TROOP_ORDER) {
    lost[t] = Math.max(0, s.troops[t] - res.a[t]);
    back[t] = Math.floor(lost[t] * saveRate);
    s.troops[t] = res.a[t] + back[t];
  }
  let reward = null;
  if (res.win) {
    reward = stageRewards(n, replay);
    grant(s, reward);
    if (!replay) s.stage++;
    s.stats.wins++;
    bumpDaily(s, 'win');
  }
  return { n, replay, win: res.win, lost, back, reward, foe };
}

// ---------- Hjältar ----------

export function recruit(s) {
  const today = dayKey();
  const free = s.freeRecruit !== today;
  if (!s.b.herohall) return null;
  if (!free && s.gems < CFG.recruitCost) return null;
  if (free) s.freeRecruit = today;
  else s.gems -= CFG.recruitCost;

  s.pity++;
  let rarity;
  if (s.pity >= CFG.pityAt) {
    rarity = 'l';
  } else {
    const total = Object.values(RARITY).reduce((a, r) => a + r.weight, 0);
    let roll = Math.random() * total;
    for (const k in RARITY) {
      roll -= RARITY[k].weight;
      if (roll < 0) { rarity = k; break; }
    }
    rarity = rarity || 'c';
  }
  if (rarity === 'l') s.pity = 0;
  const pool = HEROES.filter(h => h.rarity === rarity);
  const hero = pool[Math.floor(Math.random() * pool.length)];
  const own = s.heroes[hero.id];
  let result;
  if (!own) { s.heroes[hero.id] = { lvl: 1, stars: 1 }; result = 'new'; }
  else if (own.stars < 5) { own.stars++; result = 'star'; }
  else { s.gems += 20; result = 'gems'; }
  s.stats.recruits++;
  bumpDaily(s, 'recruit');
  return { hero, result, free };
}

export const heroLevelCost = lvl => 5 * lvl;
export const HERO_MAX_LVL = 40;

export function heroLevelUp(s, id) {
  const own = s.heroes[id];
  if (!own || own.lvl >= HERO_MAX_LVL) return false;
  const cost = heroLevelCost(own.lvl);
  if (s.books < cost) return false;
  s.books -= cost;
  own.lvl++;
  return true;
}

// ---------- Uppdrag ----------

export function getQuest(i) {
  if (i < QUESTS.length) return QUESTS[i];
  const j = i - QUESTS.length;
  const lvl = 7 + Math.floor(j / 3);
  if (j % 3 === 0 && lvl <= 20) return { t: 'b', k: 'furnace', n: lvl, r: { gems: 100 + 20 * j } };
  if (j % 3 === 2) return { t: 'tr', n: 300 * (j + 1), r: { gems: 50, books: 30 } };
  return { t: 'st', n: 6 + 2 * (j + 1), r: { gems: 60 + 5 * j, books: 20 } };
}

export function questText(q) {
  switch (q.t) {
    case 'b': return q.n === 1 ? `Bygg ${BUILDINGS[q.k].name}` : `Uppgradera ${BUILDINGS[q.k].name} till nivå ${q.n}`;
    case 'tr': return `Träna totalt ${q.n} trupper`;
    case 'st': return `Klara expedition ${q.n}`;
    case 'pop': return `Ha ${q.n} överlevare`;
    case 'h': return `Äg ${q.n} hjältar`;
    case 'storm': return `Överlev ${q.n} snöstorm`;
  }
  return '';
}

export function questProgress(s, q) {
  switch (q.t) {
    case 'b': return [s.b[q.k], q.n];
    case 'tr': return [s.stats.trained, q.n];
    case 'st': return [s.stage - 1, q.n];
    case 'pop': return [Math.floor(popTotal(s)), q.n];
    case 'h': return [Object.keys(s.heroes).length, q.n];
    case 'storm': return [s.stats.storms, q.n];
  }
  return [0, 1];
}

export function questDone(s, q) {
  const [a, b] = questProgress(s, q);
  return a >= b;
}

export function claimQuest(s) {
  const q = getQuest(s.quest);
  if (!questDone(s, q)) return null;
  grant(s, q.r);
  s.quest++;
  return q.r;
}

// ---------- Dagligt ----------

export function dayKey(d = new Date()) {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

export function ensureDay(s, today = dayKey()) {
  if (s.daily.day !== today) s.daily = { day: today, c: {}, claimed: {}, bonus: false };
  if (s.login.last !== today) {
    s.login.last = today;
    s.login.pending = true;
  }
}

export function claimDaily(s, id) {
  const d = DAILY.find(x => x.id === id);
  if (!d || s.daily.claimed[id] || (s.daily.c[id] || 0) < d.n) return false;
  s.daily.claimed[id] = true;
  s.gems += d.r;
  return true;
}

export const dailyAllDone = s => DAILY.every(d => s.daily.claimed[d.id]);

export function claimDailyBonus(s) {
  if (s.daily.bonus || !dailyAllDone(s)) return false;
  s.daily.bonus = true;
  s.gems += DAILY_BONUS;
  return true;
}

export function claimLogin(s) {
  if (!s.login.pending) return null;
  const r = LOGIN[s.login.idx % LOGIN.length];
  grant(s, r);
  s.login.pending = false;
  s.login.idx++;
  return r;
}
