// Minimal DOM-diff: uppdaterar befintliga element i stället för att ersätta dem.
// Det gör att knappar inte byts ut mitt i en tryckning på iPhone.
export function morph(target, html) {
  const tpl = document.createElement('template');
  tpl.innerHTML = html;
  patchChildren(target, tpl.content);
}

function sameNode(a, b) {
  if (a.nodeType !== b.nodeType || a.nodeName !== b.nodeName) return false;
  if (a.nodeType === 1 && a.getAttribute('data-key') !== b.getAttribute('data-key')) return false;
  return true;
}

function patchChildren(a, b) {
  const an = [...a.childNodes];
  const bn = [...b.childNodes];
  bn.forEach((nb, i) => {
    const na = an[i];
    if (!na) { a.appendChild(nb); return; }
    if (!sameNode(na, nb)) { a.replaceChild(nb, na); return; }
    if (na.nodeType !== 1) {
      if (na.nodeValue !== nb.nodeValue) na.nodeValue = nb.nodeValue;
      return;
    }
    for (const at of [...na.attributes]) if (!nb.hasAttribute(at.name)) na.removeAttribute(at.name);
    for (const at of [...nb.attributes]) if (na.getAttribute(at.name) !== at.value) na.setAttribute(at.name, at.value);
    patchChildren(na, nb);
  });
  for (let i = an.length - 1; i >= bn.length; i--) a.removeChild(an[i]);
}
