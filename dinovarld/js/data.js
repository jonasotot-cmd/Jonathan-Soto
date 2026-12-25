// Allt innehåll: ord, världar, sagor och repliker. Ändra här om du vill byta ord eller texter.
// Barnets namn och födelsedag står aldrig här. De ligger i jag.js, som inte finns på GitHub.
export const JAG = { namn: 'MIO', ljud: 'm iː uː', fodd: null, ...(window.JAG || {}) };
export const N = JAG.namn.toUpperCase(), low = t => t.toLowerCase(), cap = t => t[0].toUpperCase() + low(t.slice(1));
const S = /[SXZ]$/.test(N) ? N : N + 'S';
const me = t => t.replaceAll('{NS}', S).replaceAll('{N}', N);

// ORD bild (unicode) ett ljud per bokstav. "-" = samma ljud som bokstaven före.
const RAD = `
SOL 2600-fe0f s uː l|ROS 1f339 r uː s|MUS 1f42d m ʉː s|BI 1f41d b iː|KO 1f42e k uː|HUS 1f3e0 h ʉː s|LÖV 1f343 l øː v|FÅR 1f411 f oː r
VAL 1f433 v ɑː l|HAJ 1f988 h a j|BÅT 26f5 b oː t|SÄL 1f9ad s ɛː l|Ö 1f3dd-fe0f øː|RÄKA 1f990 r ɛː k a|FISK 1f41f f ɪ s k|ANKA 1f986 a ŋ k a
ELD 1f525 ɛ l d|BEN 1f9b4 b eː n|ÄGG 1f95a ɛ ɡ -|ORM 1f40d ʊ r m|STEN 1faa8 s t eː n|DINO 1f996 d iː n ʊ|ÖDLA 1f98e øː d l a|VULKAN 1f30b v ɵ l k ɑː n
IS 1f9ca iː s|SNÖ 2744-fe0f s n øː|REN 1f98c r eː n|GRAN 1f332 ɡ r ɑː n|TÄLT 26fa t ɛ l t|SLÄDE 1f6f7 s l ɛː d ə|VANTE 1f9e4 v a n t ə|PINGVIN 1f427 p ɪ ŋ - v iː n
GRIS 1f437 ɡ r iː s|KATT 1f431 k a t -|HUND 1f436 h ɵ n d|TUPP 1f413 t ɵ p -|HÄST 1f434 h ɛ s t|HÖNA 1f414 h øː n a|MOROT 1f955 m uː r uː t|TRAKTOR 1f69c t r a k t ɔ r
GLASS 1f366 ɡ l a s -|KAKA 1f36a k ɑː k a|MUNK 1f369 m ɵ ŋ k|SAFT 1f9c3 s a f t|GODIS 1f36c ɡ uː d ɪ s|KLUBBA 1f36d k l ɵ b - a|BANAN 1f34c b a n ɑː n|MELON 1f349 m ə l uː n
BIL 1f697 b iː l|BUSS 1f68c b ɵ s -|TÅG 1f682 t oː ɡ|LAMPA 1f4a1 l a m p a|FLAGGA 1f6a9 f l a ɡ - a|POLIS 1f46e p ʊ l iː s|BRANDBIL 1f692 b r a n d b iː l|LASTBIL 1f69a l a s t b iː l
APA 1f435 ɑː p a|PALM 1f334 p a l m|GRODA 1f438 ɡ r uː d a|TIGER 1f42f t iː ɡ ə r|PANDA 1f43c p a n d a|ELEFANT 1f418 ɛ l ə f a n t|KROKODIL 1f40a k r ʊ k ʊ d iː l|PAPEGOJA 1f99c p a p ə ɡ ɔ j a
MÅNE 1f319 m oː n ə|HATT 1f3a9 h a t -|SPÖKE 1f47b s p øː k ə|TROLL 1f9cc t r ɔ l -|UGGLA 1f989 ɵ ɡ - l a|KVAST 1f9f9 k v a s t|PUMPA 1f383 p ɵ m p a|SPINDEL 1f577-fe0f s p ɪ n d ə l
LÅS 1f512 l oː s|RING 1f48d r ɪ ŋ -|SÄCK 1f4b0 s ɛ k -|SVAMP 1f344 s v a m p|HACKA 26cf-fe0f h a k - a|KRONA 1f451 k r uː n a|KLOCKA 23f0 k l ɔ k - a|DIAMANT 1f48e d ɪ a m a n t
UFO 1f6f8 ʉː f ʊ|ROBOT 1f916 r ɔ b ɔ t|RAKET 1f680 r a k eː t|KOMET 2604-fe0f k ʊ m eː t|PLANET 1fa90 p l a n eː t|ANTENN 1f4e1 a n t ɛ n -|SATELLIT 1f6f0-fe0f s a t ə l - iː t|ASTRONAUT 1f9d1-200d-1f680 a s t r ʊ n a ʊ t
KUNG 1f934 k ɵ ŋ -|VAKT 1f482 v a k t|SLOTT 1f3f0 s l ɔ t -|DRAKE 1f409 d r ɑː k ə|TAVLA 1f5bc-fe0f t ɑː v l a|SPEGEL 1fa9e s p eː ɡ ə l|TRUMPET 1f3ba t r ɵ m p eː t|PRINSESSA 1f478 p r ɪ n s ɛ s - a
SKO 1f45f s k uː|STOL 1fa91 s t uː l|PIL 1f3f9 p iː l|SÅG 1fa9a s oː ɡ|SVAN 1f9a2 s v ɑː n|DELFIN 1f42c d ɛ l f iː n|HAND 270b h a n d|TAND 1f9b7 t a n d|GÅS 1fabf ɡ oː s|BOLL 26bd b ɔ l -|RÄV 1f98a r ɛː v
GUBBE 1f474 ɡ ɵ b - ə|SNÖGUBBE 26c4 s n øː ɡ ɵ b - ə|SOLROS 1f33b s uː l r uː s|POLISBIL 1f693 p ʊ l iː s b iː l|SMÖR 1f9c8 -|SMÖRGÅS 1f96a -|VATTEN 1f4a7 v a t - ə n|VATTENMELON 1f349 -|BLÄCK 1f58b-fe0f b l ɛ k -|BLÄCKFISK 1f419 b l ɛ k - f ɪ s k|BRAND 1f525 b r a n d`;
export const BILD = {}, IPA = {};
for (const x of RAD.trim().replaceAll('\n', '|').split('|')) { const [w, b, ...p] = x.split(' '); BILD[w] = b; if (p.length === w.length) IPA[w] = p; }
IPA[N] = JAG.ljud.split(' ');
// Bilder som inte är ord att läsa
Object.assign(BILD, { _apple: '1f34e', _hjarta: '2764-fe0f', _stjarna: '2b50', _mynt: '1fa99', _paket: '1f381', _larv: '1f41b', _nyckel: '1f511', _tarta: '1f382', _ballong: '1f388', _fjaril: '1f98b', _snigel: '1f40c', _nyckelpiga: '1f41e', _hand: '1f446', _sang: '1f6cf-fe0f', _kokos: '1f965', _fagel: '1f424', _blixt: '1f4a5', _not: '1f3b5', _zzz: '1f4a4', _bok: '1f4d6', _garderob: '1f455', _raknare: '1f522', _park: '1f995', _vuxen: '2699-fe0f', _karta: '1f5fa-fe0f', _trumma: '1f941', _saga: '1f4d6', _tomte: '1f385', _kram: '1f917', _laga: '1f525', _maskin: '1f3b0' });
export const fil = w => 'bild/' + (w === '_hand' ? 'pekhand' : low(w).replace('_', '')).replaceAll('å', 'aa').replaceAll('ä', 'ae').replaceAll('ö', 'oe') + '.webp';

