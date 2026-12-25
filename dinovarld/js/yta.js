// De färdigmålade figurerna: ett nät med ben, en färgbild och en strukturbild (lutning, skugga i vecken och blankhet).
// Gör också skuggorna mjuka utan prickar och ritar ögon med djup.
import * as T from '../lib/three.js';
import { TID } from './lera.js';

// Mjuka skuggor utan korn: 7 × 7 punkter i sexton hämtningar i stället för fem slumpade
{ const C = T.ShaderChunk, a = 'float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;', i = C.shadowmap_pars_fragment.indexOf(a), j = C.shadowmap_pars_fragment.indexOf('* 0.2;', i); if (i > 0 && j > 0) C.shadowmap_pars_fragment = C.shadowmap_pars_fragment.slice(0, i) + `vec2 sp=shadowCoord.xy*shadowMapSize,bp=floor(sp+.5);float s=sp.x+.5-bp.x,t=sp.y+.5-bp.y;bp=(bp-.5)*texelSize;
	vec4 uw=vec4(6.-5.*s,28.-11.*s,11.*s+17.,5.*s+1.),vw=vec4(6.-5.*t,28.-11.*t,11.*t+17.,5.*t+1.),uo=vec4((5.-4.*s)/uw.x-3.,(16.-4.*s)/uw.y-1.,(7.*s+5.)/uw.z+1.,s/uw.w+3.)*texelSize.x,vo=vec4((5.-4.*t)/vw.x-3.,(16.-4.*t)/vw.y-1.,(7.*t+5.)/vw.z+1.,t/vw.w+3.)*texelSize.y;shadow=0.;
	for(int y=0;y<4;y++)for(int x=0;x<4;x++)shadow+=uw[x]*vw[y]*texture(shadowMap,vec3(bp+vec2(uo[x],vo[y]),shadowCoord.z));shadow/=2704.;` + C.shadowmap_pars_fragment.slice(j + 6); }

