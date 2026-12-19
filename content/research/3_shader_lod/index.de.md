---
title: Automatic Shader Function Level of Detail using Neural Networks and Symbolic Regression
subtitle: "Masterarbeit am KIT"
summary: "Datengetriebenes Shader Level of Detail. Kleine MLPs und symbolische Ausdrücke werden automatisch an Shader-Funktionen angepasst. Die Pipeline erzeugt Trainingsdaten, trainiert die Modelle, optimiert Hyperparameter und bewertet Kandidaten anhand des gerenderten Bildes. Zudem wurde die Optimierung auf das finale Bild mittels Differentiable Rendering untersucht."
date: 2026-07-30
cardimage: images/card.jpg
cardvideo: images/card.mp4
featureimage: images/card.jpg
caption: 'Der Original-Shader neben drei Detailstufen mit Renderzeit und Bildfehler (FLIP). Shader: [„Jewel Spheres in a Golden Room“](https://www.shadertoy.com/view/7fBSWy) von Onicron, bearbeitet, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.de).'
links:
  - github:
      url: https://github.com/dom-wuest/ShaderLOD
      label: Quellcode
  - pdf:
      url: /files/Automatic_Shader_Function_Level_of_Detail.pdf
      label: Masterarbeit (en)
---

## Motivation
Prozedurale Fragment-Shader sind oft teuer, denn sie werden für jeden Pixel, den sie abdecken, vollständig ausgewertet. Bei Meshes und Texturen ist Level of Detail (LOD) die übliche Lösung: Wo nicht alle Details gebraucht werden, kommt eine günstigere Version zum Einsatz. Shader-LOD überträgt diese Idee auf Programmcode und leitet schrittweise günstigere Versionen eines Shaders ab, deren Ausgabe visuell nahe am Original bleibt.

Frühere Arbeiten verändern dafür den Shader-Code selbst, zum Beispiel mit Umschreiberegeln. Meine Masterarbeit verfolgt einen datengetriebenen Ansatz auf der Ebene von **Funktionen**: Man wählt eine Funktion im Shader, zeichnet beim Rendern ihre Ein- und Ausgaben auf, passt eine günstige Approximation an diese Daten an und ersetzt damit das Original. Was die Funktion berechnet, muss die Pipeline dafür nicht wissen.

## Pipeline
Nachdem die Trainingsdaten gesammelt sind, läuft die Pipeline in einer Schleife. Sie schlägt einen Kandidaten vor, passt ihn an die Daten an und bewertet ihn im gerenderten Shader. Die gemessene Renderzeit und der Bildfehler bestimmen, welche Kandidaten als Nächstes ausprobiert werden.

{{< figSingle src="images/pipeline_overview-light.png" srcDark="images/pipeline_overview-dark.png" alt="Pipeline: Trainingsdaten sammeln, Kandidaten vorschlagen, anpassen, Performance und Korrektheit bewerten" caption="Die Optimierungs-Pipeline. Bei der symbolischen Regression steuert der Fehler auf den Trainingsdaten die Suche, nicht das gerenderte Ergebnis." >}}

Die wichtigsten Beiträge sind:
- **Eine automatisierte Pipeline**, die einen Shader analysiert, Daten für eine Zielfunktion mit beliebiger Signatur sammelt, Kandidaten anpasst und jeden davon im gerenderten Shader bewertet.
- **Ein Vergleich von drei Approximatoren**: Lookup-Tabellen (LUT), symbolische Regression (SR) mit PySR und kleine neuronale Netze (MLP), die mithilfe von Cooperative Vectors direkt im Fragment-Shader ausgewertet werden.
- **Eine Architektursuche für jede Zielfunktion** mit Bayesscher Optimierung. Verglichen wird, ob Renderzeit und Bildfehler einzeln oder gemeinsam optimiert werden.
- **Ein Vergleich von Training im Funktionsraum und im Bildraum**. Beim Training im Bildraum berechnet Slang die Gradienten vom gerenderten Bild durch den Shader bis zu den Netzgewichten.

## Detailstufen
Die eine beste Approximation gibt es nicht, sondern nur verschiedene Kompromisse zwischen Renderzeit und Bildfehler. Die Detailstufen bestehen aus den Pareto-optimalen Kandidaten, also denen, zu denen es keinen gibt, der zugleich schneller und genauer ist. Im folgenden Beispiel ersetzt jede Stufe dieselbe Funktion durch ein kleines neuronales Netz. Nach rechts wird die Approximation gröber und der Bildfehler größer.

{{< figSingle src="images/lod_levels-light.png" srcDark="images/lod_levels-dark.png" alt="Renderings und FLIP-Fehlerbilder von vier Detailstufen mit Renderzeiten, darunter die Referenz sowie FLIP-Fehler und Renderzeit je Pareto-Index" caption=`Detailstufen entlang der Pareto-Front: Renderings (oben), FLIP-Fehlerbilder (Mitte) und die Referenz mit Fehler und Renderzeit je Pareto-Index (unten). Die Renderzeiten wurden auf einer RTX 3060 gemessen. LOD 0 wurde mit denselben Netzgewichten auf einer RTX 3070 neu gerendert, da das ursprüngliche Bild Artefakte enthielt, die ich auf einen Treiberfehler zurückführe. Bild, Fehlerbild und FLIP-Wert (0,0522, in der Masterarbeit 0,0605) stammen aus dem neuen Rendering. Shader: [„Jewel Spheres in a Golden Room“](https://www.shadertoy.com/view/7fBSWy) von Onicron, Funktion „sceneProbe“, bearbeitet, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.de).` >}}

