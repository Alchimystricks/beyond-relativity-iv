
HAFELE-KEATING RELOADED: PROPER TIME TRANSLATION FOR SATELLITES
================================================================

Eine Python-Implementation zur Untersuchung von Relativitätseffekten in Satellitenbahnen, inspiriert vom Hafele-Keating Experiment. Vergleicht verschiedene Gleichzeitigkeits-Definitionen in der speziellen und allgemeinen Relativitätstheorie.

WISSENSCHAFTLICHER HINTERGRUND
-------------------------------

Dieses Tool berechnet die Proper Time (Eigenzeit) für verschiedene Satelliten (ISS, GPS) und vergleicht:

- Relativistische Gleichzeitigkeit: Translation auf gleiche Eigenzeit τ₀
- Klassische Gleichzeitigkeit: Koordinatenzeit t = τ₀
- Symmetrische Gleichzeitigkeit: Mittelwert der Koordinatenzeiten

Basierend auf der Formel: dτ/dt ≈ 1 + U/c² - v²/(2c²) mit Gravitationspotential U = -GM/r

FEATURES
--------

- Zwei Satelliten in Kreisbahnen (LEO und MEO)
- Berechnung der Eigenzeit-Integration
- Vergleich der Abstände bei verschiedenen Gleichzeitigkeits-Definitionen

INSTALLATION
------------

Voraussetzungen:
- Python 3.8 oder höher
- pip (Python Package Manager)

Abhängigkeiten installieren:
pip install numpy skyfield

VERWENDUNG
----------

Das Skript kann direkt ausgeführt werden:

python hafele_keating_simulation.py

Es werden zwei Beispielsatelliten (LEO und MEO) simuliert und die Ergebnisse ausgegeben.

OUTPUT-BEISPIEL
---------------

--------------------------------------------------
τ₀ = 7200.000 s
t₁ = 7199.999123 s
t₂ = 7200.000877 s
Δt₁−τ₀ = -0.877 µs
Δt₂−τ₀ = 0.877 µs
sep_proper_m = 23456789.123
sep_coord_at_tau0_m = 23456788.456
--------------------------------------------------

TECHNISCHE DETAILS
------------------

Implementierte Effekte:
- Gravitations-Zeitdilatation (allgemeine Relativitätstheorie)
- Geschwindigkeits-Zeitdilatation (spezielle Relativitätstheorie)
- Numerische Integration mittels Trapezregel
- Lineare Interpolation für Zeit-Translation

Genauigkeit:
- Schwaches Feld-Approximation
- Punktmassen-Potential (keine J2-Zonale)
- Vernachlässigung von Sonne/Mond, Sagnac-Effekt, atmosphärischen Effekten

WISSENSCHAFTLICHE ANWENDUNGEN
------------------------------

- Lehre der Relativitätstheorie
- Analyse von Satellitennavigationssystemen
- Vergleich verschiedener Gleichzeitigkeits-Definitionen
- Studien zu relativistischen Zeitdilatationseffekten

PROJEKTSTRUKTUR
---------------

hafele_keating/
├── hafele_keating_simulation.py  # Hauptprogramm
├── README.txt                    # Diese Datei
├── LICENSE                       # MIT-Lizenz
└── requirements.txt              # Python-Abhängigkeiten

LIZENZ
------

Dieses Projekt ist unter der MIT-Lizenz lizenziert - siehe LICENSE Datei für Details.

DANKSAGUNG
----------

- Inspiriert vom historischen Hafele-Keating Experiment

KONTAKT
-------

Bei Fragen zur wissenschaftlichen Anwendung oder technischen Implementierung:
- E-Mail: [Ihre E-Mail]

---

Zitieren als:  
Geisbauer, J. (2024). Hafele-Keating Reloaded: Proper Time Translation for Satellites. Zenodo. https://doi.org/10.5281/zenodo.XXXXXXX