// cta-handschrift (laag: top): de zin schrijft zich van links naar rechts, daarna tekent de pijl zich.
// Pas alleen de waarden hieronder aan. Positie: left/top in fx.html (de pijl wijst standaard naar rechtsonder).
var ZIN = 'Reageer met HAAKJE';
var SCHRIJF = 1.1;       // seconden voor het schrijven

document.getElementById('{{ID}}-schrift').textContent = ZIN;
var lijn = document.getElementById('{{ID}}-lijn'), punt = document.getElementById('{{ID}}-punt');
[lijn, punt].forEach(function (p) { var l = p.getTotalLength(); gsap.set(p, { strokeDasharray: l, strokeDashoffset: l }); });
tl.fromTo('#{{ID}}-schrift', { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)', duration: SCHRIJF, ease: 'none', immediateRender: false }, q(A + 0.05));
tl.to(lijn, { strokeDashoffset: 0, duration: 0.45, ease: 'power1.inOut' }, q(A + SCHRIJF + 0.1));
tl.to(punt, { strokeDashoffset: 0, duration: 0.2, ease: 'power1.out' }, q(A + SCHRIJF + 0.5));
// geluid in edit.py: SOUND sfx (A, "clicks-run", -22) tijdens het schrijven