// ---------- Hämta ----------
const redan = new Map(); async function packaUpp(b64) { const b = Uint8Array.from(atob(b64), c => c.charCodeAt(0)); return new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()); }
function geometri(h, B) {
  const n = h.n, m = h.m; let o = 0; const d16 = k => { const r = new Uint16Array(k), a = o, b = o + k; o += 2 * k; for (let i = 0; i < k; i++) r[i] = B[a + i] | B[b + i] << 8; return r; }, summa = k => { const d = d16(k); let v = 0; for (let i = 0; i < k; i++) d[i] = v = v + d[i] & 65535; return d; };
  const P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2); for (let a = 0; a < 3; a++) { const d = summa(n), l = h.lo[a], s = (h.hi[a] - l) / 65535; for (let i = 0; i < n; i++) P[i * 3 + a] = l + d[i] * s; }
  { const a = summa(n), b = summa(n); for (let i = 0; i < n; i++) { let x = a[i] / 4095 * 2 - 1, y = b[i] / 4095 * 2 - 1; const z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { const u = (1 - Math.abs(y)) * (x >= 0 ? 1 : -1); y = (1 - Math.abs(x)) * (y >= 0 ? 1 : -1); x = u; } const l = 1 / Math.hypot(x, y, z); N[i * 3] = x * l; N[i * 3 + 1] = y * l; N[i * 3 + 2] = z * l; } }
  { const a = summa(n), b = summa(n); for (let i = 0; i < n; i++) { U[i * 2] = a[i] / 65535; U[i * 2 + 1] = b[i] / 65535; } }
  const I = n > 65535 ? new Uint32Array(m) : new Uint16Array(m), d = d16(m), e = h.x ? d16(m) : null; let v = 0; for (let i = 0; i < m; i++) { const z = d[i] + (e ? e[i] * 65536 : 0); v += z & 1 ? -(z + 1 >>> 1) : z >>> 1; I[i] = v; }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 3)); g.setAttribute('uv', new T.BufferAttribute(U, 2));
  if (h.s) { const S = new Uint8Array(n * 4), W = new Float32Array(n * 4); for (let a = 0; a < 4; a++) for (let i = 0; i < n; i++) S[i * 4 + a] = B[o++]; for (let a = 0; a < 4; a++) for (let i = 0; i < n; i++) W[i * 4 + a] = B[o++]; for (let i = 0; i < n; i++) { let t = 0; for (let a = 0; a < 4; a++) t += W[i * 4 + a]; for (let a = 0; a < 4; a++) W[i * 4 + a] /= t || 1; } g.setAttribute('skinIndex', new T.BufferAttribute(S, 4)); g.setAttribute('skinWeight', new T.BufferAttribute(W, 4)); }
  if (h.z) { const Z = new Float32Array(n); for (let i = 0; i < n; i++) Z[i] = B[o++]; g.setAttribute('zon', new T.BufferAttribute(Z, 1)); }
  g.setIndex(new T.BufferAttribute(I, 1)); g.computeBoundingSphere(); g.computeBoundingBox(); return g;
}
async function bitmap(f, storlek) { const r = await fetch(f); if (!r.ok) throw Error(f + ' ' + r.status); const b = await r.blob(), o = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }; try { return await createImageBitmap(b, storlek ? { ...o, resizeWidth: storlek, resizeHeight: storlek, resizeQuality: 'high' } : o); } catch { return createImageBitmap(b); } }
const fast = t => { t.flipY = false; t.wrapS = t.wrapT = T.ClampToEdgeWrapping; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t; };
// Strukturbilden ligger som fyra gråa rutor: lutning i två led, skugga och blankhet. De läggs ihop till en bild med fyra kanaler.
function ihop(b) { const S = b.width >> 1, k = document.createElement('canvas'); k.width = k.height = S; const x = k.getContext('2d', { willReadFrequently: true }), ut = new Uint8Array(S * S * 4); for (let q = 0; q < 4; q++) { x.drawImage(b, (q & 1) * S, (q >> 1) * S, S, S, 0, 0, S, S); const d = x.getImageData(0, 0, S, S).data; for (let i = 0; i < S * S; i++) ut[i * 4 + q] = d[i * 4 + 1]; } const t = new T.DataTexture(ut, S, S, T.RGBAFormat, T.UnsignedByteType); return fast(t); }
// Färgbilden är alltid helt ogenomskinlig. Var mönstret eller metallen sitter ligger i en egen grå bild, så att alla webbläsare läser det lika.
function medMask(f, m) { const S = f.width, k = document.createElement('canvas'); k.width = k.height = S; const x = k.getContext('2d', { willReadFrequently: true }); x.drawImage(f, 0, 0, S, S); const ut = new Uint8Array(x.getImageData(0, 0, S, S).data.buffer); x.drawImage(m, 0, 0, S, S); const a = x.getImageData(0, 0, S, S).data; for (let i = 0; i < a.length; i += 4) ut[i + 3] = a[i + 1]; return new T.DataTexture(ut, S, S, T.RGBAFormat, T.UnsignedByteType); }
// Hämtar en figur och lägger den i listan över färdiga nät. Svarar sant om det gick.
// liten: halva storleken på bilderna, när många figurer visas små på en gång.
const sma = new Set();
export function slappYta(id, FARDIG, gammal) { if (!redan.has(id) || !FARDIG.has(id)) return; const g = FARDIG.get(id)(), y = g.userData.yta; if (!y) return; redan.delete(id); sma.delete(id); for (const [k, m] of matt) if (k.startsWith(id + ',')) { m.dispose(); matt.delete(k); } y.f.dispose(); y.f.image?.close?.(); y.n.dispose(); g.dispose(); if (gammal) FARDIG.set(id, gammal); else FARDIG.delete(id); }
export function hamtaYta(id, FARDIG, vid, liten) {
  if (sma.has(id) && !liten) slappYta(id, FARDIG); if (liten && !redan.has(id)) sma.add(id);
  if (!redan.has(id)) redan.set(id, (async () => { try { const [j, f, n] = await Promise.all([fetch(`figur/${id}.json`).then(r => { if (!r.ok) throw Error(id + ' ' + r.status); return r.json(); }), bitmap(`figur/${id}-f.webp`, liten && 512), bitmap(`figur/${id}-n.webp`, liten && 1024)]), mask = j.h.ma ? await bitmap(`figur/${id}-m.webp`) : null, B = await packaUpp(j.z), g = geometri(j.h, B), F = fast(mask ? medMask(f, mask) : new T.Texture(f)); F.colorSpace = T.SRGBColorSpace; g.userData.yta = { id, f: F, n: ihop(n), mun: !!j.h.mun, me: !!j.h.me }; n.close?.(); if (mask) { mask.close?.(); f.close?.(); } FARDIG.set(id, () => g); vid?.(); return true; } catch (e) { redan.delete(id); console.warn('figur', id, String(e)); return false; } })()); return redan.get(id);
}

