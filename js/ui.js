import {
  RES, RES_INFO, CFG, BUILDINGS, BUILD_ORDER, TROOPS, TROOP_ORDER, RARITY, HEROES, DAILY, DAILY_BONUS, LOGIN,
} from './data.js';
import * as G from './game.js';
import { morph } from './morph.js';

const SAVE_KEY = 'sistagloden.save.v1';
const $ = sel => document.querySelector(sel);

let s;
const ui = { tab: 'city', train: { inf: 10, lan: 10, mk: 10 } };

// ---------- Format ----------

function fmt(n) {
  n = Math.floor(n);
  if (Math.abs(n) < 1000) return String(n);
  const units = [['B', 1e9], ['M', 1e6], ['K', 1e3]];
  for (const [u, v] of units) if (Math.abs(n) >= v) return (n / v).toFixed(Math.abs(n) >= v * 100 ? 0 : 1).replace('.0', '') + u;
  return String(n);
}
function fmtTime(sec) {
  sec = Math.max(0, Math.ceil(sec));
  const h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), x = sec % 60;
  if (h) return `${h}h ${m}m`;
  if (m) return `${m}m ${x}s`;
  return `${x}s`;
}
function costHtml(cost, mult = 1) {
  return Object.entries(cost).filter(([, v]) => v > 0).map(([k, v]) => {
    const need = v * mult;
    const have = k === 'gems' ? s.gems : k === 'books' ? s.books : s.res[k];
    return `<span class="cost ${have < need ? 'lack' : ''}">${RES_INFO[k].icon}${fmt(need)}</span>`;
  }).join('');
}
function rewardHtml(r) {
  return Object.entries(r).filter(([, v]) => v > 0).map(([k, v]) => `<span class="cost">${RES_INFO[k].icon}${fmt(v)}</span>`).join('');
}
function bar(frac, cls = '') {
  return `<div class="bar ${cls}"><div style="width:${Math.max(0, Math.min(1, frac)) * 100}%"></div></div>`;
}

// ---------- Spara / ladda ----------

function save() {
  try {
    s.lastReal = Date.now();
    localStorage.setItem(SAVE_KEY, JSON.stringify(s));
  } catch (e) { /* privat läge eller fullt lagringsutrymme */ }
}
function load() {
  try {
    const raw = localStorage.getItem(SAVE_KEY);
    if (raw) return G.migrate(JSON.parse(raw));
  } catch (e) { /* trasig sparfil – börja om */ }
  return null;
}

// ---------- Toast och modal ----------

function toast(msg) {
  const el = document.createElement('div');
  el.className = 'toast';
  el.textContent = msg;
  $('#toasts').appendChild(el);
  setTimeout(() => el.classList.add('out'), 2600);
  setTimeout(() => el.remove(), 3100);
}
function modal(html) {
  $('#modal-body').innerHTML = html;
  $('#modal').hidden = false;
}
function closeModal() {
  $('#modal').hidden = true;
}

// ---------- Vyer ----------

function header() {
  const r = G.rates(s);
  const cap = G.storageCap(s);
  const chips = RES.map(k => {
    if (k === 'iron' && s.b.furnace < 3 && s.res.iron <= 0) return '';
    const full = s.res[k] >= cap;
    return `<div class="chip ${full ? 'full' : ''}"><b>${RES_INFO[k].icon} ${fmt(s.res[k])}</b><small class="${r[k] < 0 ? 'neg' : ''}">${r[k] >= 0 ? '+' : ''}${r[k].toFixed(1)}/s</small></div>`;
  }).join('');
  return `${chips}<div class="chip gem"><b>💎 ${fmt(s.gems)}</b><small>⚡ ${fmt(G.totalPower(s))}</small></div>`;
}

function stormBanner() {
  const st = s.storm;
  if (st.active) return `<div class="storm active">❄️ Snöstorm pågår! ${fmtTime(st.endsAt - s.time)} kvar ${G.indoor(s) < 0 ? '– det fryser, aktivera Överdrift!' : '– staden håller värmen.'}</div>`;
  const left = st.nextAt - s.time;
  if (s.b.furnace >= CFG.stormMinFurnace && left <= CFG.stormWarn) return `<div class="storm warn">🌨️ Snöstorm om ${fmtTime(left)} – samla kol!</div>`;
  return '';
}

