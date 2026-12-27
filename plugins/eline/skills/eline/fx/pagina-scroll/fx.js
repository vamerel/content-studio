// pagina-scroll (laag: top): de kaart komt zacht omhoog, de pagina scrolt in één rustige beweging naar beneden,
// de kaart gaat zacht weg. Pas alleen de waarden hieronder aan.
var ADRES = '';          // tekst in de adresbalk, bijvoorbeeld 'jouwsite.nl'; '' = leeg
var HOOGTE = 2600;       // hoogte van pagina.png op 900 breed (Eline meet dit bij het klaarzetten)
var TOT = 0.7;           // hoe ver de pagina scrolt: 0 = niet, 1 = helemaal naar onder
var STOP = null;         // of een woord waarop de scroll stopt, bijvoorbeeld 'prijs'; null = scrolt tot vlak voor het eind

document.getElementById('{{ID}}-adres').textContent = ADRES;
var eind = STOP ? (wordAt(STOP, A) || B - 0.6) : B - 0.6;
var weg = Math.max(0, (HOOGTE - 926) * TOT);
tl.fromTo('#{{ID}}-kaart', { y: 80, opacity: 0, scale: 0.97 },
  { y: 0, opacity: 1, scale: 1, duration: 0.45, ease: 'power3.out', immediateRender: false }, q(A));
tl.fromTo('#{{ID}}-pagina', { y: 0 }, { y: -weg, duration: Math.max(0.6, eind - A - 0.5), ease: 'sine.inOut', immediateRender: false }, q(A + 0.5));
tl.to('#{{ID}}-kaart', { y: 40, opacity: 0, duration: 0.3, ease: 'power2.in' }, q(B - 0.3));
// geluid in edit.py: SOUND sfx (A, "whoosh-soft", -20)
