import test from 'node:test';
import assert from 'node:assert/strict';
import * as G from '../js/game.js';
import { CFG } from '../js/data.js';

const run = (s, secs) => { for (let i = 0; i < secs; i++) G.tick(s, 1); };

test('nytt spel är stabilt i början: ugnen brinner och ingen fryser', () => {
  const s = G.newGame();
  run(s, 300);
  assert.ok(s.burning);
  assert.ok(G.indoor(s) >= 0);
  assert.ok(s.pop.sick < 0.01);
  assert.ok(s.res.food > 0 && s.res.wood > 300);
});

test('uppgradering drar resurser och blir klar efter byggtiden', () => {
  const s = G.newGame();
  const wood = s.res.wood;
  assert.ok(G.upgrade(s, 'sawmill'));
  assert.ok(s.res.wood < wood);
  assert.equal(G.upgradeInfo(s, 'hunter').reason, 'Alla byggare är upptagna');
  run(s, G.upgradeInfo(s, 'sawmill').time + 30);
  assert.equal(s.b.sawmill, 2);
  assert.equal(s.queue.length, 0);
});

test('byggnader kan inte gå över ugnens nivå', () => {
  const s = G.newGame();
  s.res = { food: 1e6, wood: 1e6, coal: 1e6, iron: 1e6 };
  assert.ok(G.upgrade(s, 'sawmill'));
  run(s, 100);
  assert.equal(G.upgradeInfo(s, 'sawmill').reason, 'Kräver Ugn nivå 2');
});

test('gratis snabbning när det är under en minut kvar', () => {
  const s = G.newGame();
  G.upgrade(s, 'hunter');
  const gems = s.gems;
  assert.ok(G.speedupBuild(s, 'hunter'));
  assert.equal(s.gems, gems);
  G.tick(s, 0.1);
  assert.equal(s.b.hunter, 2);
});

test('utan kol slocknar ugnen och folk blir sjuka', () => {
  const s = G.newGame();
  s.b.coalmine = 0;
  s.res.coal = 0;
  run(s, 200);
  assert.equal(s.burning, false);
  assert.ok(s.pop.sick > 0);
});

test('snöstorm kommer och överdrift håller värmen', () => {
  const s = G.newGame();
  s.b.furnace = 2;
  s.res.coal = 5000;
  s.storm.nextAt = 10;
  run(s, 11);
  assert.ok(s.storm.active);
  assert.ok(G.indoor(s) < 0);
  G.toggleBoost(s);
  assert.ok(G.indoor(s) >= 0);
  const gems = s.gems;
  run(s, CFG.stormLen + 1);
  assert.equal(s.storm.active, false);
  assert.equal(s.stats.storms, 1);
  assert.ok(s.gems > gems);
});

test('offline-simulering är begränsad till 8 timmar och pausar stormar', () => {
  const s = G.newGame();
  s.b.furnace = 3;
  const sum = G.simulateOffline(s, 24 * 3600);
  assert.ok(sum.capped);
  assert.equal(sum.seconds, CFG.offlineCap);
  assert.equal(s.storm.active, false);
  assert.ok(s.storm.nextAt > s.time);
});

test('träning och strid mot expedition 1', () => {
  const s = G.newGame();
  s.b.barracks = 1;
  s.res = { food: 5000, wood: 5000, coal: 500, iron: 500 };
  assert.ok(G.train(s, 'inf', 20));
  run(s, G.trainTime(s, 20) + 1);
  assert.equal(s.troops.inf, 20);
  const r = G.attack(s);
  assert.ok(r.win);
  assert.equal(s.stage, 2);
  assert.ok(s.books > 0);
});

test('svag armé förlorar och tappar trupper', () => {
  const s = G.newGame();
  s.troops.inf = 3;
  s.stage = 10;
  const r = G.attack(s);
  assert.equal(r.win, false);
  assert.equal(s.stage, 10);
});

test('rekrytering: gratis en gång per dag, garanti ger legendarisk', () => {
  const s = G.newGame();
  s.b.herohall = 1;
  s.gems = 0;
  assert.ok(G.recruit(s));
  assert.equal(G.recruit(s), null);
  s.gems = 1e6;
  let legendary = false;
  for (let i = 0; i < CFG.pityAt; i++) if (G.recruit(s).hero.rarity === 'l') legendary = true;
  assert.ok(legendary);
});

test('uppdrag, dagliga uppgifter och inloggning', () => {
  const s = G.newGame();
  G.ensureDay(s, '2026-01-01');
  assert.ok(G.claimLogin(s));
  assert.equal(G.claimLogin(s), null);
  G.ensureDay(s, '2026-01-02');
  assert.ok(s.login.pending);
  assert.equal(G.claimQuest(s), null);
  s.b.sawmill = 2;
  assert.ok(G.claimQuest(s));
  assert.equal(s.quest, 1);
  G.upgrade(s, 'hunter');
  G.speedupBuild(s, 'hunter');
  G.tick(s, 1);
  G.upgrade(s, 'shelter');
  assert.ok(G.claimDaily(s, 'build'));
  assert.equal(G.claimDaily(s, 'build'), false);
});

test('procedurella uppdrag tar aldrig slut', () => {
  for (let i = 0; i < 200; i++) assert.ok(G.questText(G.getQuest(i)));
});

test('balans: en enkel bot kommer framåt utan att betala', () => {
  const s = G.newGame();
  G.ensureDay(s, '2026-01-01');
  const order = ['furnace', 'shelter', 'hunter', 'sawmill', 'coalmine', 'storehouse', 'barracks', 'clinic', 'ironmine', 'herohall'];
  for (let t = 0; t < 3 * 3600; t++) {
    G.tick(s, 1);
    while (G.claimQuest(s));
    if (s.storm.active && G.indoor(s) < 0 && !s.boost) G.toggleBoost(s);
    if (!s.storm.active && s.boost) G.toggleBoost(s);
    for (const k of order) if (G.upgrade(s, k)) break;
    for (const q of s.queue) if (G.speedupCost(q.endsAt - s.time) === 0) G.speedupBuild(s, q.k);
  }
  assert.ok(s.b.furnace >= 4, `ugnsnivå ${s.b.furnace}`);
  assert.ok(G.popTotal(s) >= 10);
});