function viewCity() {
  const t = Math.round(G.indoor(s));
  const tCls = t < 0 ? 'cold' : t < 10 ? 'cool' : 'warm';
  const eff = G.efficiency(s);
  const chestLeft = s.chestAt - s.time;
  const furn = buildingCard('furnace', true);
  return `
  ${stormBanner()}
  <section class="furnace ${s.burning ? 'lit' : 'out'} ${s.boost ? 'boost' : ''}">
    <div class="flame"><span>🔥</span></div>
    <div class="ftext">
      <div class="temp ${tCls}">${t > 0 ? '+' : ''}${t}°C</div>
      <div class="muted">Ute ${Math.round(G.outside(s))}°C · Kol −${G.burnRate(s).toFixed(2)}/s</div>
      <button class="btn ${s.boost ? 'on' : ''}" data-act="boost">${s.boost ? '🔥 Överdrift PÅ' : 'Överdrift (+värme, 3× kol)'}</button>
    </div>
  </section>
  <section class="card row pop">
    <div>👥 <b>${Math.floor(G.popTotal(s))}</b>/${G.popCap(s)} överlevare${s.pop.sick >= 1 ? ` · <span class="neg">🤒 ${Math.floor(s.pop.sick)} sjuka</span>` : ''}
      <div class="muted">Arbetskraft ${Math.round(eff * 100)} %${eff < 1 ? ' – bygg Skydd för fler arbetare' : ''}${s.starving ? ' · <span class="neg">Svält!</span>' : ''}</div>
    </div>
    <button class="btn small ${chestLeft <= 0 ? 'glow' : ''}" data-act="chest" ${chestLeft > 0 ? 'disabled' : ''}>🎁 ${chestLeft > 0 ? fmtTime(chestLeft) : 'Öppna'}</button>
  </section>
  ${furn}
  <h3>Byggnader <span class="muted">· byggare ${s.queue.length}/${G.builders(s)}</span></h3>
  ${BUILD_ORDER.map(k => buildingCard(k)).join('')}`;
}

function buildingCard(k, isFurnace = false) {
  const d = BUILDINGS[k];
  const L = s.b[k];
  const q = s.queue.find(x => x.k === k);
  const info = G.upgradeInfo(s, k);
  const locked = s.b.furnace < d.unlock;
  let extra = '';
  if (d.produces && L) extra = `${RES_INFO[d.produces].icon} ${G.prodRate(k, L).toFixed(1)}/s`;
  if (k === 'shelter') extra = `👥 plats för ${G.popCap(s)}`;
  if (k === 'storehouse') extra = `📦 tak ${fmt(G.storageCap(s))}`;
  if (k === 'furnace') extra = `🌡️ +${G.heat(s)}°C värme`;
  let action;
  if (q) {
    const left = q.endsAt - s.time;
    const c = G.speedupCost(left);
    action = `<div class="prog">${bar(1 - left / q.total)}<span>⏳ ${fmtTime(left)}</span></div>
      <button class="btn small ${c === 0 ? 'glow' : ''}" data-act="speedb" data-k="${k}" ${s.gems < c ? 'disabled' : ''}>${c === 0 ? 'Gratis ⚡' : `💎${c} ⚡`}</button>`;
  } else if (locked) {
    action = `<div class="muted">🔒 ${info.reason}</div>`;
  } else if (L >= d.max) {
    action = `<div class="muted">Maxnivå</div>`;
  } else {
    action = `<div class="costs">${costHtml(info.cost)}<span class="cost">⏱️${fmtTime(info.time)}</span></div>
      <button class="btn small ${info.ok ? 'primary' : ''}" data-act="upgrade" data-k="${k}" ${info.ok ? '' : 'disabled'}>${L ? 'Uppgradera' : 'Bygg'}</button>
      ${info.ok ? '' : `<div class="muted why">${info.reason}</div>`}`;
  }
  return `<section class="card bld ${locked ? 'locked' : ''} ${isFurnace ? 'main' : ''}" data-key="b-${k}">
    <div class="bicon">${d.icon}</div>
    <div class="binfo">
      <div><b>${d.name}</b> <span class="lvl">${L ? `Nv ${L}` : 'Ej byggd'}</span> <span class="muted">${extra}</span></div>
      <div class="muted desc">${d.desc}</div>
      <div class="bact">${action}</div>
    </div>
  </section>`;
}

