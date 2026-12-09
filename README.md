# Energieverbrauch im virtuellen Werk

Zwei Produktionslinien stellen dasselbe Bauteil her. Welche braucht mehr Energie pro Stück? Und wie viel Strom wird verbraucht, während die Produktion stillsteht? Das Projekt untersucht beide Fragen mit fiktiven Messdaten.

## Lokal starten

Mit Python 3.9 oder neuer im Projektordner ausführen.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python generate_report.py
```

Unter Windows die Umgebung in PowerShell mit `.venv\Scripts\Activate.ps1` aktivieren. Der Standardlauf erzeugt **2.688 Messwerte** für zwei Linien über 14 Tage ab dem 1. Dezember 2026. Die fertige Datei [Energie-Messwerte.xlsx](Energie-Messwerte.xlsx) liegt bei. Mit `--days 30 --seed 42` lässt sich ein längerer Zeitraum erzeugen. Eine geöffnete Excel-Datei vor dem erneuten Export schließen.

## Datenverarbeitung

- **Python** simuliert Stückzahlen, Betriebszustände und den Energieverbrauch pro 15-Minuten-Intervall. Der Zeitstempel markiert den Intervallbeginn.
- **Polars** prüft fehlende, doppelte und ungültige Messwerte, ordnet Schichten zu und trennt Produktions- von Stillstandsenergie.
- **Excel** enthält die typisierte Importtabelle `Messwerte`.
- **Power BI** berechnet filterabhängige Kennzahlen mit DAX. Energie pro Stück ist Produktionsenergie geteilt durch Stückzahl. Bei null Stück bleibt die Kennzahl leer.

## Power BI Desktop

Unter **Daten abrufen → Excel-Arbeitsmappe** die benannte Tabelle `Messwerte` importieren. `Zeitstempel` als Datum/Uhrzeit, `Datum` als Datum, `Stueckzahl` als ganze Zahl und die kWh-Spalten als Dezimalzahlen einstellen. Die Kennzahlen aus [Kennzahlen.dax](power-bi/Kennzahlen.dax) einzeln anlegen. Das [Farbschema](power-bi/Theme.json) lässt sich optional als Design importieren.

| Seite | Visuals |
|---|---|
| Produktion | Filter für Datum, Linie und Schicht. Karten für Produktionsenergie, Stückzahl und Energie pro Stück. Säulendiagramm für kWh pro Stück je Linie. |
| Stillstand | Karten für Stillstandsenergie und deren Anteil. Liniendiagramm mit Zeitstempel auf der X-Achse, Stillstandsenergie als Wert und Produktionslinie in der Legende. |

Den Bericht in Power BI Desktop als `Energieverbrauch.pbix` speichern. Bei einem neuen Export am selben Pfad den Bericht aktualisieren.

## Demo fürs Vorstellungsgespräch

Am **01.12.2026** in der Frühschicht benötigt Linie A **0,50 kWh pro Stück** (500 kWh für 1.000 Stück). Linie B braucht **0,60 kWh pro Stück** (480 kWh für 800 Stück), also 20 % mehr pro Stück. Von 22:00 bis 24:00 Uhr verbraucht Linie B im Stillstand **80 kWh** und Linie A **20 kWh**. Die acht Intervalle haben Zeitstempel von 22:00 bis einschließlich 23:45 Uhr. Anhand der beiden Vergleiche lässt sich erklären, warum ein niedrigerer Gesamtverbrauch allein keine höhere Effizienz belegt.
