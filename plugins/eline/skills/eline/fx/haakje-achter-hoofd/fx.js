// haakje-achter-hoofd (laag: behind): staat er vanaf frame 0, zakt heel licht op zijn plek, gaat zacht weg.
// Pas alleen de waarden hieronder aan. Hoogte: top in fx.html (boven de kruin; het hoofd mag de onderkant net raken).
var REGELS = ['Kopieer jij nog steeds', 'je tekst vanuit Claude', 'naar je mail?'];   // haar eigen woorden, 2 of 3 regels
var GROOT = 118;         // lettergrootte; alle regels krimpen samen tot de langste binnen 1000 px past

var blok = document.getElementById('{{ID}}-blok');
REGELS.forEach(function (t) { var d = document.createElement('div'); d.className = '{{ID}}-r'; d.textContent = t; d.setAttribute('data-layout-allow-overlap', ''); d.setAttribute('data-layout-allow-occlusion', ''); blok.appendChild(d); });
var rs = blok.querySelectorAll('.{{ID}}-r'), breed = 0;
rs.forEach(function (el) { el.style.fontSize = GROOT + 'px'; el.style.display = 'inline-block'; breed = Math.max(breed, el.scrollWidth); el.style.display = 'block'; });
if (breed > 1000) rs.forEach(function (el) { el.style.fontSize = Math.floor(GROOT * 1000 / breed) + 'px'; });
gsap.set('#{{ID}}-blok', { opacity: 1 });
tl.fromTo('#{{ID}}-blok', { scale: 1.03, y: -6 }, { scale: 1, y: 0, duration: 0.6, ease: 'power2.out', immediateRender: false }, q(A));
tl.to('#{{ID}}-blok', { opacity: 0, duration: 0.25, ease: 'power1.in' }, q(B - 0.25));
// geen geluid: het haakje staat er al als de video begint