function viewTroops() {
  if (!s.b.barracks) return `<section class="card empty">⚔️ Bygg en <b>Kasern</b> (kräver Ugn nivå ${BUILDINGS.barracks.unlock}) för att träna trupper.</section>`;
  const m = G.playerMult(s);
  const tr = s.training;
  let training = '';
  if (tr) {
    const left = tr.endsAt - s.time;
    const c = G.speedupCost(left);
    training = `<section class="card">
      <div>${TROOPS[tr.type].icon} Tränar ${tr.count} ${TROOPS[tr.type].name.toLowerCase()}</div>
      <div class="bact"><div class="prog">${bar(1 - left / tr.total)}<span>⏳ ${fmtTime(left)}</span></div>
      <button class="btn small ${c === 0 ? 'glow' : ''}" data-act="speedt" ${s.gems < c ? 'disabled' : ''}>${c === 0 ? 'Gratis ⚡' : `💎${c} ⚡`}</button></div>
    </section>`;
  }
  const cards = TROOP_ORDER.map(t => {
    const d = TROOPS[t];
    const amt = Math.min(ui.train[t], G.maxBatch(s));
    const ok = !tr && amt > 0 && G.canAfford(s, d.cost, amt);
    return `<section class="card troop" data-key="t-${t}">
      <div class="row"><div><span class="ticon">${d.icon}</span> <b>${d.name}</b> <span class="lvl">${fmt(s.troops[t])} st</span></div>
      <div class="muted">⚔️${(d.atk * m[t].atk).toFixed(1)} ❤️${(d.hp * m[t].hp).toFixed(1)}</div></div>
      <div class="muted">Stark mot ${TROOPS[d.beats].name.toLowerCase()}</div>
      <div class="stepper">
        <button class="btn small" data-act="amt" data-t="${t}" data-d="-10">−10</button>
        <span class="amt">${amt}</span>
        <button class="btn small" data-act="amt" data-t="${t}" data-d="10">+10</button>
        <button class="btn small" data-act="amtmax" data-t="${t}">Max</button>
      </div>
      <div class="bact"><div class="costs">${costHtml(d.cost, amt)}<span class="cost">⏱️${fmtTime(G.trainTime(s, amt))}</span></div>
      <button class="btn small ${ok ? 'primary' : ''}" data-act="train" data-t="${t}" ${ok ? '' : 'disabled'}>Träna</button></div>
    </section>`;
  }).join('');
  return `<section class="card"><b>Arméstyrka ⚡ ${fmt(G.troopPower(s.troops, m))}</b>
    <div class="muted">Max ${G.maxBatch(s)} per omgång · Kasern nivå ${s.b.barracks} · Infanteri står längst fram i strid.</div></section>
    ${training}${cards}`;
}

function viewHeroes() {
  if (!s.b.herohall) return `<section class="card empty">⭐ Bygg en <b>Hjältehall</b> (kräver Ugn nivå ${BUILDINGS.herohall.unlock}) för att rekrytera hjältar.</section>`;
  const free = s.freeRecruit !== G.dayKey();
  const total = Object.values(RARITY).reduce((a, r) => a + r.weight, 0);
  const odds = Object.values(RARITY).map(r => `<span style="color:${r.color}">${r.name} ${Math.round((r.weight / total) * 100)} %</span>`).join(' · ');
  const list = HEROES.map(h => {
    const own = s.heroes[h.id];
    const rc = RARITY[h.rarity].color;
    if (!own) return `<div class="hero missing" style="--rc:${rc}" data-key="h-${h.id}"><div class="hemoji">❔</div><b>${h.name}</b><div class="muted">${RARITY[h.rarity].name}</div></div>`;
    const cost = G.heroLevelCost(own.lvl);
    const max = own.lvl >= G.HERO_MAX_LVL;
    return `<div class="hero" style="--rc:${rc}" data-key="h-${h.id}">
      <div class="hemoji">${h.emoji}</div><b>${h.name}</b>
      <div class="muted">${h.title}</div>
      <div class="stars">${'★'.repeat(own.stars)}${'☆'.repeat(5 - own.stars)}</div>
      <div class="muted">Nv ${own.lvl} · ${TROOPS[h.type].icon} +${Math.round(G.heroBonus(s, h) * 100)} %</div>
      ${h.eco ? `<div class="muted">${RES_INFO[h.eco.res].icon} +${Math.round(h.eco.pct * own.stars * 100)} % produktion</div>` : ''}
      <button class="btn small" data-act="hlvl" data-h="${h.id}" ${max || s.books < cost ? 'disabled' : ''}>${max ? 'Max' : `📘${cost} Nivå upp`}</button>
    </div>`;
  }).join('');
  return `<section class="card recruit">
    <div class="row"><b>Rekrytera hjälte</b><span>📘 ${fmt(s.books)}</span></div>
    <div class="muted">Garanterad legendarisk inom ${CFG.pityAt - s.pity} dragningar.</div>
    <div class="muted odds">${odds}</div>
    <button class="btn primary ${free ? 'glow' : ''}" data-act="recruit" ${!free && s.gems < CFG.recruitCost ? 'disabled' : ''}>${free ? '🎟️ Gratis dagens dragning' : `💎${CFG.recruitCost} Rekrytera`}</button>
  </section>
  <div class="heroes">${list}</div>`;
}