// Tolv världar. ord = åtta nya ord, från lätt till svår. spel = sex stopp: [spel, inställning].
// Första varvet använder de lätta orden. Varje spel har tre stjärnor: varje ny stjärna är lite svårare.
export const VARLDAR = [
  { id: 'ang', namn: 'Blomsterängen', lar: 'Två och tre ljud', matte: 'Räkna till 5', dino: 'triceratops', ord: 'SOL ROS KO BI MUS HUS LÖV FÅR',
    spel: [['magi'], ['mata', 'ljud'], ['rakna', 5], ['bubblor'], ['ge', 5], ['saga']] },
  { id: 'hav', namn: 'Dinohavet', lar: 'Ord med å, ä och ö', matte: 'Talen till 10', dino: 'plesiosaurus', ord: 'VAL HAJ BÅT SÄL Ö RÄKA FISK ANKA',
    spel: [['magi'], ['bro'], ['fiska', 10], ['rim'], ['fler', 10], ['saga']] },
  { id: 'vulkan', namn: 'Vulkanön', lar: 'Korta och långa ljud', matte: 'Ordning och plus till 5', dino: 'ankylosaurus', ord: 'ELD BEN ÄGG ORM STEN DINO ÖDLA VULKAN',
    spel: [['magi'], ['meteor'], ['stenar', 10], ['grav'], ['plus', 5], ['saga']] },
  { id: 'is', namn: 'Isvärlden', lar: 'Två konsonanter ihop', matte: 'Minus till 6', dino: 'mammut', ord: 'IS SNÖ REN GRAN TÄLT SLÄDE VANTE PINGVIN',
    spel: [['magi'], ['par'], ['minus', 6], ['race', 'ord'], ['race', 'tal'], ['saga']] },
  { id: 'bond', namn: 'Bondgården', lar: 'Hör slutet på ordet', matte: 'Tiokompisar', dino: 'parasaurolophus', ord: 'GRIS KATT HUND TUPP HÄST HÖNA MOROT TRAKTOR',
    spel: [['magi'], ['lucka'], ['tio'], ['titta'], ['plus', 8], ['saga']] },
  { id: 'godis', namn: 'Godislandet', lar: 'Dubbla bokstäver', matte: 'Mönster och pengar', dino: 'stegosaurus', ord: 'GLASS KAKA MUNK SAFT GODIS KLUBBA BANAN MELON',
    spel: [['magi'], ['maskin'], ['monster'], ['regn'], ['affar', 6], ['saga']] },
  { id: 'stad', namn: 'Dinostaden', lar: 'Två ord blir ett', matte: 'Former och klockan', dino: 'velociraptor', ord: 'BIL BUSS TÅG LAMPA FLAGGA POLIS BRANDBIL LASTBIL',
    spel: [['magi'], ['ihop'], ['former'], ['race', 'ord'], ['klocka'], ['saga']] },
  { id: 'djungel', namn: 'Djungeln', lar: 'Långa ord i bitar', matte: 'Störst och dubbelt', dino: 'brachiosaurus', ord: 'APA PALM GRODA TIGER PANDA ELEFANT KROKODIL PAPEGOJA',
    spel: [['magi'], ['trumma'], ['krok', 20], ['titta'], ['dubbelt'], ['saga']] },
  { id: 'spok', namn: 'Spökskogen', lar: 'Läs vad dinon ska göra', matte: 'Plus och minus till 10', dino: 'pteranodon', ord: 'MÅNE HATT SPÖKE TROLL UGGLA KVAST PUMPA SPINDEL',
    spel: [['magi'], ['lyd'], ['plus', 10], ['lampa'], ['minus', 10], ['saga']] },
  { id: 'grotta', namn: 'Kristallgrottan', lar: 'Ljuden ck och ng', matte: 'Talen till 20', dino: 'spinosaurus', ord: 'LÅS RING SÄCK SVAMP HACKA KRONA KLOCKA DIAMANT',
    spel: [['magi'], ['grav'], ['tjugo'], ['lucka'], ['hacka'], ['saga']] },
  { id: 'rymd', namn: 'Rymden', lar: 'Läs hela meningar', matte: 'Räkna ner och plus till 12', dino: 'rymddino', ord: 'UFO ROBOT RAKET KOMET PLANET ANTENN SATELLIT ASTRONAUT',
    spel: [['magi'], ['mening'], ['raket', 10], ['meteor'], ['race', 'tal'], ['saga']] },
  { id: 'slott', namn: 'Sagoslottet', lar: 'Bygg egna meningar', matte: 'Plus och minus till 20', dino: 'drake', ord: 'KUNG VAKT SLOTT DRAKE TAVLA SPEGEL TRUMPET PRINSESSA',
    spel: [['magi'], ['ordning'], ['kanon', 20], ['lampa'], ['affar', 20], ['saga']] },
].map(v => ({ ...v, ord: v.ord.split(' ') }));
export const DINO = { triceratops: 'En triceratops', plesiosaurus: 'En plesiosaurus', ankylosaurus: 'En ankylosaurus', mammut: 'En mammut', parasaurolophus: 'En parasaurolofus', stegosaurus: 'En stegosaurus', velociraptor: 'En velociraptor', brachiosaurus: 'En långhals', pteranodon: 'En flygödla', spinosaurus: 'En spinosaurus', rymddino: 'En rymddino', drake: 'En drake' };

