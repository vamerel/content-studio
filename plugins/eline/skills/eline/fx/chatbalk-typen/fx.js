// chatbalk-typen (laag: top): de balk komt zacht in beeld, de tekst typt letter voor letter, de knop kleurt in de
// accentkleur en tikt. Pas alleen de waarden hieronder aan.
var TEKST = 'Schrijf tien haakjes voor mijn volgende reel';
var SNEL = 0.045;        // seconden per letter
var KNOP = getComputedStyle(document.documentElement).getPropertyValue('--c-accent') || '#444444';

var el = document.getElementById('{{ID}}-getypt');
tl.fromTo('#{{ID}}-balk', { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.35, ease: 'power3.out', immediateRender: false }, q(A));
var start = A + 0.4;
tl.call(function () { el.textContent = ''; }, null, q(A));
for (var i = 1; i <= TEKST.length; i++) {
  (function (n) { tl.call(function () { el.textContent = TEKST.slice(0, n); }, null, q(start + n * SNEL)); })(i);
}
for (var k = 0, t = A; t < B - 0.3; k++, t += 0.53) { tl.set('#{{ID}}-cursor', { opacity: k % 2 ? 0 : 1 }, q(t)); }   // rustig knipperen
var klaar = start + TEKST.length * SNEL + 0.25;
tl.to('#{{ID}}-knop', { backgroundColor: KNOP, duration: 0.15 }, q(klaar));
tl.fromTo('#{{ID}}-knop', { scale: 1 }, { scale: 0.9, duration: 0.08, yoyo: true, repeat: 1, ease: 'power1.inOut', immediateRender: false }, q(klaar + 0.2));
tl.to('#{{ID}}-balk', { y: 20, opacity: 0, duration: 0.25, ease: 'power2.in' }, q(B - 0.25));
// geluid in edit.py: SOUND sfx (A + 0.4, "typing", -16) en (klaar + 0.2, "click", -12); klaar = A + 0.65 + letters x SNEL