function armyHtml(units) {
  return TROOP_ORDER.map(t => `<span class="cost">${TROOPS[t].icon}${fmt(units[t])}</span>`).join('');
}

function viewExpedition() {
  const n = s.stage;
  const foe = G.enemy(n);
  const my = G.troopPower(s.troops, G.playerMult(s));
  const ratio = my / foe.power;
  const verdict = ratio >= 1.5 ? ['good', 'Lätt'] : ratio >= 1.05 ? ['ok', 'Jämnt'] : ratio >= 0.8 ? ['risky', 'Riskabelt'] : ['bad', 'Mycket svårt'];
  const hasTroops = TROOP_ORDER.some(t => s.troops[t] > 0);
  const replay = n > 1 ? G.enemy(n - 1) : null;
  return `<section class="card stage">
    <div class="row"><b>${foe.boss ? '👹 Bossexpedition' : '🗺️ Expedition'} ${n}</b><span class="tag ${verdict[0]}">${verdict[1]}</span></div>
    <div class="vs">
      <div><div class="muted">Din armé</div><b>⚡ ${fmt(my)}</b><div>${armyHtml(s.troops)}</div></div>
      <div class="vsx">VS</div>
      <div><div class="muted">Fiender</div><b>⚡ ${fmt(foe.power)}</b><div>${armyHtml(foe.units)}</div></div>
    </div>
    <div class="muted">Belöning: ${rewardHtml(G.stageRewards(n, false))}</div>
    <button class="btn primary" data-act="attack" ${hasTroops ? '' : 'disabled'}>⚔️ Anfall</button>
    ${hasTroops ? '' : '<div class="muted why">Du behöver trupper – träna i Kasernen.</div>'}
  </section>
  ${replay ? `<section class="card">
    <div class="row"><b>🔁 Patrullera expedition ${n - 1}</b><span class="muted">⚡ ${fmt(replay.power)}</span></div>
    <div class="muted">Halva belöningen, men bra för att samla fältböcker. ${rewardHtml(G.stageRewards(n - 1, true))}</div>
    <button class="btn" data-act="patrol" ${hasTroops ? '' : 'disabled'}>Patrullera</button>
  </section>` : ''}
  <section class="card muted tip">💡 Infanteri slår lansiärer, lansiärer slår skyttar och skyttar slår infanteri. Fiendens frontlinje bestämmer vem som får bonus. En del av dina förluster kommer tillbaka som sårade.</section>`;
}

