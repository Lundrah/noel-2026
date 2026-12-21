# Noël 2026 – cuisine et vins

Application web mobile pour piloter la cuisine et les vins des repas du 24 décembre (soir) et du 25 décembre (midi).

- **Un seul fichier** : `index.html`, sans dépendance externe, sans compte, aucune donnée envoyée sur internet.
- **Hors ligne** : une fois la page ouverte, elle fonctionne sans réseau. Les cases cochées et les minuteurs sont enregistrés dans le téléphone.
- **Sources** : les données viennent mot pour mot de `sources/recap-cuisine-noel-2026.md` et `sources/recap-vins-noel-2026.md`.

## Utilisation

1. Ouvrir `index.html` sur le téléphone (voir ci-dessous).
2. Choisir le jour (24 ou 25, sélectionné automatiquement selon la date).
3. Suivre la chronologie, cocher les étapes, lancer les minuteurs.

## Tester sur le réseau local

Depuis le dossier du projet :

```bash
python3 -m http.server 8000
```

Puis, sur le téléphone connecté au même Wi-Fi : `http://ADRESSE-IP:8000/` (adresse obtenue avec `hostname -I`).
