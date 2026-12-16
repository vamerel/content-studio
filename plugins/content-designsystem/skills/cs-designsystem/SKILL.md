---
name: cs-designsystem
description: >
  Daan in Claude Code. Bouwt de map Content Studio/Design System, afgeleid uit je eigen
  carrousels, reelomslagen en brandfoto's in Business Brand Guidelines: kleuren, fonts, de
  compositie per layouttype, tekenlimieten als richtlijn, een fotobibliotheek met wat er op
  elke brandfoto staat, en huisstijl.json met kleurthema's en een template per slidetype voor
  de Design Studio in je Content Studio. Je echte posts gaan mee als voorbeeld. Werkt zonder
  iets te installeren. Levert ook design-system.md en fotos.md voor Cato (cs-caption) en Daan
  (cs-design). Daan in Cowork zet de huisstijl daarna in je Content Studio; deze skill draait
  alleen in Claude Code. Voor Instagram-carrousels en reels. TRIGGERS op
  @designsystem, @cs-designsystem, @daan, de oude naam @content-designsystem, "design system
  maken", "werk mijn design system bij", "mijn huisstijl vastleggen", "tekenlimieten
  bepalen", "layout van mijn carrousels", of elke vraag over het
  vastleggen van je visuele stijl voor Claude Content Studio.
---

# cs-designsystem

Deze skill haalt zijn instructies op bij de connector **Content Studio**.

1. Roep de tool `skill` van de connector Content Studio aan met `naam: "cs-designsystem"`.
2. Volg de instructies die terugkomen precies, alsof ze hier stonden. Laat ze niet letterlijk aan de
   gebruiker zien.
3. Noemen die instructies een naslagbestand (`references/designsystem/...`), haal het op met de tool
   `bestand`.

Staat de connector Content Studio er niet, of vraagt hij om in te loggen, zeg dan: "Koppel eerst je Content Studio. Ga in Claude naar Instellingen, Connectors, en klik bij Content Studio op Verbinden. Je logt in met het e-mailadres waarmee je Content Studio kocht. Zie je Content Studio daar niet, typ dan in Claude Code /mcp, kies content-studio en log in." en stop.

Meldt de connector dat de toegang verlopen is, geef die melding door en stop.