// Sagorna. Varje sida: text, sedan vad som händer: saker (ord vid plats), och vad dinon (d) och barnet (j) gör.
export const SAGOR = [
  [['{N} SER EN KO.', { s: 'KO', j: 'peka' }], ['{N} SER EN MUS.', { s: 'MUS', j: 'peka' }], ['DINON SER EN ROS.', { s: 'ROS', d: 'nosa' }], ['OJ! ETT BI!', { s: 'BI', d: 'radd', j: 'radd', fx: 'surr' }], ['HEJ DÅ, BI!', { s: 'BI>', d: 'vinka', j: 'vinka' }]],
  [['{N} HAR EN BÅT.', { s: 'BÅT', j: 'jubla' }], ['DINON ÄR I BÅTEN.', { s: 'BÅT', d: 'dansa', med: 'hero' }], ['HEJ, VAL!', { s: 'VAL', d: 'vinka', j: 'vinka', fx: 'plask' }], ['HEJ, SÄL!', { s: 'SÄL', d: 'vinka', j: 'vinka' }], ['OJ! EN HAJ!', { s: 'HAJ', d: 'radd', j: 'radd' }], ['RO, {N}, RO!', { s: 'BÅT>', d: 'jubla', j: 'jubla', fx: 'plask', med: 'hero barn' }]],
  [['{N} SER ETT ÄGG.', { s: 'ÄGG', j: 'peka' }], ['DET ÄR VARMT.', { s: 'ÄGG ELD', d: 'radd' }], ['KNAK! KNAK!', { s: 'ÄGG!', d: 'nosa', fx: 'skak' }], ['ÄR DET EN ORM?', { s: 'ÄGG! ORM?', j: 'radd' }], ['NEJ! DET ÄR EN DINO!', { s: 'DINO', d: 'hoppa', j: 'jubla', fx: 'konfetti' }], ['HEJ, LILLA DINO!', { s: 'DINO', d: 'vinka', j: 'vinka', fx: 'hjartan' }]],
  [['BRR! DINON ÄR KALL.', { s: 'SNÖ', d: 'frys', fx: 'sno' }], ['{N} HAR EN VANTE.', { s: 'VANTE', j: 'jubla' }], ['DINON FÅR VANTEN.', { s: 'VANTE', d: 'hoppa' }], ['EN PINGVIN TAR DEN!', { s: 'PINGVIN> VANTE>', d: 'radd' }], ['NU ÄR PINGVINEN VARM.', { s: 'PINGVIN VANTE^', d: 'frys' }], ['DINON FÅR EN KRAM.', { s: '_kram', d: 'dansa', j: 'jubla', fx: 'hjartan' }]],
  [['{N} HAR EN TRAKTOR.', { s: 'TRAKTOR', j: 'jubla' }], ['EN GRIS HOPPAR PÅ.', { s: 'TRAKTOR GRIS^', fx: 'studs' }], ['EN HÄST HOPPAR PÅ.', { s: 'TRAKTOR GRIS^ HÄST^', fx: 'studs' }], ['DINON HOPPAR PÅ!', { s: 'TRAKTOR GRIS^ HÄST^', d: 'jubla', fx: 'studs', med: 'hero' }], ['PANG!', { s: '_blixt', d: 'radd', j: 'radd', fx: 'skak' }], ['NU FÅR ALLA GÅ HEM.', { s: 'GRIS> HÄST>', d: 'spring', j: 'spring' }]],
  [['DINON ÄTER EN KAKA.', { s: 'KAKA', d: 'at' }], ['DINON ÄTER TRE MUNKAR.', { s: 'MUNK MUNK MUNK', d: 'at' }], ['DINON ÄTER TIO KLUBBOR!', { s: 'KLUBBA KLUBBA KLUBBA KLUBBA', d: 'at' }], ['MAGEN LÅTER. MULL, MULL!', { s: '', d: 'radd', fx: 'skak' }], ['{N} GER DINON VATTEN.', { s: 'VATTEN', d: 'at', j: 'peka' }], ['RAAAP! NU MÅR DINON BRA.', { s: '', d: 'rapa', j: 'jubla', fx: 'konfetti' }]],
  [['DINON ÄR FÖR STOR FÖR BUSSEN.', { s: 'BUSS', d: 'nej' }], ['DINON ÄR FÖR STOR FÖR TÅGET.', { s: 'TÅG', d: 'nej' }], ['EN KATT ÄR PÅ TAKET!', { s: 'HUS KATT^', j: 'peka' }], ['BRANDBILEN ÄR FÖR LITEN.', { s: 'BRANDBIL HUS KATT^', d: 'nej' }], ['DINON TAR NER KATTEN!', { s: 'KATT', d: 'jubla', j: 'jubla' }], ['ALLA HURRAR FÖR DINON OCH {N}!', { s: 'FLAGGA KATT FLAGGA', d: 'dansa', j: 'jubla', fx: 'konfetti' }]],
  [['EN APA TAR {NS} HATT.', { s: 'APA HATT^', j: 'radd' }], ['APAN HOPPAR UPP I EN PALM.', { s: 'PALM APA^ HATT^', d: 'nosa', fx: 'studs' }], ['{N} SKAKAR PALMEN.', { s: 'PALM! APA^ HATT^', j: 'dansa', fx: 'skak' }], ['DUNS! EN BANAN!', { s: 'PALM APA^ HATT^ BANAN', d: 'hoppa' }], ['APAN VILL HA BANANEN.', { s: 'APA HATT^ BANAN', d: 'nosa' }], ['APAN FÅR BANANEN. {N} FÅR HATTEN.', { s: 'APA BANAN HATT', d: 'dansa', j: 'jubla', fx: 'konfetti' }]],
  [['DET ÄR NATT I SKOGEN.', { s: 'MÅNE', d: 'nosa' }], ['HU! VAD VAR DET?', { s: '', d: 'radd', j: 'radd', fx: 'skak' }], ['DINON BLIR RÄDD.', { s: 'SPÖKE?', d: 'frys' }], ['{N} TAR SIN LAMPA.', { s: 'LAMPA', j: 'peka' }], ['DET VAR BARA EN UGGLA!', { s: 'UGGLA', d: 'hoppa', j: 'jubla' }], ['UGGLAN SA: GOD NATT!', { s: 'UGGLA MÅNE', d: 'sov', j: 'vinka' }]],
  [['{N} HITTAR EN SÄCK.', { s: 'SÄCK', j: 'peka' }], ['DEN ÄR TUNG.', { s: 'SÄCK', j: 'radd' }], ['DINON DRAR. {N} DRAR.', { s: 'SÄCK', d: 'spring', j: 'spring' }], ['SÄCKEN GÅR SÖNDER!', { s: '_blixt', d: 'radd', fx: 'skak' }], ['DEN ÄR FULL AV DIAMANTER!', { s: 'DIAMANT DIAMANT DIAMANT', d: 'hoppa', fx: 'konfetti' }], ['OCH EN KRONA TILL {N}!', { s: 'KRONA', d: 'dansa', j: 'jubla', fx: 'konfetti' }]],
  [['TRE, TVÅ, ETT, NOLL!', { s: 'RAKET', d: 'radd', fx: 'skak' }], ['RAKETEN FLYGER TILL MÅNEN.', { s: 'RAKET> MÅNE', d: 'hoppa' }], ['{N} HOPPAR SOM EN BOLL.', { s: 'BOLL', j: 'hoppa' }], ['EN ROBOT KOMMER.', { s: 'ROBOT', d: 'nosa' }], ['ROBOTEN VILL HA EN VÄN.', { s: 'ROBOT _hjarta', d: 'vinka' }], ['NU HAR ROBOTEN TVÅ VÄNNER!', { s: 'ROBOT', d: 'dansa', j: 'jubla', fx: 'hjartan' }]],
  [['KUNGEN HAR EN ARG DRAKE.', { s: 'KUNG DRAKE', d: 'radd' }], ['DRAKEN KAN INTE SOVA.', { s: 'DRAKE', fx: 'skak' }], ['DÅ LÄSER {N} EN SAGA.', { s: 'DRAKE _bok', j: 'peka' }], ['DRAKEN LYSSNAR.', { s: 'DRAKE _bok', d: 'nosa' }], ['DRAKEN SOVER. SNARK!', { s: 'DRAKE _zzz', d: 'sov' }], ['KUNGEN GER {N} SIN KRONA.', { s: 'KUNG KRONA', j: 'jubla' }], ['{N} ÄR EN LÄSKUNG!', { s: 'KRONA@', d: 'dansa', j: 'jubla', fx: 'fyrverkeri' }]],
].map(l => l.map(([t, x]) => [me(t), x]));

