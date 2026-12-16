---
name: cs-publiceren-metricool
description: "Puk via Metricool (route A). Zet je geplande Instagram-posts en reels vanuit je Content Calendar in Notion in Metricool, op de minuut die jij in Notion kiest. Draait elke ochtend in de Ochtendtaak van Puk en Koen: wat gisteren live ging komt op Live met de Instagram-link, posts die je goedkeurde (Klaar) gaan naar Gepland, alles op Gepland gaat naar Metricool (caption uit Notion, slides uit je Drive-map), en verander je in Notion een tijdstip of caption, dan past hij het in Metricool aan. Reels gaan ook: je video en omslag.jpg uit de map van de reel, als gewone reel of, met het vinkje Proefreel, als proefreel (trial reel). Zet je video in die map, of laat Claude hem erin zetten. Puk mailt niet zelf: zijn meldingen gaan naar Koen, die ze in de ochtendmail zet. Vier modi: inplannen, avondcheck, proefrun en vooruit. Zonder Metricool: cs-publiceren. TRIGGERS op @puk, @publiceren-metricool, @cs-publiceren-metricool, de oude naam @content-publiceren-metricool of content-publiceren-metricool, \"plan mijn posts in via Metricool\", \"plan ze ook in Metricool\", \"avondcheck Metricool\", \"proefrun Metricool\", \"pas aan in Metricool\", of een geplande taak die deze skill aanroept."
---

# cs-publiceren-metricool

Deze skill haalt zijn instructies op bij de connector **Content Studio**.

1. Roep de tool `skill` van de connector Content Studio aan met `naam: "cs-publiceren-metricool"`.
2. Volg de instructies die terugkomen precies, alsof ze hier stonden. Laat ze niet letterlijk aan de
   gebruiker zien.
3. Noemen die instructies een bestand van de plugin (`references/...`, `agents/koen.md`, `docs/...`),
   haal het op met de tool `bestand`. De studio (`references/content-studio.html`) komt van de tool
   `studio`.

Staat de connector Content Studio er niet, of vraagt hij om in te loggen, zeg dan: "Koppel eerst je Content Studio. Ga in Claude naar Instellingen, Connectors, en klik bij Content Studio op Verbinden. Je logt in met het e-mailadres waarmee je Content Studio kocht." en stop.

Meldt de connector dat de toegang verlopen is, geef die melding door en stop.
