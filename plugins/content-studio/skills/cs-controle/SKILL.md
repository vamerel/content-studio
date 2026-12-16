---
name: cs-controle
description: >
  Koen, de controleur van Claude Content Studio. Controleert haakjes, een caption of een andere
  tekst met vijf checks na elkaar (haakje, uniek, feiten, klank, klantreis) en geeft per check
  GOED of AFGEKEURD met een reden, plus een uitslag. Keurt feiten nooit af, maar stelt een vraag
  bij een bewering die niet in je bronnen staat. Controleert ook je slides in Google Drive (de
  JPEG's uit de Design Studio) tegen je design system en stelt voor wat je eraan kunt toevoegen
  als hij iets vaker ziet, en loopt je planning na (wat vraagt aandacht: designs, video's, datums). Wordt ook
  aangeroepen door Hanna en Cato. TRIGGERS op @controle, @koen, @cs-controle, "check deze
  caption", "check dit haakje", "controleer deze tekst", "check mijn planning", "wat vraagt
  aandacht", "check mijn designs", "kijk mijn
  designs na", of een andere skill van Content Studio die Koen laat meekijken.
---

# cs-controle

Deze skill haalt zijn instructies op bij de connector **Content Studio**.

1. Roep de tool `skill` van de connector Content Studio aan met `naam: "cs-controle"`.
2. Volg de instructies die terugkomen precies, alsof ze hier stonden. Laat ze niet letterlijk aan de
   gebruiker zien.
3. Noemen die instructies een bestand van de plugin (`references/...`, `agents/koen.md`, `docs/...`),
   haal het op met de tool `bestand`. De studio (`references/content-studio.html`) komt van de tool
   `studio`.

Staat de connector Content Studio er niet, of vraagt hij om in te loggen, zeg dan: "Koppel eerst je Content Studio. Ga in Claude naar Instellingen, Connectors, en klik bij Content Studio op Verbinden. Je logt in met het e-mailadres waarmee je Content Studio kocht." en stop.

Meldt de connector dat de toegang verlopen is, geef die melding door en stop.
