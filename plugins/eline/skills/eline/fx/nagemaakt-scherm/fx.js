// nagemaakt-scherm (laag: top): het venster komt zacht in beeld, de muis gaat op elk woord naar de stap en klikt, de
// plek licht op in de accentkleur. Pas alleen de waarden hieronder aan.
var TITEL = '';            // tekst in de balk bovenin, bijvoorbeeld 'Instellingen'; '' = leeg
// De stappen, in de volgorde waarin ze ze noemt. plek: 'menu' (links in het menu), 'lijst' (een rij in het venster)
// of 'knop' (een knop). woord = het woord waarop de muis klikt; na = zoek het woord pas na deze tijd (seconden).
var STAPPEN = [
  { tekst: 'Aanpassen', plek: 'menu', woord: 'aanpassen', na: 0 },
  { tekst: 'Connectors', plek: 'menu', woord: 'connectors', na: 0 },
  { tekst: 'Verbinden', plek: 'knop', woord: 'verbinden', na: 0 }
];
var LEEG_MENU = 3;         // hoeveel lege regels het menu extra heeft (rust, geen verzonnen woorden)
var LEEG_RIJEN = 3;        // hoeveel lege rijen het venster heeft
// Een echte schermafbeelding: SCHERM = 'scherm.png' (in deze map, 900 breed). Geef elke stap dan x en y: de plek op
// de afbeelding in pixels (0,0 = linksboven van het venster onder de balk). De menu- en lijstregels hierboven vervallen.
var SCHERM = '';
var VOOR = 0.45;           // seconden dat de muis onderweg is naar een stap

var R = document.getElementById('{{ID}}-kaart');
var menu = document.getElementById('{{ID}}-menu'), rijen = document.getElementById('{{ID}}-rijen');
document.getElementById('{{ID}}-titel').textContent = TITEL;
function maak(cls, tekst) {
  var d = document.createElement('div'); d.className = cls;
  if (tekst) { var li = document.createElement('div'); li.className = '{{ID}}-licht'; d.appendChild(li);
    var w = document.createElement('span'); w.className = '{{ID}}-woord'; w.textContent = tekst; d.appendChild(w); }
  else { var l = document.createElement('div'); l.className = '{{ID}}-leeg'; d.appendChild(l); }
  return d;
}
var doelen = [];
if (SCHERM) {
  var img = document.getElementById('{{ID}}-scherm'); img.src = 'fx/{{ID}}/' + SCHERM; img.style.display = 'block';
  menu.style.display = 'none'; document.getElementById('{{ID}}-inhoud').style.display = 'none';
  STAPPEN.forEach(function (s) { doelen.push({ x: s.x || 450, y: (s.y || 400) + 56, el: null }); });
} else {
  var rijKnop = null;
  STAPPEN.forEach(function (s, i) {
    var d;
    if (s.plek === 'menu') { d = maak('{{ID}}-item', s.tekst); menu.appendChild(d); }
    else if (s.plek === 'lijst') { d = maak('{{ID}}-rij', s.tekst); rijen.appendChild(d); rijKnop = d; }
    else { d = maak('{{ID}}-knop', s.tekst); if (rijKnop) rijKnop.appendChild(d); else { d.className += ' {{ID}}-los'; R.appendChild(d); } }
    doelen[i] = { el: d };
  });
  for (var m = 0; m < LEEG_MENU; m++) menu.appendChild(maak('{{ID}}-item'));
  for (var r = 0; r < LEEG_RIJEN; r++) rijen.appendChild(maak('{{ID}}-rij'));
  // knoppen zonder lijstrij in het venster: onderaan rechts (al gezet); waar staat alles? (de kaart is niet geschaald)
  doelen.forEach(function (d) {
    var b = d.el.getBoundingClientRect(), k = R.getBoundingClientRect();
    d.x = b.left - k.left + Math.min(b.width * 0.5, 150); d.y = b.top - k.top + b.height * 0.55;
  });
}
var ACC = getComputedStyle(document.documentElement).getPropertyValue('--c-accent').trim() || '#555555';
var INK = getComputedStyle(document.documentElement).getPropertyValue('--c-ink').trim() || '#222222';
gsap.set('#{{ID}}-muis', { x: 760, y: 900, opacity: 0 });
tl.fromTo('#{{ID}}-kaart', { y: 70, opacity: 0, scale: 0.97 }, { y: 0, opacity: 1, scale: 1, duration: 0.45, ease: 'power3.out', immediateRender: false }, q(A));
tl.fromTo('#{{ID}}-muis', { opacity: 0 }, { opacity: 1, duration: 0.25, immediateRender: false }, q(A + 0.3));
var vorig = A + 0.5;
STAPPEN.forEach(function (s, i) {
  var d = doelen[i], t = wordAt(s.woord, Math.max(A, s.na || 0));
  if (t === null || t > B - 0.3) t = vorig + 1.2;            // het woord niet gevonden: een rustige pauze na de vorige stap
  t = Math.max(t, vorig + VOOR + 0.1);
  tl.to('#{{ID}}-muis', { x: d.x, y: d.y, duration: VOOR, ease: 'power2.inOut' }, q(t - VOOR));
  tl.fromTo('#{{ID}}-muis', { scale: 1 }, { scale: 0.86, duration: 0.08, yoyo: true, repeat: 1, ease: 'power1.inOut', transformOrigin: '0 0', immediateRender: false }, q(t));
  tl.set('#{{ID}}-ring', { x: d.x, y: d.y }, q(t));
  tl.fromTo('#{{ID}}-ring', { scale: 0.4, opacity: 0.9 }, { scale: 1.3, opacity: 0, duration: 0.45, ease: 'power2.out', immediateRender: false }, q(t));
  if (d.el) {
    // de plek licht op: een menuregel of rij zacht in de accentkleur, een knop helemaal; een menuregel blijft gekozen
    // tot de volgende menuregel, zo zie je waar je bent
    var knop = s.plek === 'knop', licht = d.el.querySelector('.{{ID}}-licht'), woord = d.el.querySelector('.{{ID}}-woord');
    tl.to(licht, { opacity: knop ? 1 : 0.16, duration: 0.18 }, q(t + 0.05));
    tl.to(woord, { color: knop ? '#FFFFFF' : ACC, duration: 0.18 }, q(t + 0.05));
    if (s.plek === 'menu') for (var j = i + 1; j < STAPPEN.length; j++) if (STAPPEN[j].plek === 'menu') {
      var tn = wordAt(STAPPEN[j].woord, Math.max(A, STAPPEN[j].na || 0));
      if (tn !== null && tn < B) { tl.to(licht, { opacity: 0, duration: 0.18 }, q(tn + 0.05)); tl.to(woord, { color: INK, duration: 0.18 }, q(tn + 0.05)); }
      break;
    }
  }
  vorig = t;
});
tl.to('#{{ID}}-kaart', { y: 40, opacity: 0, duration: 0.3, ease: 'power2.in' }, q(B - 0.3));
// geluid in edit.py: SOUND sfx per stap (tijd van het woord, "click", -14)
