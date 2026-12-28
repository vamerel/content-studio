---
name: cs-caption
description: "Cato, de schrijver van Claude Content Studio. Schrijft de caption van een post vanuit een haakje uit je Content Calendar of een nieuw haakje, volgens HVVA (Herkenning, Verlangen, Vertrouwen, Actie) in de stem uit je Tone of Voice voor social content. Mist er een moment of cijfer, dan stelt hij hoogstens drie vragen, elk met een voorstel. Koen controleert de caption voordat je hem ziet. Daarna zet Cato hem in Notion op Design, zonder tussenakkoord: Daan maakt het design en jij keurt de complete post goed in je Content Studio. Een reel gaat meteen naar Concept: daar kies je je video. Werkt ook zonder jou, vanuit de Wachtrij (de ochtendtaak). TRIGGERS op @caption, @cato, @cs-caption, de oude naam @content-caption of content-caption, \"schrijf een caption\", \"schrijf de caption\", \"maak de caption voor\", \"maak er een post van\", \"werk dit haakje uit\", \"maak een caption van dit haakje\", \"maak de captions voor nummer 2, 5 en 7\" of \"maak de captions voor haakje 2, 5 en 7 van deze week\" (de haakjes die je in je Content Studio koos), of elke vraag om van een haakje of idee een caption te maken binnen Claude Content Studio. Voor de slides en je Design Studio: cs-design (@daan, @design)."
---

# cs-caption

Deze skill haalt zijn instructies op bij de connector **Content Studio**.

1. Roep de tool `skill` van de connector Content Studio aan met `naam: "cs-caption"`.
2. Volg de instructies die terugkomen precies, alsof ze hier stonden. Laat ze niet letterlijk aan de
   gebruiker zien.
3. Noemen die instructies een bestand van de plugin (`references/...`, `agents/koen.md`, `docs/...`),
   haal het op met de tool `bestand`. De studio (`references/content-studio.html`) komt van de tool
   `studio`.

Staat de connector Content Studio er niet, of vraagt hij om in te loggen, zeg dan: "Koppel eerst je Content Studio. Ga in Claude naar Instellingen, Connectors, en klik bij Content Studio op Verbinden. Je logt in met het e-mailadres waarmee je Content Studio kocht." en stop.

Meldt de connector dat de toegang verlopen is, geef die melding door en stop.
