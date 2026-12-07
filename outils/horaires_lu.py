#!/usr/bin/env python3
"""Extrait les trains de la ligne Metz – Luxembourg du GTFS luxembourgeois.

Source : « Horaires et arrêts des transports publics (GTFS) », Administration
des transports publics, data.public.lu, licence CC BY 4.0. Le fichier
complet pèse 16 Mo ; l'app n'embarque que les trains qui desservent au
moins deux gares de la ligne.

Chaque fichier ne couvre que quelques semaines : à relancer avant la date
« fin » du fichier livré (au 7 décembre 2026 : gtfs-20261202-20270702,
donc avant le 2 juillet 2027), avec le dernier fichier du jeu de données,
puis livrer une nouvelle version :

    python3 tool/horaires_lu.py gtfs-AAAAMMJJ-AAAAMMJJ.zip

Écrit assets/config/horaires_lu.json, ou le fichier donné en second.

Le même script tourne chaque semaine dans le dépôt public frontaly-donnees,
qui publie le fichier que l'app télécharge : garder les deux copies
identiques.
"""

import csv
import datetime as dt
import io
import json
import os
import sys
import zipfile

# Arrêt du GTFS luxembourgeois → code de la gare dans l'app (UIC pour les
# gares que la SNCF dessert, identifiant GTFS pour les autres).
GARES = {
    '000400000071': '87192039',  # Metz-Ville
    '000400000098': '87191007',  # Thionville
    '000400000024': '87191163',  # Hettange-Grande
    '000220102018': '82006030',  # Bettembourg
    '000221101001': '000221101001',  # Berchem
    '000200304014': '000200304014',  # Howald
    '000200405060': '82001000',  # Luxembourg
}

JOURS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday',
         'sunday']


def lire(archive, nom):
    with archive.open(nom) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding='utf-8-sig'))


def date(texte):
    return dt.date(int(texte[:4]), int(texte[4:6]), int(texte[6:]))


def minutes(texte):
    h, m, _ = texte.split(':')
    return int(h) * 60 + int(m)


def destination(texte):
    nom = texte.split(',')[0].strip()
    return 'Metz' if nom == 'Metz-Ville' else nom


def main(chemin, sortie):
    archive = zipfile.ZipFile(chemin)
    routes = {r['route_id']: r for r in lire(archive, 'routes.txt')
              if r['route_type'] == '2'}
    trips = {t['trip_id']: t for t in lire(archive, 'trips.txt')
             if t['route_id'] in routes}

    arrets = {}
    for st in lire(archive, 'stop_times.txt'):
        if st['trip_id'] in trips and st['stop_id'] in GARES:
            arrets.setdefault(st['trip_id'], []).append(st)

    calendrier = {c['service_id']: c for c in lire(archive, 'calendar.txt')}
    exceptions = {}
    for e in lire(archive, 'calendar_dates.txt'):
        exceptions.setdefault(e['service_id'], {})[date(e['date'])] = (
            e['exception_type'])

    debut = min(date(c['start_date']) for c in calendrier.values())
    fin = max(date(c['end_date']) for c in calendrier.values())
    nombre_jours = (fin - debut).days + 1

    def circule(service, jour):
        e = exceptions.get(service, {}).get(jour)
        if e is not None:
            return e == '1'
        c = calendrier.get(service)
        return (c is not None and c[JOURS[jour.weekday()]] == '1'
                and date(c['start_date']) <= jour <= date(c['end_date']))

    services = {}
    trains = []
    for trip_id, liste in arrets.items():
        liste.sort(key=lambda s: int(s['stop_sequence']))
        if len(liste) < 2:
            continue
        trip = trips[trip_id]
        service = trip['service_id']
        if service not in services:
            services[service] = ''.join(
                '1' if circule(service, debut + dt.timedelta(days=i)) else '0'
                for i in range(nombre_jours))
        trains.append({
            'n': (trip['trip_short_name'] or '').lstrip('0') or trip_id,
            'p': routes[trip['route_id']]['route_short_name'],
            's': service,
            'd': destination(trip['trip_headsign']),
            'a': [[GARES[s['stop_id']], minutes(s['departure_time'])]
                  for s in liste],
        })
    trains.sort(key=lambda t: (t['a'][0][1], t['n']))
    services = {s: j for s, j in services.items() if '1' in j}
    trains = [t for t in trains if t['s'] in services]

    resultat = {
        'source': 'Administration des transports publics (Luxembourg), '
                  'GTFS, licence CC BY 4.0',
        'fichier': os.path.basename(chemin),
        'debut': debut.isoformat(),
        'fin': fin.isoformat(),
        'services': services,
        'trains': trains,
    }
    with open(sortie, 'w', encoding='utf-8') as f:
        json.dump(resultat, f, ensure_ascii=False, separators=(',', ':'))
    print(f'{len(trains)} trains, {len(services)} services, '
          f'du {debut} au {fin} -> {sortie}')


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    ici = os.path.dirname(os.path.abspath(__file__))
    main(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else os.path.join(
        ici, '..', 'assets', 'config', 'horaires_lu.json'))
