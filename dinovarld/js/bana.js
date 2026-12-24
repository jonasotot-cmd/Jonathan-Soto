// Springbanan: marken rullar, och träd, hus och raketer kommer emot en. Allt är ritat i samma 3D-program som utsikten bakom.
import * as T from '../lib/three.js';
import { M, V, kam, rnd, en, flack } from './motor.js';
import { BILDER, hamtaBakgrund, hamtaPlan, planbild, slappPlan, bakgrund } from './bakgrund.js';

const data = new Map(), namnen = id => ['vag', 'sida', 'ting'].map(d => `bana-${id}${d}-l`);
const hamtaData = async id => { if (!data.has(id)) { const r = await fetch(`varld/bana-${id}.json`).catch(() => null); if (r?.ok) data.set(id, await r.json()); } return data.has(id); };
export const hamtaBana = id => BILDER.has(id + '-bana') ? Promise.all([hamtaBakgrund(id, 'bana'), hamtaPlan(namnen(id)), hamtaData(id)]).then(l => l.every(Boolean)) : Promise.resolve(false);
// Vad som står var: [sort, avstånd från mitten, meter mellan varje, storlek, förskjutning, bara på vänster eller höger sida]
const VID = {
  is: { dis: ['#b9d0f4', .5], skugga: .38, ting: [['gran1', 13.5, 7.5, 1.15, 0], ['gran2', 9.6, 9, 1, 3], ['gran3', 8, 14, .95, 6], ['gran1', 18, 6, 1.25, 2], ['gran2', 20.5, 7, 1.3, 5], ['flagga', 5.7, 15.75, 1, 1], ['gubbe', 7.4, 42, 1.1, 20], ['kris1', 7.8, 31.5, 1, 9], ['kris2', 6.7, 25.2, .9, 16], ['sten', 7.2, 31.5, .9, 27]] },
  stad: { dis: ['#dde9f2', .42], skugga: .42, ting: [['hus1', 12.5, 28, 1.18, 0], ['hus2', 12.8, 28, 1.18, 7], ['hus3', 12.4, 28, 1.18, 14], ['hus4', 12.7, 28, 1.18, 21], ['trad1', 8.6, 21, 1, 4], ['trad2', 8.3, 21, 1, 15], ['lykta', 6.2, 14, 1.05, 2], ['buske', 7.7, 15.75, .9, 9], ['ros', 7.4, 21, .9, 11], ['kruka', 6.1, 28, .85, 9], ['trad1', 19, 10.5, 1.2, 5]] },
  rymd: { dis: ['#8f89dc', .3], skugga: .5, ting: [['raket', 13.5, 63, 1.35, 12], ['kupol', 15.5, 63, 1.3, 44], ['parabol', 10.5, 42, 1.05, 26], ['bil', 9.8, 63, 1, 58], ['kris1', 7.4, 21, 1, 4], ['kris2', 6.5, 18, .9, 13], ['sten1', 8.6, 15.75, 1, 8], ['sten2', 6.4, 21, .9, 17], ['sten1', 17, 12.6, 1.8, 3], ['kris1', 16, 25.2, 1.6, 15]] },
};
const VARV = 126; // så många meter innan samma sak kommer igen
function remsa(bild, m, { x0, x1, u, per, kant, spegel = 1, ordning }) {
  bild.wrapS = T.ClampToEdgeWrapping; bild.wrapT = T.RepeatWrapping; bild.anisotropy = 8; bild.needsUpdate = true; const g = new T.PlaneGeometry(1, 1), mt = new T.ShadowMaterial({ transparent: true, depthWrite: false, fog: false, toneMapped: false }), rull = { value: 0 };
  mt.onBeforeCompile = s => {
    Object.assign(s.uniforms, { bild: { value: bild }, rull, matt: { value: new T.Vector4(x0, x1, u, per) }, kant: { value: new T.Vector2(...kant) }, spegel: { value: spegel }, morker: { value: m } }); s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vq;void main() { vq=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform sampler2D bild;uniform float rull,spegel,morker;uniform vec4 matt;uniform vec2 kant;varying vec3 vq;void main() {').replace(/gl_FragColor = vec4\( color[^;]*;/, `float x=vq.x*spegel;vec3 c=texture2D(bild,vec2((x-matt.z)/(matt.y-matt.z),(rull-vq.z)/matt.w)).rgb;float k=getShadowMask();c*=mix(vec3(1.-morker)*vec3(.94,1.,1.1),vec3(1.),k);gl_FragColor=vec4(c,smoothstep(-96.,-58.,vq.z)*(1.-smoothstep(kant.x,kant.y,abs(vq.x))));`);
  }; mt.customProgramCacheKey = () => 'remsa';
  const o = new T.Mesh(g, mt); o.rotation.x = -Math.PI / 2; o.scale.set(x1 - x0, 114, 1); o.position.set((x0 + x1) / 2 * spegel, 0, -41); o.receiveShadow = true; o.renderOrder = ordning; o.frustumCulled = false; return { o, rull };
}
// Bygger banan. Svaret flyttar allt d meter mot kameran.
export function bana(id) {
  const D = data.get(id), S = VID[id], [vag, sida, ting] = namnen(id).map(planbild); if (!D || !S || !vag || !sida || !ting || !bakgrund()?.n.startsWith(id + '-bana')) return null;
  const g = new T.Group(), bg = bakgrund().o.material; bg.polygonOffset = true; bg.polygonOffsetFactor = 3; bg.polygonOffsetUnits = 9000; // utsikten ligger bakom det som rullar
  const r = [remsa(sida, S.skugga, { x0: 4.6, x1: 22.2, u: 4.6, per: 17.6, kant: [18.5, 22], ordning: -8 }), remsa(sida.clone(), S.skugga, { x0: 4.6, x1: 22.2, u: 4.6, per: 17.6, kant: [18.5, 22], spegel: -1, ordning: -8 }), remsa(vag, S.skugga, { x0: -5.4, x1: 5.4, u: -5.4, per: 10.8, kant: [4.85, 5.38], ordning: -7 })]; r.forEach(q => g.add(q.o));
  const l = []; for (const [n, x, mellan, s, f] of S.ting) for (const sd of [-1, 1]) for (let z = sd > 0 ? mellan * .5 : 0; z < VARV - .01; z += mellan) l.push({ q: D.ting[n], x: sd * (x + rnd(-.35, .35) + (x > 15 ? rnd(-1.5, 1.5) : 0)), z: -((z + f) % VARV) + 12, s: s * rnd(.92, 1.1), sp: n.startsWith('hus') ? sd > 0 : Math.random() < .5 });
  const N = l.length, pg = new T.PlaneGeometry(1, 1), ruta = new T.InstancedBufferAttribute(new Float32Array(N * 4), 4); ruta.setUsage(T.DynamicDrawUsage); pg.setAttribute('ruta', ruta);
  const mt = new T.MeshBasicMaterial({ map: ting, transparent: true, depthWrite: false, toneMapped: false, fog: false }), disf = new T.Color(S.dis[0]); mt.onBeforeCompile = s => { s.uniforms.disf = { value: disf }; s.uniforms.dis = { value: S.dis[1] }; s.vertexShader = s.vertexShader.replace('void main() {', 'attribute vec4 ruta;varying float vz;void main() {').replace('#include <uv_vertex>', '#include <uv_vertex>\nvMapUv=ruta.xy+uv*ruta.zw;').replace('#include <project_vertex>', '#include <project_vertex>\nvz=-mvPosition.z;'); s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform vec3 disf;uniform float dis;varying float vz;void main() {').replace('#include <opaque_fragment>', 'outgoingLight=mix(outgoingLight,disf,smoothstep(30.,125.,vz)*dis);diffuseColor.a*=smoothstep(128.,104.,vz);\n#include <opaque_fragment>'); }; mt.customProgramCacheKey = () => 'banting';
  const m = new T.InstancedMesh(pg, mt, N), f = flack(1, .42, '#1a1236'), sk = new T.InstancedMesh(f.geometry, f.material, N); m.frustumCulled = sk.frustumCulled = false; m.renderOrder = -5; sk.renderOrder = -6; f.material.fog = false; g.add(sk, m); const d = new T.Object3D(), platt = new T.Quaternion().setFromEuler(new T.Euler(-Math.PI / 2, 0, 0)), upp = V();
  const kor = dd => {
    for (const q of r) q.rull.value += dd; for (const p of l) { p.z += dd; if (p.z > 12) p.z -= VARV; } l.sort((a, b) => a.z - b.z); upp.set(0, 1, 0).applyQuaternion(kam.quaternion);
    l.forEach((p, i) => { const [u, v, w, h, W, H, ax, ay] = p.q, b = W * p.s, a = p.sp ? 1 - ax : ax; ruta.setXYZW(i, p.sp ? u + w : u, v, p.sp ? -w : w, h); d.quaternion.copy(kam.quaternion); d.position.set(p.x + (.5 - a) * b, 0, p.z).addScaledVector(upp, (.5 - ay) * H * p.s); d.scale.set(b, H * p.s, 1); d.updateMatrix(); m.setMatrixAt(i, d.matrix); d.quaternion.copy(platt); d.position.set(p.x + b * .10, .02, p.z); d.scale.set(b * 1.25, b * .75, 1); d.updateMatrix(); sk.setMatrixAt(i, d.matrix); });
    ruta.needsUpdate = m.instanceMatrix.needsUpdate = sk.instanceMatrix.needsUpdate = true;
  }; kor(0);
  return { g, kor, bort() { g.removeFromParent(); bg.polygonOffset = false; m.dispose(); sk.dispose(); r.forEach(q => { q.o.material.dispose(); q.o.geometry.dispose(); }); mt.dispose(); pg.dispose(); slappPlan(namnen(id)); } };
}
