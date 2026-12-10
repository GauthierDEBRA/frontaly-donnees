# Données publiques de Frontaly

Fichiers téléchargés par l'app Frontaly. Aucune donnée d'utilisateur ici.

## Horaires des trains Metz – Luxembourg

`horaires/horaires_lu.json` : les trains qui desservent au moins deux gares
de la ligne Metz – Luxembourg (Metz-Ville, Thionville, Hettange-Grande,
Bettembourg, Berchem, Howald, Luxembourg), avec leurs jours de circulation.

Publié à l'adresse :
https://gauthierdebra.github.io/frontaly-donnees/horaires/horaires_lu.json

Source : « Horaires et arrêts des transports publics (GTFS) »,
Administration des transports publics (Luxembourg), data.public.lu,
licence CC BY 4.0. Le fichier n'en garde que la ligne Metz – Luxembourg.

Chaque lundi, une tâche GitHub (`.github/workflows/horaires.yml`) cherche le
dernier fichier GTFS publié. S'il est nouveau, elle en extrait la ligne
(`outils/horaires_lu.py`), vérifie le résultat (au moins 100 trains, pas
encore expiré) et le publie. `horaires/verification.json` donne la date de
la dernière vérification.

## Politique de confidentialité

`confidentialite/index.html`, publiée à l'adresse :
https://gauthierdebra.github.io/frontaly-donnees/confidentialite/

Générée depuis `docs/confidentialite.md` du dépôt de l'app :
`python3 -I outils/page_confidentialite.py ../navetto/docs/confidentialite.md confidentialite/index.html`