## Ergebnisse

### Drei Approximatoren für eine Zielfunktion
Die Zielfunktion in diesem Beispiel tastet das Höhenfeld eines Ozeans per Ray Marching ab. Alle drei Approximatoren sind schneller als die Referenz, und das MLP erreicht den niedrigsten Fehler.

{{< figSingle src="images/approximator_comparison-light.png" srcDark="images/approximator_comparison-dark.png" alt="Renderings, FLIP-Fehlerbilder und Pareto-Fronten der Approximationen mit MLP, symbolischer Regression und Lookup-Tabelle" caption=`MLP, symbolische Regression und Lookup-Tabelle für dieselbe Zielfunktion, gemessen auf einer RTX 3060 bei 1280×720. Shader: [„Buoy“](https://www.shadertoy.com/view/XdsGDB) von TekF, Funktion „traceOcean“, bearbeitet, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.de) (im Quelltext: [3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/deed.de)).` >}}

### Jeder Approximator hat sein eigenes Anwendungsgebiet
Ich habe die Methode an sieben Shadern von [Shadertoy](https://www.shadertoy.com) evaluiert, deren Zielfunktionen zwischen 3 und 10 Eingabedimensionen haben:

Approximator | Stärken | Grenzen
-------------|---------|--------
Lookup-Tabelle | Niedrig&shy;dimensionale Funktionen, sehr kleiner Fehler bei genügend Speicher | Ab mehr als vier Eingabe&shy;dimensionen deutlich schlechter
Symbolische Regression | Günstigste Kandidaten, keine Änderungen außerhalb des Shaders nötig | Alle Kandidaten haben ähnliche Render&shy;zeiten, daher kaum für Detail&shy;stufen geeignet
MLP | Deckt ein breites Spektrum an Speedup und Fehler ab, skaliert auf hoch&shy;dimensionale Eingaben | Am teuersten in der Auswertung, lohnt sich nur für teure Funktionen

### Training im Bildraum hilft nur manchen Shadern
Ein kleiner Fehler auf den Trainingsdaten bedeutet nicht immer einen kleinen Fehler im gerenderten Bild. Alternativ lässt sich das MLP direkt auf dem gerenderten Bild trainieren, indem man durch den Shader hindurch differenziert. Das senkt den Fehler, wenn die Zielfunktion einmal pro Pixel ausgewertet wird (oben). Wird sie viele Male pro Pixel ausgewertet, etwa eine Signed-Distance-Funktion beim Ray Marching, wird das Training instabil (unten). Die Experimente umfassen nur zwei Shader und eine einzige Trainingsansicht und sind daher explorativ.

{{< figSingle src="images/view_driven_comparison-light.png" srcDark="images/view_driven_comparison-dark.png" alt="Training im Funktionsraum und im Bildraum im Vergleich an zwei Shadern" caption=`Training im Funktionsraum (Function-space) und im Bildraum (Image-space) im Vergleich. Oben: [„Spherical Harmonics lighting“](https://www.shadertoy.com/view/lt2GRD) von jimmikaelkael, bearbeitet, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.de). Unten: [„Raymarching - Primitives“](https://www.shadertoy.com/view/Xds3zN) von Inigo Quilez, bearbeitet, MIT, Copyright © 2013 Inigo Quilez.` >}}

## Grenzen und zukünftige Arbeit
- **Die Zielfunktion wird noch von Hand ausgewählt.** Eine Heuristik findet vielversprechende Funktionen, liefert aber falsch positive und falsch negative Ergebnisse.
- **Getestet wurden nur rechenlastige Shader.** Shadertoys bestehen überwiegend aus Arithmetik. Auf Anwendungen, die durch Speicherzugriffe limitiert sind, etwa Path-Tracing, lassen sich die Ergebnisse nicht übertragen.
- **Funktionsgrenzen sind nicht immer die beste Schnittstelle.** Viele Funktionen haben mehr Eingaben als nötig. In einem Experiment verringerte eine von Hand reduzierte Auswahl der Eingaben den Fehler bei vergleichbarer Renderzeit.

Details zur Methode und die vollständige Evaluation stehen in der [Masterarbeit](/files/Automatic_Shader_Function_Level_of_Detail.pdf) (auf Englisch).

## Danksagung
Besonderer Dank geht an meine Betreuer Mikhail Dereviannykh und Dr. Johannes Schudeiske für ihre Anleitung und Unterstützung. Außerdem danke ich den Autorinnen und Autoren der verwendeten Shadertoys dafür, dass sie ihre Arbeit öffentlich teilen.
