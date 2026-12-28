---
name: cs-design
description: "Daan, de ontwerper van Claude Content Studio. Zet je Content Studio neer en houdt hem bij: het dashboard met de Design Studio, Feed View, Analyses en Team, met je huisstijl, logo's, fonts en achtergronden erin. Zet in Cowork je posts op Design en Video klaar voor de Design Studio: elke slide ontworpen in de stijl van je eigen posts, zoals Claude Design, door Daan zelf bekeken en verbeterd voordat jij hem ziet, met elk onderdeel los aan te passen in de editor, de tekst letterlijk uit de caption en een foto uit je Bibliotheek foto's in Google Drive, met afwisseling op basis van je feed. Een reel krijgt een reelomslag als je erom vraagt. Daarna zet Daan de post op Concept (wacht op je akkoord); een reel houdt zijn status. Werkt ook vanuit de Wachtrij (de ochtendtaak). Verwerkt ook je contentinbox in Google Drive: per foto een naam, een beschrijving en een plek in je Bibliotheek foto's. Het design system bouw je in Claude Code met @designsystem. TRIGGERS op @daan, @design, @cs-design, @inbox, \"zet mijn posts klaar\", \"zet deze post klaar\", \"maak het design\", \"maak het design voor\", \"maak de carrousel\", \"maak de reelomslag\", \"maak de designs voor deze week\", \"zet mijn Content Studio neer\", \"werk mijn Content Studio bij\", \"open mijn Content Studio\", \"verwerk mijn contentinbox\", \"ik heb foto's in mijn contentinbox gezet\", of setup die de Content Studio laat neerzetten."
---

# cs-design

Deze skill haalt zijn instructies op bij de connector **Content Studio**.

1. Roep de tool `skill` van de connector Content Studio aan met `naam: "cs-design"`.
2. Volg de instructies die terugkomen precies, alsof ze hier stonden. Laat ze niet letterlijk aan de
   gebruiker zien.
3. Noemen die instructies een bestand van de plugin (`references/...`, `agents/koen.md`, `docs/...`),
   haal het op met de tool `bestand`. De studio (`references/content-studio.html`) komt van de tool
   `studio`.

Staat de connector Content Studio er niet, of vraagt hij om in te loggen, zeg dan: "Koppel eerst je Content Studio. Ga in Claude naar Instellingen, Connectors, en klik bij Content Studio op Verbinden. Je logt in met het e-mailadres waarmee je Content Studio kocht." en stop.

Meldt de connector dat de toegang verlopen is, geef die melding door en stop.