function viewQuests() {
  const q = G.getQuest(s.quest);
  const [a, b] = G.questProgress(s, q);
  const done = a >= b;
  const daily = DAILY.map(d => {
    const c = Math.min(s.daily.c[d.id] || 0, d.n);
    const claimed = s.daily.claimed[d.id];
    return `<div class="daily" data-key="d-${d.id}">
      <div><div>${d.text}</div>${bar(c / d.n, 'thin')}</div>
      <button class="btn small ${!claimed && c >= d.n ? 'glow primary' : ''}" data-act="daily" data-id="${d.id}" ${claimed || c < d.n ? 'disabled' : ''}>${claimed ? '✓' : `💎${d.r}`}</button>
    </div>`;
  }).join('');
  const allDone = G.dailyAllDone(s);
  const cal = LOGIN.map((r, i) => {
    const cur = s.login.idx % LOGIN.length;
    const state = i < cur ? 'past' : i === cur ? (s.login.pending ? 'now' : 'next') : '';
    return `<div class="day ${state}"><small>Dag ${i + 1}</small>${rewardHtml(r)}</div>`;
  }).join('');
  return `<section class="card quest ${done ? 'ready' : ''}">
    <div class="muted">Huvuduppdrag ${s.quest + 1}</div>
    <b>${G.questText(q)}</b>
    ${bar(Math.min(1, a / b))}<div class="row"><span class="muted">${fmt(Math.min(a, b))}/${fmt(b)}</span><span>${rewardHtml(q.r)}</span></div>
    <button class="btn ${done ? 'primary glow' : ''}" data-act="quest" ${done ? '' : 'disabled'}>Hämta belöning</button>
  </section>
  <section class="card">
    <div class="row"><b>Dagliga uppgifter</b><span class="muted">nollställs vid midnatt</span></div>
    ${daily}
    <div class="daily"><div>🏆 Klara alla</div><button class="btn small ${allDone && !s.daily.bonus ? 'glow primary' : ''}" data-act="dbonus" ${allDone && !s.daily.bonus ? '' : 'disabled'}>${s.daily.bonus ? '✓' : `💎${DAILY_BONUS}`}</button></div>
  </section>
  <section class="card">
    <div class="row"><b>Inloggningsbelöning</b>${s.login.pending ? '<button class="btn small primary glow" data-act="login">Hämta</button>' : '<span class="muted">Kom tillbaka i morgon</span>'}</div>
    <div class="cal">${cal}</div>
    <div class="muted">Missar du en dag fortsätter du bara där du var.</div>
  </section>
  <section class="card muted">
    <b>Statistik</b><br>
    Byggen: ${s.stats.built} · Tränade: ${fmt(s.stats.trained)} · Segrar: ${s.stats.wins} · Stormar: ${s.stats.storms} · Rekryteringar: ${s.stats.recruits}
    <div style="margin-top:10px"><button class="btn small danger" data-act="reset">Börja om från början</button></div>
  </section>`;
}

const VIEWS = { city: viewCity, troops: viewTroops, heroes: viewHeroes, expedition: viewExpedition, quests: viewQuests };

function badges() {
  const q = G.questDone(s, G.getQuest(s.quest));
  const d = DAILY.some(x => !s.daily.claimed[x.id] && (s.daily.c[x.id] || 0) >= x.n) || (G.dailyAllDone(s) && !s.daily.bonus);
  return {
    city: s.time >= s.chestAt || s.queue.some(x => x.endsAt - s.time <= CFG.freeSpeedup),
    troops: !!s.b.barracks && !s.training,
    heroes: !!s.b.herohall && s.freeRecruit !== G.dayKey(),
    expedition: false,
    quests: q || d || s.login.pending,
  };
}

function render() {
  morph($('#res'), header());
  morph($('#view'), VIEWS[ui.tab]());
  const b = badges();
  document.querySelectorAll('#nav button').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.tab === ui.tab);
    btn.classList.toggle('dot', !!b[btn.dataset.tab]);
  });
}

// ---------- Händelser ----------

function battleReport(r) {
  const lost = TROOP_ORDER.map(t => r.lost[t] ? `${TROOPS[t].icon}${r.lost[t] - r.back[t]} döda, ${r.back[t]} sårade återvände` : '').filter(Boolean).join('<br>');
  modal(`<h2>${r.win ? '🏆 Seger!' : '💀 Nederlag'}</h2>
    <p>${r.replay ? 'Patrull' : 'Expedition'} ${r.n}</p>
    ${r.win ? `<p>Belöning:<br>${rewardHtml(r.reward)}</p>` : '<p>Träna fler trupper, uppgradera Kasernen eller stärk dina hjältar och försök igen.</p>'}
    <p class="muted">${lost || 'Inga förluster!'}</p>
    <button class="btn primary" data-act="close">Fortsätt</button>`);
}

