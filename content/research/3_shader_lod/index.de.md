---
title: Automatic Shader Function Level of Detail using Neural Networks and Symbolic Regression
subtitle: "Masterarbeit am KIT"
summary: "Datengetriebenes Shader Level of Detail. Kleine MLPs und symbolische Ausdrücke werden automatisch an Shader-Funktionen angepasst. Die Pipeline erzeugt Trainingsdaten, trainiert die Modelle, optimiert Hyperparameter und bewertet Kandidaten anhand des gerenderten Bildes. Zudem wurde die Optimierung auf das finale Bild mittels Differentiable Rendering untersucht."
date: 2026-03-01
cardimage: images/card.jpg
featureimage: images/card.jpg
# Verborgen, bis es etwas zu zeigen gibt: die Karte wird gelistet, aber keine Seite
# gebaut, und der Beitrag fehlt in der Sitemap. Danach entweder
#   - den Beitrag unten schreiben und _build entfernen (Karte zeigt "Beitrag lesen"), oder
#   - externalURL: https://... für eine eigene Projektseite setzen und _build behalten,
#     wie research/4_renderopt (Karte zeigt "Projektseite").
_build: # "build" in Hugo >= 0.123; CI pins 0.122
  render: never
  list: always
# Die Karte zeigt "Beitrag lesen", sobald dieser Beitrag einen Text hat.
# Masterarbeit (PDF) und Quellcode hier ergänzen, sobald sie veröffentlicht sind, z. B.
# links:
#   - github:
#       url: https://github.com/dom-wuest/...
#       label: Quellcode
#   - pdf:
#       url: /files/....pdf
#       label: Masterarbeit
---
