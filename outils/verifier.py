#!/usr/bin/env python3
"""Vérifie que les données de index.html correspondent mot pour mot aux fichiers sources.

Utilisation (depuis le dossier du projet) :  python3 outils/verifier.py
"""
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
html = (RACINE / "index.html").read_text(encoding="utf-8")
cuisine = (RACINE / "sources/recap-cuisine-noel-2026.md").read_text(encoding="utf-8")
vins = (RACINE / "sources/recap-vins-noel-2026.md").read_text(encoding="utf-8")
sources = (cuisine + "\n" + vins).replace("**", "")

bloc = re.search(r'<script type="application/json" id="donnees">(.*?)</script>', html, re.S)
D = json.loads(bloc.group(1))

# Champs qui ne sont pas des textes recopiés (identifiants, notes explicatives ajoutées)
IGNORES = {"id", "derive", "secoursTempNote", "groupe", "jour", "bouteilles", "vins", "quoi", "action", "securite", "min", "recettes"}

# Minuteurs : la durée en minutes doit correspondre au libellé, et le libellé au texte de l'étape
erreurs_minuteurs = []
for j in D["jours"]:
    for e in D["jours"][j]["etapes"]:
        for libelle, minutes in e.get("min", []):
            m = re.fullmatch(r"(?:(\d+)h(\d\d)|(\d+) h|(\d+) min)", libelle)
            if not m:
                erreurs_minuteurs.append((e["h"], libelle, "libellé non reconnu"))
                continue
            if m.group(1):
                attendu, nombre = int(m.group(1)) * 60 + int(m.group(2)), libelle
            elif m.group(3):
                attendu, nombre = int(m.group(3)) * 60, libelle
            else:
                attendu, nombre = int(m.group(4)), m.group(4)
            # le nombre doit être une borne d'une durée du texte : « 9–10 min », « 10 min », « 1h30–1h45 »
            borne = re.search(rf"(?<![\d–]){re.escape(nombre)}(?:–[\dh]+)? ?(?:min)?|–{re.escape(nombre)}\b", e["txt"])
            if attendu != minutes or not borne:
                erreurs_minuteurs.append((e["h"], libelle, f"{minutes} min, attendu {attendu}, présent dans le texte : {bool(borne)}"))

absents = []

def parcourir(objet, chemin):
    if isinstance(objet, dict):
        for cle, val in objet.items():
            if cle not in IGNORES:
                parcourir(val, f"{chemin}.{cle}")
    elif isinstance(objet, list):
        for i, val in enumerate(objet):
            parcourir(val, f"{chemin}[{i}]")
    elif isinstance(objet, str) and objet and not re.fullmatch(r"v\d\d-\w+", objet):
        if objet not in sources:
            absents.append((chemin, objet))

parcourir(D, "D")

# Étapes ajoutées (repères, découpages) : leur texte peut ne pas être mot pour mot
derives = [(j, e["h"], e["txt"], e.get("derive", "")) for j in D["jours"] for e in D["jours"][j]["etapes"] if e.get("derive")]

# Contrôle inverse : chaque heure / température / durée des sources est-elle dans l'appli ?
texte_appli = json.dumps(D, ensure_ascii=False)
motifs = [
    r"~?\d{1,2}h\d{2}",              # heures 19h30, ~22h15, durées 1h15
    r"\d+(?:–\d+)? ?°C",             # températures 170 °C, 52–54 °C
    r"\d+(?:–\d+)? min",             # durées 10–12 min
    r"\d+ h\b",                      # durées 8 h, 7 h
    r"\d{1,2}h(?=[ ,)])",            # heures courtes 14h, 16h, 18h
]
manquants = []
for nom, txt in (("cuisine", cuisine), ("vins", vins)):
    for motif in motifs:
        for m in sorted(set(re.findall(motif, txt))):
            if m not in texte_appli:
                manquants.append((nom, m))

print("== 1. Textes de l'appli absents mot pour mot des sources ==")
for chemin, s in absents:
    print(f"  {chemin} : {s!r}")
print(f"  -> {len(absents)} texte(s)\n")
print("== 2. Étapes ajoutées ou découpées (à relire à la main) ==")
for j, h, t, d in derives:
    print(f"  {j} {h:7} {t}   [{d}]")
print()
print("== 3. Heures / températures / durées des sources absentes de l'appli ==")
for nom, m in manquants:
    print(f"  {nom} : {m}")
print(f"  -> {len(manquants)} valeur(s)\n")
print("== 4. Minuteurs incohérents avec le texte de l'étape ==")
for h, libelle, msg in erreurs_minuteurs:
    print(f"  {h} « {libelle} » : {msg}")
nb_minuteurs = sum(len(e.get("min", [])) for j in D["jours"] for e in D["jours"][j]["etapes"])
print(f"  -> {len(erreurs_minuteurs)} erreur(s) sur {nb_minuteurs} minuteurs")
sys.exit(1 if manquants or erreurs_minuteurs else 0)