const ACTIONS = {
  boost() { if (!G.toggleBoost(s)) toast('Du har inget kol att elda med.'); },
  chest() {
    const r = G.openChest(s);
    if (r) modal(`<h2>🎁 Förrådslåda</h2><p>${rewardHtml(r)}</p><p class="muted">Nästa låda om ${fmtTime(CFG.chestEvery)}.</p><button class="btn primary" data-act="close">Toppen!</button>`);
  },
  upgrade(el) { if (G.upgrade(s, el.dataset.k)) toast(`🔨 Bygger ${BUILDINGS[el.dataset.k].name}...`); },
  speedb(el) { G.speedupBuild(s, el.dataset.k); },
  speedt() { G.speedupTraining(s); },
  amt(el) {
    const t = el.dataset.t;
    ui.train[t] = Math.max(1, Math.min(G.maxBatch(s), ui.train[t] + Number(el.dataset.d)));
  },
  amtmax(el) { ui.train[el.dataset.t] = Math.max(1, G.affordableTroops(s, el.dataset.t)); },
  train(el) { G.train(s, el.dataset.t, Math.min(ui.train[el.dataset.t], G.maxBatch(s))); },
  attack() { const r = G.attack(s, false); if (r) battleReport(r); },
  patrol() { const r = G.attack(s, true); if (r) battleReport(r); },
  recruit() {
    const r = G.recruit(s);
    if (!r) return;
    const rc = RARITY[r.hero.rarity];
    const msg = r.result === 'new' ? 'Ny hjälte!' : r.result === 'star' ? 'Dubblett – en stjärna till! ★' : 'Max stjärnor – omvandlad till 💎20';
    modal(`<div class="reveal" style="--rc:${rc.color}"><div class="hemoji big">${r.hero.emoji}</div>
      <h2>${r.hero.name}</h2><div style="color:${rc.color}">${rc.name}</div>
      <p class="muted">${r.hero.title} · ${TROOPS[r.hero.type].name}</p><p>${msg}</p></div>
      <button class="btn primary" data-act="close">Fortsätt</button>`);
  },
  hlvl(el) { G.heroLevelUp(s, el.dataset.h); },
  quest() { const r = G.claimQuest(s); if (r) toast('✅ Uppdrag klart!'); },
  daily(el) { G.claimDaily(s, el.dataset.id); },
  dbonus() { G.claimDailyBonus(s); },
  login() { const r = G.claimLogin(s); if (r) toast('🎉 Inloggningsbelöning hämtad!'); },
  reset() {
    if (confirm('Vill du verkligen radera allt och börja om?')) {
      s = G.newGame();
      G.ensureDay(s);
      save();
    }
  },
  close() { closeModal(); },
};

function onClick(e) {
  const tabBtn = e.target.closest('#nav button');
  if (tabBtn) {
    ui.tab = tabBtn.dataset.tab;
    $('#view').scrollTop = 0;
    window.scrollTo(0, 0);
    render();
    return;
  }
  const el = e.target.closest('[data-act]');
  if (!el || el.disabled) return;
  const fn = ACTIONS[el.dataset.act];
  if (fn) {
    fn(el);
    save();
    render();
  }
}

// ---------- Spelloop ----------

function showOffline(sum) {
  if (sum.seconds < 60) return;
  const gained = Object.fromEntries(Object.entries(sum.gained).filter(([, v]) => v > 0).map(([k, v]) => [k, Math.round(v)]));
  modal(`<h2>🌙 Medan du var borta</h2>
    <p>Du var borta i ${fmtTime(sum.seconds)}${sum.capped ? ' (max 8h räknas)' : ''}.</p>
    <p>${rewardHtml(gained) || 'Lagret var fullt – uppgradera Förrådet!'}</p>
    ${sum.pop > 0 ? `<p>👥 ${Math.floor(sum.pop)} nya överlevare anslöt.</p>` : ''}
    ${sum.built > 0 ? `<p>🔨 ${sum.built} byggen blev klara.</p>` : ''}
    <button class="btn primary" data-act="close">Tillbaka till staden</button>`);
}

function catchUp() {
  const now = Date.now();
  const dt = (now - s.lastReal) / 1000;
  s.lastReal = now;
  if (dt > 15) {
    showOffline(G.simulateOffline(s, dt));
  } else if (dt > 0) {
    G.tick(s, dt).forEach(toast);
  }
  G.ensureDay(s);
}

function loop() {
  catchUp();
  render();
}

export function start() {
  s = load();
  if (s) {
    catchUp();
  } else {
    s = G.newGame();
    G.ensureDay(s);
    modal(`<h2>❄️ Sista Glöden</h2>
      <p>Världen har frusit. En liten grupp överlevare har samlats kring den sista ugnen.</p>
      <p>Håll elden vid liv, samla resurser, bygg ut staden och skydda den mot snöstormarna.</p>
      <p class="muted">Följ huvuduppdragen under 📜 – de visar vägen.</p>
      <button class="btn primary" data-act="close">Tänd ugnen</button>`);
  }
  document.addEventListener('click', onClick);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) save();
    else loop();
  });
  window.addEventListener('pagehide', save);
  render();
  setInterval(loop, 250);
  setInterval(save, 5000);
}
