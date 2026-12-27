// foto-polaroid (laag: top): de polaroid komt zacht schuin neer en ligt stil, gaat aan het eind zacht weg.
// Pas alleen de waarden hieronder aan.
var SCHRIFT = '';          // korte regel in haar handschrift, haar eigen woorden; '' = leeg wit vlak
var SCHUIN = -4;           // graden, -6 tot 6
var WOORD = null;          // het woord waarop hij neerkomt; null = meteen bij A
document.getElementById('{{ID}}-schrift').textContent = SCHRIFT;
var t = WOORD ? (wordAt(WOORD, A) || A) : A;
gsap.set('#{{ID}}-kaart', { opacity: 0, rotation: SCHUIN });
tl.fromTo('#{{ID}}-kaart', { y: -60, opacity: 0, rotation: SCHUIN - 5, scale: 1.04 },
  { y: 0, opacity: 1, rotation: SCHUIN, scale: 1, duration: 0.45, ease: 'back.out(1.4)', immediateRender: false }, q(t));
tl.to('#{{ID}}-kaart', { y: 40, opacity: 0, duration: 0.3, ease: 'power2.in' }, q(B - 0.3));
// geluid in edit.py: SOUND sfx (t, "shutter", -20)
