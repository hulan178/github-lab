from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo
import xml.etree.ElementTree as ET

TITLE = "Le message de 22 h 17"
BOOK_ID = "urn:uuid:61cca009-7db9-4bde-a6af-5ba51c4c85a4"
BOOK_DATE = (2026, 12, 1, 0, 0, 0)


def write_entry(book, filename, text, compression=ZIP_DEFLATED):
    entry = ZipInfo(filename, date_time=BOOK_DATE)
    book.writestr(entry, text, compress_type=compression)

def xhtml(title, body):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="fr" lang="fr">
<head><title>{title}</title><meta charset="utf-8"/><link rel="stylesheet" href="reader.css"/></head>
<body>{body}</body></html>'''

pages = {
    "ch1.xhtml": xhtml("Une voix dans le silence", """<h1>Le message de 22 h 17</h1>
<h2>1. Une voix dans le silence</h2>
<p>À vingt-deux heures, Lina était encore dans le studio de la radio universitaire. Dehors, la pluie effaçait les lumières du campus. Elle allait éteindre la console quand un voyant vert s’est allumé.</p>
<p>« Si quelqu’un m’entend, ne fermez pas la porte de la salle trois. »</p>
<p>La voix était calme. Après un bref silence, Lina a entendu trois coups, toujours au même rythme. L’écran indiquait 22 h 17. Or, d’après le programme, le dernier enregistrement devait finir à vingt et une heures.</p>
<p>Elle a appelé son ami Malik. Il lui a conseillé de prévenir la gardienne. Avant de quitter le studio, Lina a écouté le message une deuxième fois. Cette fois, elle a remarqué un détail : derrière la voix, une horloge sonnait quatre heures.</p>
<p>Si l’enregistrement avait été fait ce soir-là, pourquoi entendait-on cette horloge ?</p>
<aside epub:type="sidebar"><p><strong>Pause.</strong> Sans relire, nommez l’heure affichée et l’indice qui rend l’enregistrement étrange.</p></aside>"""),
    "ch2.xhtml": xhtml("La porte de la salle trois", """<h2>2. La porte de la salle trois</h2>
<p>La gardienne, Madame Roche, connaissait bien le vieux bâtiment. Elle a pris ses clés et a accompagné Lina jusqu’au sous-sol. La salle trois était vide, mais une boîte en carton était posée devant la porte.</p>
<p>À l’intérieur, elles ont trouvé des cassettes et un carnet. Le carnet appartenait à une ancienne étudiante qui avait réalisé un documentaire sur la radio. Elle avait demandé à ses camarades de raconter un souvenir dans la salle trois, parce que le bâtiment devait bientôt être rénové.</p>
<p>« On devait fermer cette salle le lendemain », a expliqué Madame Roche. « Voilà pourquoi elle voulait qu’on laisse la porte ouverte. Elle attendait encore un témoignage. »</p>
<p>De retour au studio, Lina a trouvé la cause du signal. Une ancienne liste de lecture s’était lancée automatiquement après l’émission du soir. Les trois coups faisaient partie du message enregistré.</p>
<p>Le lendemain, Lina et Malik ont proposé une nouvelle émission. Ils voulaient retrouver les personnes du documentaire et leur demander ce dont elles se souvenaient. La première à répondre a été Madame Roche.</p>
<aside epub:type="sidebar"><p><strong>Pause.</strong> Résumez en une phrase pourquoi le message a été reçu si tard.</p></aside>"""),
    "review.xhtml": xhtml("Carnet de lecture", """<h2>Carnet de lecture</h2>
<p>Relisez l’histoire, puis écrivez une phrase pour chaque question.</p>
<ol>
<li>Pourquoi Lina pense-t-elle que le message a été enregistré plus tôt ?</li>
<li>Pourquoi l’étudiante voulait-elle que la salle reste ouverte ?</li>
<li>Quel événement explique le signal reçu à 22 h 17 ?</li>
</ol>
<h3>Expressions à réutiliser</h3>
<dl>
<dt>aller + infinitif, quand…</dt><dd>Une action sur le point de se produire est interrompue.</dd>
<dt>d’après</dt><dd>Selon une source ou une information.</dd>
<dt>prévenir quelqu’un</dt><dd>Informer une personne pour qu’elle puisse agir.</dd>
<dt>être sur le point de</dt><dd>Être tout près de faire quelque chose.</dd>
<dt>se lancer automatiquement</dt><dd>Commencer sans intervention humaine.</dd>
<dt>se souvenir de</dt><dd>Garder quelque chose en mémoire.</dd>
</dl>
<h3>Réactivation</h3>
<p>Deux jours après, racontez la fin sans rouvrir le chapitre. Une semaine après, expliquez la différence entre l’heure du message et l’heure de l’enregistrement.</p>
<p>Défi B1–B2 : écrivez 75 à 100 mots du point de vue de Madame Roche. Employez <em>d’après</em> pour citer une source, et <em>pourtant</em> pour introduire un fait inattendu.</p>
<p><a href="answers.xhtml">Vérifier mes réponses</a></p>"""),
    "answers.xhtml": xhtml("Réponses", """<h2>Réponses</h2>
<ol>
<li>Lina entend une horloge sonner quatre heures, alors que le message arrive à 22 h 17.</li>
<li>L’ancienne étudiante attend encore un témoignage pour son documentaire. Elle veut pouvoir utiliser la salle avant sa fermeture.</li>
<li>Une ancienne liste de lecture se lance automatiquement après l’émission du soir et diffuse l’enregistrement.</li>
</ol>
<p>Pour le défi écrit, vérifiez que votre récit indique la raison du message, cite une source et emploie <em>pourtant</em> pour relier deux idées.</p>
<p><a href="review.xhtml">Retour au carnet de lecture</a></p>"""),
}

nav_items = [
    ("ch1.xhtml", "Une voix dans le silence"),
    ("ch2.xhtml", "La porte de la salle trois"),
    ("review.xhtml", "Carnet de lecture"),
    ("answers.xhtml", "Réponses"),
]
nav_links = "".join(f'<li><a href="{filename}">{title}</a></li>' for filename, title in nav_items)
manifest = "".join(
    f'<item id="p{i}" href="{filename}" media-type="application/xhtml+xml"/>'
    for i, (filename, _) in enumerate(nav_items, 1)
)
spine = "".join(f'<itemref idref="p{i}"/>' for i in range(1, len(nav_items) + 1))
opf = f'''<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="uid" version="3.0">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="uid">{BOOK_ID}</dc:identifier><dc:title>{TITLE}</dc:title>
<dc:language>fr</dc:language><dc:creator>Atelier de lecture</dc:creator>
<meta property="dcterms:modified">2026-12-01T00:00:00Z</meta>
</metadata>
<manifest>{manifest}<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
<item id="css" href="reader.css" media-type="text/css"/></manifest>
<spine>{spine}</spine></package>'''

out = Path(__file__).with_name("Le-message-de-22h17.epub")
with ZipFile(out, "w") as book:
    write_entry(book, "mimetype", "application/epub+zip", ZIP_STORED)
    write_entry(book, "META-INF/container.xml", '''<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+xml"/></rootfiles></container>''')
    write_entry(book, "OEBPS/package.opf", opf)
    write_entry(book, "OEBPS/nav.xhtml", xhtml("Sommaire", f'<nav epub:type="toc"><h1>Sommaire</h1><ol>{nav_links}</ol></nav>'))
    write_entry(book, "OEBPS/reader.css", "body{line-height:1.55} h1{margin-bottom:1em} dt{font-weight:bold} dd{margin-bottom:.7em} aside{margin:1.1em 0;padding:.1em .8em;border-inline-start:.2em solid currentColor}")
    for filename, xml in pages.items():
        write_entry(book, f"OEBPS/{filename}", xml)

with ZipFile(out) as book:
    first = book.infolist()[0]
    assert first.filename == "mimetype" and first.compress_type == ZIP_STORED
    assert book.testzip() is None
    for name in book.namelist():
        if name.endswith((".xml", ".xhtml", ".opf")):
            ET.fromstring(book.read(name))
print(out.name)
