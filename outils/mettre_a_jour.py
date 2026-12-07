#!/usr/bin/env python3
"""Met à jour les horaires publiés si un nouveau GTFS luxembourgeois est sorti.

Cherche le dernier fichier du jeu de données « Horaires et arrêts des
transports publics (GTFS) » (data.public.lu). S'il n'est pas celui des
horaires publiés, le télécharge, en extrait la ligne Metz – Luxembourg
(horaires_lu.py) et remplace le fichier publié, après vérification. Écrit
aussi la date de la vérification, pour qu'on voie que la tâche tourne.

    python3 -I outils/mettre_a_jour.py horaires/horaires_lu.json
"""

import datetime as dt
import json
import os
import re
import sys
import tempfile
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import horaires_lu  # noqa: E402

API = ('https://data.public.lu/api/1/datasets/'
       'horaires-et-arrets-des-transport-publics-gtfs/')
NOM = re.compile(r'^gtfs-\d{8}-\d{8}\.zip$')

# En deçà, le fichier est jugé faux et n'est pas publié (environ 250 trains
# par jour en semaine, plus de 700 dans un fichier de quelques semaines).
TRAINS_MIN = 100


def dernier_gtfs():
    with urllib.request.urlopen(API, timeout=60) as reponse:
        jeu = json.load(reponse)
    fichiers = [r for r in jeu['resources'] if NOM.match(r['title'])]
    if not fichiers:
        sys.exit('Aucun fichier GTFS dans le jeu de données')
    return max(fichiers, key=lambda r: r['created_at'])


def verifier(chemin, aujourdhui):
    with open(chemin, encoding='utf-8') as f:
        horaires = json.load(f)
    if len(horaires['trains']) < TRAINS_MIN:
        sys.exit(f"Trop peu de trains : {len(horaires['trains'])}")
    if dt.date.fromisoformat(horaires['fin']) < aujourdhui:
        sys.exit(f"Fichier déjà expiré : fin {horaires['fin']}")


def main(sortie):
    aujourdhui = dt.date.today()
    gtfs = dernier_gtfs()
    actuel = None
    if os.path.exists(sortie):
        with open(sortie, encoding='utf-8') as f:
            actuel = json.load(f)['fichier']
    if gtfs['title'] == actuel:
        print(f"Déjà à jour : {actuel}")
    else:
        with tempfile.TemporaryDirectory() as dossier:
            archive = os.path.join(dossier, gtfs['title'])
            urllib.request.urlretrieve(gtfs['url'], archive)
            provisoire = os.path.join(dossier, 'horaires_lu.json')
            horaires_lu.main(archive, provisoire)
            verifier(provisoire, aujourdhui)
            os.replace(provisoire, sortie)
    with open(os.path.join(os.path.dirname(sortie), 'verification.json'), 'w',
              encoding='utf-8') as f:
        json.dump({'verifie_le': aujourdhui.isoformat(),
                   'dernier_gtfs': gtfs['title']}, f, ensure_ascii=False)
        f.write('\n')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
