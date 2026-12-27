// getal-telt-op (laag: top): het blok komt in beeld, het getal telt in TELTIJD seconden op tot WAARDE (eindigt op het
// woord als WOORD gevonden wordt), de regel eronder komt zacht mee. Pas alleen de waarden hieronder aan.
var WAARDE = 100;          // het getal dat ze noemt
var VOOR = '', NA = '';    // tekens ervoor of erna, bijvoorbeeld VOOR = '€ ' of NA = '%'
var REGEL = '';            // korte regel eronder in haar woorden; '' = geen regel
var WOORD = null;          // het woord waarop de telling klaar is, bijvoorbeeld 'honderd'; null = na TELTIJD
var TELTIJD = 1.1;         // seconden tellen
var el = document.getElementById('{{ID}}-getal'), rg = document.getElementById('{{ID}}-regel');
rg.textContent = REGEL; if (!REGEL) rg.style.display = 'none';
var fmt = function (n) { return VOOR + Math.round(n).toLocaleString('nl-NL') + NA; };
var eind = WOORD ? (wordAt(WOORD, A) || A + 0.3 + TELTIJD) : A + 0.3 + TELTIJD;
var begin = Math.max(A + 0.2, eind - TELTIJD);
tl.fromTo('#{{ID}}-blok', { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 0.35, ease: 'power3.out', immediateRender: false }, q(A));
var F = 30, n = Math.max(1, Math.round((eind - begin) * F));
for (var i = 0; i <= n; i++) {
  (function (k) { var p = 1 - Math.pow(1 - k / n, 3); tl.call(function () { el.textContent = fmt(WAARDE * p); }, null, q(begin + k / F)); })(i);
}
tl.call(function () { el.textContent = fmt(0); }, null, q(A));
tl.to('#{{ID}}-blok', { y: 30, opacity: 0, duration: 0.3, ease: 'power2.in' }, q(B - 0.3));
// geluid in edit.py: SOUND sfx (begin, "clicks-run", -24) en (eind, "tick", -16)
