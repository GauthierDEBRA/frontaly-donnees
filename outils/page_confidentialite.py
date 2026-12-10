#!/usr/bin/env python3
"""Transforme la politique de confidentialité (Markdown) en page HTML.

La source est docs/confidentialite.md du dépôt de l'app :

    python3 -I outils/page_confidentialite.py \\
        ../navetto/docs/confidentialite.md confidentialite/index.html

Ne lit que ce que le fichier utilise : titres, paragraphes, listes à tirets,
tableaux, *italique*, **gras** et [liens](adresse). Les commentaires HTML
(notes internes) ne sont pas publiés.
"""

import html
import re
import sys

STYLE = """
:root { color-scheme: light dark; --encre: #14213D; --ambre: #FCA311;
  --fond: #F4F3EE; --texte: #14213D; --bord: #d9d7cf; }
@media (prefers-color-scheme: dark) {
  :root { --fond: #0f1424; --texte: #eceae3; --bord: #2c3550; } }
body { margin: 0; background: var(--fond); color: var(--texte);
  font: 17px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
  Helvetica, Arial, sans-serif; }
main { max-width: 46rem; margin: 0 auto; padding: 2rem 1.25rem 4rem; }
h1 { font-size: 1.9rem; line-height: 1.2; margin: 0 0 .5rem; }
h2 { font-size: 1.3rem; margin: 2.2rem 0 .6rem; padding-top: .4rem;
  border-top: 3px solid var(--ambre); display: inline-block; }
a { color: inherit; text-decoration-color: var(--ambre);
  text-decoration-thickness: 2px; text-underline-offset: 3px; }
table { border-collapse: collapse; width: 100%; font-size: .95rem;
  display: block; overflow-x: auto; }
th, td { border: 1px solid var(--bord); padding: .5rem .6rem;
  text-align: left; vertical-align: top; }
th { font-weight: 600; }
li { margin: .25rem 0; }
"""


def en_ligne(texte):
    t = html.escape(texte, quote=False)
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)',
               lambda m: f'<a href="{html.escape(m[2])}">{m[1]}</a>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', t)
    return t


def cellules(ligne):
    return [c.strip() for c in ligne.strip().strip('|').split('|')]


def convertir(markdown):
    markdown = re.sub(r'<!--.*?-->', '', markdown, flags=re.S)
    blocs = re.split(r'\n\s*\n', markdown.strip())
    sortie = []
    titre = 'Politique de confidentialité'
    for bloc in blocs:
        lignes = bloc.strip().split('\n')
        if not lignes[0]:
            continue
        if lignes[0].startswith('# '):
            titre = lignes[0][2:].strip()
            sortie.append(f'<h1>{en_ligne(titre)}</h1>')
        elif lignes[0].startswith('## '):
            sortie.append(f'<h2>{en_ligne(lignes[0][3:].strip())}</h2>')
        elif lignes[0].startswith('|'):
            tete, *corps = [cellules(l) for l in lignes if l.strip()]
            corps = [r for r in corps if not all(set(c) <= set('-: ')
                                                  for c in r)]
            sortie.append('<table><thead><tr>' + ''.join(
                f'<th>{en_ligne(c)}</th>' for c in tete) + '</tr></thead><tbody>')
            for rangee in corps:
                sortie.append('<tr>' + ''.join(
                    f'<td>{en_ligne(c)}</td>' for c in rangee) + '</tr>')
            sortie.append('</tbody></table>')
        elif lignes[0].startswith('- '):
            elements = []
            for l in lignes:
                if l.startswith('- '):
                    elements.append(l[2:].strip())
                else:
                    elements[-1] += ' ' + l.strip()
            sortie.append('<ul>' + ''.join(
                f'<li>{en_ligne(e)}</li>' for e in elements) + '</ul>')
        else:
            texte = ' '.join(l.strip() for l in lignes)
            sortie.append(f'<p>{en_ligne(texte)}</p>')
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titre)}</title>
<style>{STYLE}</style>
</head>
<body>
<main>
{chr(10).join(sortie)}
</main>
</body>
</html>
"""


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding='utf-8') as f:
        page = convertir(f.read())
    with open(sys.argv[2], 'w', encoding='utf-8') as f:
        f.write(page)