export const RIM = 'HUS MUS|SOL STOL|KO SKO|BIL PIL|TÅG SÅG|KATT HATT|BEN REN|HAND TAND|SNÖ Ö|IS GRIS|LÅS GÅS|GRAN SVAN|BOLL TROLL|PINGVIN DELFIN'.split('|').map(x => x.split(' '));
export const BYT = 'KATT HATT|MUS HUS|BIL PIL|TÅG SÅG|BEN REN|HAND TAND|LÅS GÅS|KATT HATT|HUS MUS|REN BEN'.split('|').map(x => x.split(' '));
export const IHOP = 'SOL ROS SOLROS|SNÖ GUBBE SNÖGUBBE|SMÖR GÅS SMÖRGÅS|POLIS BIL POLISBIL|BLÄCK FISK BLÄCKFISK|BRAND BIL BRANDBIL|VATTEN MELON VATTENMELON'.split('|').map(x => x.split(' '));
export const STAV = Object.fromEntries('A-PA PALM GRO-DA TI-GER PAN-DA E-LE-FANT KRO-KO-DIL PA-PE-GO-JA'.split(' ').map(x => [x.replaceAll('-', ''), x.split('-')]));
export const LYD = { HOPPA: 'hoppa', DANSA: 'dansa', SOV: 'sov', ÄT: 'at', SPRING: 'spring', SNURRA: 'snurra', VINKA: 'vinka', RAPA: 'rapa' };
Object.assign(IPA, { HOPPA: 'h ɔ p - a'.split(' '), DANSA: 'd a n s a'.split(' '), SOV: 's oː v'.split(' '), ÄT: 'ɛː t'.split(' '), SPRING: 's p r ɪ ŋ -'.split(' '), SNURRA: 's n ɵ r - a'.split(' '), VINKA: 'v ɪ ŋ k a'.split(' '), RAPA: 'r ɑː p a'.split(' ') });
// Meningar: [text, vem, var, sak]. Samma saker på olika platser, så att han måste läsa hela meningen.
export const MENING = [['KATTEN ÄR PÅ STOLEN.', 'KATT', 'på', 'STOL'], ['KATTEN ÄR UNDER STOLEN.', 'KATT', 'under', 'STOL'], ['MUSEN ÄR I HATTEN.', 'MUS', 'i', 'HATT'], ['MUSEN ÄR PÅ HATTEN.', 'MUS', 'på', 'HATT'], ['GRODAN ÄR PÅ BILEN.', 'GRODA', 'på', 'BIL'], ['GRODAN ÄR UNDER BILEN.', 'GRODA', 'under', 'BIL'], ['ROBOTEN ÄR I RAKETEN.', 'ROBOT', 'i', 'RAKET'], ['ROBOTEN ÄR PÅ RAKETEN.', 'ROBOT', 'på', 'RAKET'], ['APAN ÄR UNDER SÄNGEN.', 'APA', 'under', '_sang'], ['APAN ÄR PÅ SÄNGEN.', 'APA', 'på', '_sang']];
export const ORDNING = [['DRAKEN ÄR GLAD.', 'DRAKE _hjarta'], ['KUNGEN SER EN MUS.', 'KUNG MUS'], ['EN KO ÄTER GLASS.', 'KO GLASS'], ['DINON SOVER NU.', '_zzz', 'sov'], ['KATTEN HAR EN HATT.', 'KATT HATT'], ['EN ROBOT DANSAR.', 'ROBOT _not', 'dansa'], ['{N} HAR EN DRAKE.', 'DRAKE'], ['{N} KAN LÄSA.', '_bok']].map(([t, ...x]) => [me(t), ...x]);
export const DINONAMN = ['TAGGEN', 'REX', 'BRUNO', 'SMULAN', 'RUFUS', 'DUNDER'];
export const TAL = 'noll ett två tre fyra fem sex sju åtta nio tio elva tolv tretton fjorton femton sexton sjutton arton nitton tjugo'.split(' ');
const TIO = '_ _ tjugo trettio fyrtio femtio sextio sjuttio åttio nittio'.split(' ');
export const tal = n => n < 0 ? 'minus ' + tal(-n) : n <= 20 ? TAL[n] : n < 100 ? TIO[n / 10 | 0] + (n % 10 ? ' ' + TAL[n % 10] : '') : n < 1000 ? (n >= 200 ? TAL[n / 100 | 0] + ' ' : '') + 'hundra' + (n % 100 ? ' ' + tal(n % 100) : '') : String(n);

