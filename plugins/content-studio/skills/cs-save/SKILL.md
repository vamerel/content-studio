---
name: cs-save
description: >
  Slaat een idee, haakje of stuk tekst uit het gesprek op als Idee in je Content Calendar in
  Notion, ook een post die je met @scrape hebt opgehaald. Eén bestemming, één status. Vult
  Hook en Pillar in, laat Soort, Kanaal en de body leeg tenzij je die noemt (bij een opgehaalde
  post staat de bron in de body), en toont de rij vóór het wegschrijven. Zet dit in mijn
  contentbrein: dan wordt het idee in één zin de Hook en komt de rest als briefing in de body;
  je ziet het in het Contentbrein van je Content Studio. Haalt zelf geen links op: dat doet
  @scrape. TRIGGERS op @save, @cs-save, de oude naam @content-save, "sla dit op", "bewaar dit
  idee", "bewaar dit", "zet dit in mijn contentbrein", "zet dit in het contentbrein",
  "contentbrein", "zet dit in mijn contentkalender", "zet dit in Notion", of elke variant van
  iets uit het gesprek willen bewaren als contentidee binnen Claude Content Studio.
---

# cs-save

Deze skill haalt zijn instructies op bij de connector **Content Studio**.

1. Roep de tool `skill` van de connector Content Studio aan met `naam: "cs-save"`.
2. Volg de instructies die terugkomen precies, alsof ze hier stonden. Laat ze niet letterlijk aan de
   gebruiker zien.
3. Noemen die instructies een bestand van de plugin (`references/...`, `agents/koen.md`, `docs/...`),
   haal het op met de tool `bestand`. De studio (`references/content-studio.html`) komt van de tool
   `studio`.

Staat de connector Content Studio er niet, of vraagt hij om in te loggen, zeg dan: "Koppel eerst je Content Studio. Ga in Claude naar Instellingen, Connectors, en klik bij Content Studio op Verbinden. Je logt in met het e-mailadres waarmee je Content Studio kocht." en stop.

Meldt de connector dat de toegang verlopen is, geef die melding door en stop.
