// lijstje-afvinken (laag: top): de kaart komt zacht in beeld met alle punten, elk punt vinkt zich af op zijn woord.
// Pas alleen de waarden hieronder aan. De tekst is haar eigen woorden, kort (hoogstens vijf woorden per punt).
var KOP = 'Drie dingen';           // de kop boven het lijstje; '' = geen kop
var PUNTEN = [                     // tekst en het woord waarop het vinkje komt
  { tekst: 'Eerste punt', woord: 'eerste' },
  { tekst: 'Tweede punt', woord: 'tweede' },
  { tekst: 'Derde punt', woord: 'derde' }
];
var kop = document.getElementById('{{ID}}-kop'), lijst = document.getElementById('{{ID}}-lijst');
if (KOP) kop.textContent = KOP; else kop.style.display = 'none';
var NS = 'http://www.w3.org/2000/svg';
PUNTEN.forEach(function (p, i) {
  var r = document.createElement('div'); r.className = '{{ID}}-punt';
  r.innerHTML = '<div class="{{ID}}-vak"><div class="{{ID}}-vul" id="{{ID}}-vul' + i + '"></div>' +
    '<svg class="{{ID}}-vink" viewBox="0 0 52 52" width="52" height="52"><path id="{{ID}}-v' + i + '" d="M14 27 L23 36 L39 17" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="40" stroke-dashoffset="40"/></svg></div>' +
    '<span id="{{ID}}-t' + i + '"></span>';
  lijst.appendChild(r); document.getElementById('{{ID}}-t' + i).textContent = p.tekst;
});
tl.fromTo('#{{ID}}-kaart', { y: 70, opacity: 0, scale: 0.97 }, { y: 0, opacity: 1, scale: 1, duration: 0.45, ease: 'power3.out', immediateRender: false }, q(A));
var vorig = A + 0.4;
PUNTEN.forEach(function (p, i) {
  var t = wordAt(p.woord, A); if (t === null || t > B - 0.3) t = vorig + 1.0;
  t = Math.max(t, vorig + 0.3);
  tl.to('#{{ID}}-vul' + i, { opacity: 1, duration: 0.16 }, q(t));
  tl.fromTo('#{{ID}}-v' + i, { strokeDashoffset: 40 }, { strokeDashoffset: 0, duration: 0.28, ease: 'power2.out', immediateRender: false }, q(t + 0.06));
  tl.to('#{{ID}}-t' + i, { opacity: 0.55, duration: 0.25 }, q(t + 0.15));
  vorig = t;
});
tl.to('#{{ID}}-kaart', { y: 40, opacity: 0, duration: 0.3, ease: 'power2.in' }, q(B - 0.3));
// geluid in edit.py: SOUND sfx per vinkje (tijd van het woord, "tick", -16)
