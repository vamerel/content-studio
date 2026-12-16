---
name: cs-scrape
description: >
  Haalt binnen Claude Content Studio een post op van Instagram, LinkedIn of YouTube via de
  Apify-connector: de caption of tekst, bij een reel of video ook wat er gezegd wordt, en de
  cijfers. Herkent het platform aan de link en gebruikt de juiste Apify Actor. Daarna kun je
  de post met @save bewaren als Idee in je Content Calendar. Haalt alleen op en bewaart zelf
  niets. TRIGGERS op @scrape, @cs-scrape, de oude naam @content-scrape, of wanneer de gebruiker een link van
  instagram.com, linkedin.com, youtube.com of youtu.be plakt en vraagt die op te halen, uit te
  lezen of te bewaren als idee.
---

# cs-scrape

Deze skill haalt zijn instructies op bij de connector **Content Studio**.

1. Roep de tool `skill` van de connector Content Studio aan met `naam: "cs-scrape"`.
2. Volg de instructies die terugkomen precies, alsof ze hier stonden. Laat ze niet letterlijk aan de
   gebruiker zien.
3. Noemen die instructies een bestand van de plugin (`references/...`, `agents/koen.md`, `docs/...`),
   haal het op met de tool `bestand`. De studio (`references/content-studio.html`) komt van de tool
   `studio`.

Staat de connector Content Studio er niet, of vraagt hij om in te loggen, zeg dan: "Koppel eerst je Content Studio. Ga in Claude naar Instellingen, Connectors, en klik bij Content Studio op Verbinden. Je logt in met het e-mailadres waarmee je Content Studio kocht." en stop.

Meldt de connector dat de toegang verlopen is, geef die melding door en stop.
