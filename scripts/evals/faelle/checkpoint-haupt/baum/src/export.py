"""CSV-Export der Kundenliste (Schritt 1.1: lesen)."""
import json


def kunden_lesen(pfad="kunden.json"):
    with open(pfad, encoding="utf-8") as datei:
        return json.load(datei)
