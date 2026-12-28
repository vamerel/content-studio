---
name: cs-publiceren
description: >
  Puk via Composio (route B). Publiceert je geplande Instagram-posts automatisch vanuit je
  Content Calendar in Notion. Draait als geplande taak, zonder dat jij iets hoeft te doen: elke
  ochtend zet Puk in de Ochtendtaak van Puk en Koen de posts die je goedkeurde van Klaar op
  Gepland, en op je vaste postmomenten (zelf te kiezen, bijvoorbeeld 08:00 en 19:00) gaat de
  carrousel, post, reel of proefreel live (caption uit Notion, slides of video uit je Drive-map,
  posten via Composio).
  Daarna staat hij in Notion meteen op Live met de link naar de post. Puk mailt niet zelf: zijn
  meldingen gaan naar Koen, die ze in de ochtendmail zet. Vooruit plannen
  kan op deze route niet. Kent vier modi: ochtend, publiceren, avondcheck (optioneel) en
  proefrun. Bij @puk vraagt hij welke route je gebruikt als dat niet in je Content
  Studio-README staat. TRIGGERS op @puk, @publiceren, @cs-publiceren, de oude naam
  @content-publiceren of content-publiceren, "publiceer de post van vandaag", "ochtendronde",
  "avondcheck", "proefrun publiceren", of een geplande taak die deze skill aanroept.
---

# cs-publiceren

Deze skill haalt zijn instructies op bij de connector **Content Studio**.

1. Roep de tool `skill` van de connector Content Studio aan met `naam: "cs-publiceren"`.
2. Volg de instructies die terugkomen precies, alsof ze hier stonden. Laat ze niet letterlijk aan de
   gebruiker zien.
3. Noemen die instructies een bestand van de plugin (`references/...`, `agents/koen.md`, `docs/...`),
   haal het op met de tool `bestand`. De studio (`references/content-studio.html`) komt van de tool
   `studio`.

Staat de connector Content Studio er niet, of vraagt hij om in te loggen, zeg dan: "Koppel eerst je Content Studio. Ga in Claude naar Instellingen, Connectors, en klik bij Content Studio op Verbinden. Je logt in met het e-mailadres waarmee je Content Studio kocht." en stop.

Meldt de connector dat de toegang verlopen is, geef die melding door en stop.
