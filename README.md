# Noël 2026 – cuisine et vins

Application web mobile pour piloter la cuisine et les vins des repas du 24 décembre (soir) et du 25 décembre (midi).

- **Un seul fichier** : `index.html`, sans dépendance externe, sans compte, aucune donnée envoyée sur internet.
- **Hors ligne** : une fois la page ouverte, elle fonctionne sans réseau. Les cases cochées et les minuteurs sont enregistrés dans le téléphone.
- **Sources** : les données viennent mot pour mot de `sources/recap-cuisine-noel-2026.md` et `sources/recap-vins-noel-2026.md`.

**Appli en ligne** : https://lundrah.github.io/noel-2026/ (GitHub Pages, mise à jour à chaque push sur `main`).

## Utilisation

1. Ouvrir `index.html` sur le téléphone (voir ci-dessous).
2. Choisir le jour (24 ou 25, sélectionné automatiquement selon la date).
3. Suivre la chronologie, cocher les étapes, lancer les minuteurs.
4. Avant le jour J : « Mode répétition » pour essayer avec l'heure actuelle ; « Plus » → « Réinitialiser le jour » pour tout effacer ensuite.

À savoir :
- L'écran reste allumé seulement en `https://` (GitHub Pages). En `http://` sur le réseau local, régler la mise en veille du téléphone.
- Alarmes sans son : vibration (Android seulement, l'iPhone ne vibre pas depuis une page web) et minuteur qui clignote à l'écran.
- Garder l'onglet ouvert : il fonctionne hors ligne une fois chargé, mais un rechargement sans réseau peut échouer.
- `python3 outils/verifier.py` compare les données de l'appli aux fichiers sources.

## Réseau local et partage entre téléphones (LXC)

Depuis le dossier du projet :

```bash
python3 serveur/serveur.py --port 8000
```

Puis, sur chaque téléphone connecté au même Wi-Fi : `http://ADRESSE-IP:8000/` (adresse obtenue avec `hostname -I`).

- Servie ainsi, l'appli **partage entre téléphones** les cases cochées, bouteilles jugées, minuteurs, viande sortie,
  checklist, heures et durées modifiées, ajouts et notes (synchro toutes les 2 secondes, « 🔄 partagé » dans l'en-tête).
  Le thème, l'onglet, le jour affiché et le mode répétition restent propres à chaque téléphone.
- L'état commun est gardé dans `serveur/etat-partage.json` (non versionné). Le supprimer, serveur arrêté, repart de zéro.
- Le serveur ne sert que `index.html` et `/api/sync`, rien d'autre du dossier. Python 3 seul, rien à installer.
- **Ne jamais ouvrir ce port vers internet** (pas de redirection de port sur la box).
- Sur GitHub Pages ou en ouvrant le fichier directement, il n'y a pas de serveur de partage : chaque téléphone garde ses propres données.

## Recettes et détails des étapes

Chaque étape a un bouton « ▸ Détails » : recette préparée dans le fichier + note libre tapée sur le téléphone.
Les recettes sont dans la rubrique `"recettes"` des données de `index.html`, rangées par identifiant d'étape
(par exemple `24-1200` pour l'étape de 12h00 le 24). Champs possibles, tous facultatifs :

```json
"24-1200": {
  "titre": "Gigot de 7 heures",
  "portions": "7 personnes",
  "ingredients": ["…", "…"],
  "etapes": ["…", "…"],
  "texte": "Paragraphes libres",
  "source": "d'où vient la recette"
}
```

Autres possibilités :
- `"ingredients"` peut être un tableau : `[["Ingrédients", "Quantités"], ["Martini rouge", "56 cl"]]` (1re ligne = en-têtes) ;
- `"astuce"` (texte) et `"tableau"` (même format que ci-dessus) ;
- une liste de recettes `[ {…}, {…} ]` pour en afficher plusieurs sur une étape ;
- un renvoi : `"25-1230": "cocktails"` affiche la recette rangée sous `"cocktails"` (les cocktails sont sur l'apéritif du 24 et du 25).

## Installer sur le téléphone et ouvrir sans réseau

Depuis https://lundrah.github.io/noel-2026/ : menu du navigateur, puis « Installer » ou « Ajouter à l'écran d'accueil ».

- `manifest.webmanifest` : nom, couleurs et icône de l'appli installée (images dans `icones/`).
- `sw.js` : garde une copie de la page. Avec du réseau, l'appli prend toujours la dernière version ; sans réseau, ou s'il met plus de 3 secondes, elle ouvre la copie.
- Sans effet sur le serveur du LXC, qui est en `http://`. L'appli elle-même tient toujours dans le seul fichier `index.html`.

## Mode cuisine

Bouton « 👩‍🍳 Mode cuisine » dans la Chrono : une seule étape en très gros, ses minuteurs, l'étape d'après et un grand bouton « ✓ Fait ».
Il suit l'heure ; les flèches servent à regarder les autres étapes, et « en retard : voir » les reprend une par une.

## Poids des rôtis de canard

Dans l'onglet Chercher : choisir le poids du plus léger (et du plus lourd s'il diffère). L'heure du four et celle de la sortie du 25 s'ajustent dans la Chrono et la vue du four.

## Bilan du repas

Dans l'onglet Plus, après le repas : 👍 / 👎, trop / juste / pas assez et une note pour chaque plat et chaque vin du jour.
« Copier le bilan des deux jours » met le tout en texte dans le presse-papiers. « Réinitialiser le jour » conserve le bilan.

## Qui fait quoi

Bouton « 👥 Qui fait quoi » dans la Chrono : saisir les prénoms, puis toucher un prénom sous chaque étape (plusieurs possibles).
Les boutons de prénoms en haut de la Chrono n'affichent que les étapes d'une personne ; le mode cuisine suit ce choix.
Prénoms et répartition sont partagés par le serveur du LXC ; le filtre, lui, est propre à chaque téléphone. Aucun prénom n'est écrit dans le dépôt.

## Vue du four

En haut de l'onglet Cuissons : quand le four est pris, à quelle température, et les moments où il est vide.
Elle est calculée depuis les étapes (table `FOUR` dans `index.html`), donc elle suit les heures et les minuteurs modifiés, et signale deux réglages différents au même moment.