// ---------- Yta ----------
const matt = new Map();
// sss: hur mycket ljuset letar sig in i ytan (rött längst). kant: ljus i konturen. djup: hur mycket strukturen syns.
// toner: en färg och en mönsterfärg för varje del (hud, tröja …), går att byta efteråt i m.userData.toner
export function ytmat(y, { c = '#ffffff', c2 = '', sss = [.34, .2, .15], env = 1, kant = .2, djup = 1, metall = 0, sida = T.FrontSide, toner = 0 } = {}) {
  const id = [y.id, c, c2, sss, env, kant, djup, metall, sida].join(); if (!toner && matt.has(id)) return matt.get(id);
  const tn = { uT: { value: Array.from({ length: toner }, () => new T.Color('#fff')) }, uT2: { value: Array.from({ length: toner }, () => new T.Color('#fff')) } }, m = new T.MeshStandardMaterial({ map: y.f, color: c, roughness: 1, metalness: metall ? 1 : 0, envMapIntensity: env, side: sida });
  if (toner) m.userData.toner = tn;
  m.onBeforeCompile = s => {
    if (toner) { Object.assign(s.uniforms, tn); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float zon;varying float vZon;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvZon=zon;'); }
    Object.assign(s.uniforms, { uN: { value: y.n }, uSss: { value: new T.Vector3(...sss) }, uDjup: { value: djup }, uKant: { value: kant }, uC2: { value: new T.Color(c2 || c) } });
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D uN;uniform vec3 uSss,uC2;uniform float uDjup,uKant;' + (toner ? `varying float vZon;uniform vec3 uT[${toner}],uT2[${toner}];` : ''))
      .replace('#include <map_fragment>', `vec4 yF=texture2D(map,vMapUv);${toner ? 'int zi=int(vZon+.5);diffuseColor.rgb=mix(uT2[zi],uT[zi],yF.a)*yF.rgb;' : c2 ? 'diffuseColor.rgb=mix(uC2,diffuseColor.rgb,yF.a)*yF.rgb;' : 'diffuseColor.rgb*=yF.rgb;'}${metall ? 'diffuseColor.rgb*=mix(vec3(1.),vec3(1.06,.93,.9),(1.-yF.a)*smoothstep(.2,.55,diffuseColor.r-diffuseColor.b));' : ''}vec4 yN=texture2D(uN,vMapUv);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=yN.a;').replace('#include <metalnessmap_fragment>', metall ? 'float metalnessFactor=(1.-yF.a)*.8;' : 'float metalnessFactor=0.;')
      .replace('#include <normal_fragment_maps>', `vec3 slat_=normal;{vec2 d=(yN.xy*2.-1.)*uDjup;float z=sqrt(max(.05,1.-dot(d,d)));vec3 q0=dFdx(-vViewPosition),q1=dFdy(-vViewPosition);vec2 s0=dFdx(vMapUv),s1=dFdy(vMapUv);vec3 q1p=cross(q1,normal),q0p=cross(normal,q0),Tt=q1p*s0.x+q0p*s1.x,Bb=q1p*s0.y+q0p*s1.y;float det=max(dot(Tt,Tt),dot(Bb,Bb)),sc=det==0.?0.:inversesqrt(det);normal=normalize(Tt*sc*d.x+Bb*sc*d.y+normal*z);}`)
      .replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\niblIrradiance=mix(vec3(dot(iblIrradiance,vec3(.35,.5,.15))),iblIrradiance,.4);' + (metall ? 'radiance=mix(vec3(dot(radiance,vec3(.35,.5,.15))),radiance,mix(1.,.3,metalnessFactor))*(1.+.6*metalnessFactor);' : ''))
      .replace('#include <aomap_fragment>', `{float o=yN.z;vec3 o3=mix(vec3(o),vec3(1.),.4*diffuseColor.rgb*(1.-o));reflectedLight.indirectDiffuse*=o3;reflectedLight.directDiffuse*=mix(1.,o,.3);
	float nv=saturate(dot(normal,geometryViewDir));reflectedLight.indirectSpecular*=saturate(pow(nv+o,exp2(-16.*roughnessFactor-1.))-1.+o);reflectedLight.directSpecular*=mix(1.,o,.6);
	#if NUM_DIR_LIGHTS > 0
	float nl=dot(normalize(mix(normal,slat_,.55)),directionalLights[0].direction);vec3 w=clamp((vec3(nl)+uSss)/(1.+uSss),0.,1.);w=max(w*w*(.55+.45*w)-vec3(max(nl,0.))*.9,0.);reflectedLight.directDiffuse+=w*directionalLights[0].color*BRDF_Lambert(diffuseColor.rgb)*mix(1.,o,.6);
	#endif
	float kf=pow(1.-saturate(dot(geometryViewDir,slat_)),3.)*uKant*o;reflectedLight.indirectDiffuse+=kf*(.3+.7*saturate(slat_.y*.5+.5))*(.35+diffuseColor.rgb)*ambientLightColor*3.;}`);
  };
  m.customProgramCacheKey = () => 'yta' + (toner ? 't' + toner : c2 ? 'b' : 'a') + metall; if (!toner) matt.set(id, m); return m;
}

// ---------- Ögon ----------
// Klotet har en iris som ligger en bit in, bakom en blank hinna. Glimten sitter still när blicken rör sig.
const klot = new T.SphereGeometry(1, 40, 28), lockform = (() => { const p = []; for (let i = 0; i <= 18; i++) { const a = i / 18 * Math.PI / 2; p.push(new T.Vector2(Math.sin(a) * 1.1, Math.cos(a) * 1.1)); } for (let i = 1; i <= 6; i++) { const a = i / 6 * Math.PI; p.push(new T.Vector2(1.06 + Math.cos(a) * .04, -Math.sin(a) * .05)); } return new T.LatheGeometry(p.reverse(), 40); })();
function ogonmat(iris, stor) {
  const m = new T.MeshStandardMaterial({ color: '#ffffff', roughness: .1, envMapIntensity: 1.1 }); m.userData.u = { uIris: { value: new T.Color(iris) }, uVr: { value: new T.Matrix3() }, uLock: { value: 1 }, uStor: { value: stor } };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, m.userData.u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO,vK;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;vK=(inverse(modelViewMatrix)*vec4(0.,0.,0.,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vO,vK;uniform vec3 uIris;uniform mat3 uVr;uniform float uLock,uStor;').replace('#include <map_fragment>', `
	vec3 op=normalize(vO),ov=normalize(vK-vO),og=uVr*op;float zr=sqrt(1.-uStor*uStor)-.03;vec3 rr=refract(-ov,op,.72);float tt=(zr-op.z)/min(rr.z,-.15);vec2 iq=op.xy+rr.xy*max(tt,0.);
	float ro=length(iq)/uStor,ia=atan(iq.y,iq.x),fw=fwidth(ro)+.004;float fi=.5+.2*sin(ia*23.+sin(ia*7.)*2.4+ro*5.)+.18*sin(ia*41.+1.3-ro*7.)+.12*sin(ia*71.+ro*9.);
	vec3 ic=uIris*(.42+.95*fi)*(1.18-.42*iq.y/uStor)*mix(1.5,1.,smoothstep(.45,.75,ro));ic=mix(ic,uIris*.16,smoothstep(.76,1.,ro));ic=mix(ic,uIris*vec3(1.7,1.6,1.4)+.03,smoothstep(.62,.52,ro)*.35);ic=mix(vec3(.006,.004,.008),ic,smoothstep(.47-fw,.52+fw,ro));
	float ig=smoothstep(uStor-fw*uStor-.012,uStor+fw*uStor+.012,length(op.xy));if(op.z<0.)ig=1.;vec3 vit=mix(vec3(.93,.92,.9),vec3(.86,.72,.68),smoothstep(.75,1.,length(op.xy))*.6);diffuseColor.rgb=mix(ic,vit,ig);
	float la=uLock,sk=smoothstep(-.12,.5,dot(og,vec3(0.,cos(la),sin(la))));diffuseColor.rgb*=mix(vec3(1.),vec3(.42,.36,.4),sk*.85);diffuseColor.rgb*=mix(.62,1.,smoothstep(-1.,-.55,og.y));
	float gl=smoothstep(.2,.165,length((og.xy-vec2(-.3,.36))*vec2(1.,.92)))+.75*smoothstep(.1,.075,length(og.xy-vec2(.3,-.32)));if(og.z<0.)gl=0.;`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=vec3(1.,.99,.97)*gl*1.1;');
  }; m.customProgramCacheKey = () => 'oga'; return m;
}
export class Oga2 extends T.Group {
  constructor(r, lock, iris, { stor = .74 } = {}) { super(); this.kula = new T.Mesh(klot, ogonmat(iris, stor)); this.add(this.kula); const l = new T.MeshStandardMaterial({ color: lock, roughness: .5, envMapIntensity: 1 }); this.lock = new T.Mesh(lockform, l); this.add(this.lock); this.scale.setScalar(r); this.oppen = 1; this.kula.onBeforeRender = () => { const u = this.kula.material.userData.u; this.kula.updateMatrix(); u.uVr.value.setFromMatrix4(this.kula.matrix); u.uLock.value = this.lock.rotation.x; }; }
  satt(o) { this.lock.rotation.x = 1.62 + (-.78 - 1.62) * o; }
}