// Repliker som spelen använder. Allt här finns inspelat.
export const BERÖM = ['Bra!', 'Ja!', 'Wow!', 'Toppen!', 'Snyggt!', 'Perfekt!', 'Hurra!', 'Superbra!', 'Jättebra!', 'Bra jobbat!', 'Du kan!', 'Precis!', 'Fint!'];
export const BERÖM_LÄS = ['Du läser jättebra!', 'Du kan läsa!', 'Vilken läsare du är!'], BERÖM_RÄKNA = ['Du räknar jättebra!', 'Vilken räknare du är!', 'Rätt!'];
export const BERÖM_IGEN = ['Du gav inte upp!', 'Bra kämpat!', 'Det klarade du!', 'Där satt den!'];
export const FEL = ['Prova igen!', 'Nästan!', 'Hoppsan! Prova igen!', 'Titta igen!'];
// Hälsningar med namnet. Ljuden ligger i jag.js. Utan jag.js läses de av enhetens egen röst.
export const MITT = { hej: 'Hej {N}!', valkommen: 'Välkommen till din dinovärld, {N}!', namn: '{N}', saga: 'Vi läser en saga om {N}!', park: 'Det här är din dinopark, {N}!', grattis: 'Grattis på födelsedagen, {N}!', jul: 'God jul, {N}!', klar: 'Grattis, {N}!', bra: ['Bra jobbat, {N}!', 'Heja {N}!', 'Wow, {N}!', 'Snyggt, {N}!', 'Toppen, {N}!', 'Superbra, {N}!', 'Du är grym, {N}!', '{N}, du är bäst!'], las: ['{N} kan läsa!'], rakna: ['{N} kan räkna!'] };
for (const k in MITT) MITT[k] = [].concat(MITT[k]).map(t => t.replace('{N}', cap(N)));
