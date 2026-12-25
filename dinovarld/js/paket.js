// En figur eller utsikt är en fil med siffror och några bilder. I den här mappen ligger bilderna som egna filer.
// På sidan ligger allt i samma fil (verkstad/ihop.py gör det), för en sida får ha högst 512 filer, och då blir det färre att hämta.
const hamta = async f => { const r = await fetch(f); if (!r.ok) throw Error(f + ' ' + r.status); return r; };
const bytes = s => { if (Uint8Array.fromBase64) return Uint8Array.fromBase64(s); const t = atob(s), b = new Uint8Array(t.length); for (let i = 0; i < b.length; i++) b[i] = t.charCodeAt(i); return b; };
export const hamtaData = f => hamta(f).then(r => r.json());
// Bilden k ur samma fil om den finns där, annars från sin egen fil
export async function hamtaBildfil(j, k, f) { const s = j.bilder?.[k]; if (!s) return (await hamta(f)).blob(); delete j.bilder[k]; return new Blob([bytes(s)], { type: 'image/webp' }); }
