"""Erzeugt simulierte 15-Minuten-Messwerte für Power BI."""
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

import polars as pl


def generate(days, seed):
    rng = Random(seed)
    start = datetime(2026, 12, 1)
    rows = []
    for i in range(days * 96):
        stamp = start + timedelta(minutes=15*i)
        for line in ("A", "B"):
            running = 6 <= stamp.hour < 22
            units = rng.randint(24,36) if running else 0
            energy = units*rng.uniform(.45,.63) if running else rng.uniform(1,3)
            if i < 96 and 6 <= stamp.hour < 14:
                units = 25 if line == "B" else 31 + int(i < 32)
                energy = units*(.5 if line == "A" else .6)
            if i < 96 and stamp.hour >= 22:
                energy = 2.5 if line == "A" else 10
            rows.append((stamp,line,"Produktion" if running else "Stillstand",round(energy,3),units))

    data = pl.DataFrame(rows,schema=["Zeitstempel","Linie","Zustand","Energie_kWh","Stueckzahl"],orient="row")
    keys = ["Zeitstempel","Linie"]
    if data.height != days * 192 or data.select(keys).is_duplicated().any():
        raise ValueError("Fehlende oder doppelte Messungen.")
    if any(data.null_count().row(0)):
        raise ValueError("Leere Messwerte.")
    if not data.filter((pl.col("Energie_kWh") < 0) | (pl.col("Stueckzahl") < 0) | ((pl.col("Zustand") == "Stillstand") & (pl.col("Stueckzahl") != 0))).is_empty():
        raise ValueError("Ungültige Energie- oder Stückzahlwerte.")
    hour = pl.col("Zeitstempel").dt.hour()
    running = pl.col("Zustand") == "Produktion"
    data = data.with_columns(
        Datum=pl.col("Zeitstempel").dt.date(),
        Schicht=pl.when((hour>=6)&(hour<14)).then(pl.lit("Frühschicht")).when((hour>=14)&(hour<22)).then(pl.lit("Spätschicht")).otherwise(pl.lit("Außerhalb der Schicht")),
        Produktion_kWh=pl.when(running).then(pl.col("Energie_kWh")).otherwise(0.0),
        Stillstand_kWh=pl.when(~running).then(pl.col("Energie_kWh")).otherwise(0.0),
    ).sort(keys)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=14)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("Energie-Messwerte.xlsx"))
    args = parser.parse_args()
    if not 1 <= args.days <= 365:
        parser.error("--days muss zwischen 1 und 365 liegen.")
    data = generate(args.days, args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as temp:
        staging = Path(temp) / "Messwerte.xlsx"
        data.write_excel(
            staging, worksheet="Messwerte", table_name="Messwerte",
            table_style="Table Style Medium 2", freeze_panes="D2",
            column_formats={"Zeitstempel": "yyyy-mm-dd hh:mm", "Datum": "yyyy-mm-dd"},
            column_widths={"Zeitstempel": 162, "Schicht": 185, "Datum": 110,
                           "Produktion_kWh": 135, "Stillstand_kWh": 135},
            float_precision=3,
        )
        staging.replace(args.output)
    print(f"{data.height} Messwerte exportiert: {args.output}")


if __name__ == "__main__":
    main()
