---
name: cs-setup
description: "Zet de omgeving van Claude Content Studio klaar en controleert of alles er is: Notion gekoppeld, de Notion-pagina Content Studio (vroeger Social Media Planner) met Content Calendar, Content Pillars en Content Team gedupliceerd, Business DNA aanwezig. Maakt de map Content Studio op het bureaublad, de map Business Brand Guidelines en de mappen in Google Drive (1. Contentinbox, 2. Bibliotheek foto's, 3. Bibliotheek video's, 4. Carrousels, 5. Reels met Reelstijl, Effecten, Muziek en Elementen). Zet de verhalen-inbox van Viggo klaar en de subpagina's van het team (Wachtrij onder Koen, Wat werkt onder Ruby), schrijft met je je Tone of Voice voor social content als die nog ontbreekt (met een proefcaption van Cato op basis van je eigen posts), laat Daan je Content Studio neerzetten, vult de Content Pillars uit Business DNA, haalt via Composio je carrousels en reelomslagen op en zet ze in Business Brand Guidelines, analyseert je eigen posts (proven formats, beste dagen en tijden, captionpatronen, op de pagina Wat werkt in Notion), vraagt welke accounts Sam volgt, levert de projectinstructies als plakblok en zet de drie geplande taken klaar: de Wekelijkse update, de Ochtendtaak van Puk en Koen en de Contentinbox van Daan. Onthoudt waar je bent, zodat je later verder kunt. Draait ook als een andere skill de omgeving mist. TRIGGERS op @setup, @cs-setup, de oude naam @content-studio-setup, \"ga verder met mijn setup\", \"content studio opzetten\", \"content studio controleren\", \"content pillars vullen\", \"verhalen-inbox klaarzetten\", \"social media planner controleren\", of elke vraag over het klaarzetten of nakijken van de Content Studio-omgeving."
---

# cs-setup

Deze skill haalt zijn instructies op bij de connector **Content Studio**.

1. Roep de tool `skill` van de connector Content Studio aan met `naam: "cs-setup"`.
2. Volg de instructies die terugkomen precies, alsof ze hier stonden. Laat ze niet letterlijk aan de
   gebruiker zien.
3. Noemen die instructies een bestand van de plugin (`references/...`, `agents/koen.md`, `docs/...`),
   haal het op met de tool `bestand`. De studio (`references/content-studio.html`) komt van de tool
   `studio`.

Staat de connector Content Studio er niet, of vraagt hij om in te loggen, zeg dan: "Koppel eerst je Content Studio. Ga in Claude naar Instellingen, Connectors, en klik bij Content Studio op Verbinden. Je logt in met het e-mailadres waarmee je Content Studio kocht." en stop.

Meldt de connector dat de toegang verlopen is, geef die melding door en stop.
