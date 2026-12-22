"""Articles en français sous /fr/actualites/ (index + pages), dans l'habillage des pages communales.

Contenu rédigé et sourcé à la main : chaque montant vient d'une source officielle citée en bas de page,
relue à la date VERIFIE. Ne pas changer VERIFIE sans relire les sources. Écrit par build.py ; seul :
    /usr/bin/python3 scripts/actus.py
"""
import re
from pathlib import Path

import communes
import ossature

SITE = "https://solaire.sitraka.lu"
BASE = "/fr/actualites/"
VERIFIE, VERIFIE_ISO = "21 décembre 2026", "2026-12-21"
SIMU = "https://communes.sitraka.lu/differdange/rapide/"
GUI = ("https://guichet.public.lu/fr/citoyens/aides/logement-construction/klimabonus-2026/aide-installations-techniques.html",
       "Guichet.lu, aide aux installations techniques, Klimabonus 2026")
PRE = ("https://guichet.public.lu/fr/citoyens/aides/logement-construction/prefinancement-photovoltaique/prefinancement-installations-photovoltaiques.html",
       "Guichet.lu, préfinancement des installations photovoltaïques")
REG = ("https://differdange.lu/wp-content/uploads/2026/06/Reglement-communal-Diff-Primes-v.3.2-vers.18_05_2026.pdf",
       "Ville de Differdange, règlement Diff Primes, version 3.2 (PDF)")
ENO = ("https://www.enoprimes.lu/fr/residentiels/primes-renovation-energetique/prime-chauffage/prime-pompe-a-chaleur/",
       "enoprimes, prime pompe à chaleur")
TAR = ("https://differdange.e-community.lu/pricing", "e-community de Differdange, tarifs")
FAQ = ("https://differdange.e-community.lu/faq", "e-community de Differdange, questions fréquentes")
CTR = ("https://differdange.e-community.lu/terms", "e-community de Differdange, contrat et conditions")
KAP = ("https://www.klima-agence.lu/fr/partager-electricite", "Klima-Agence, partager son électricité")
LEN = ("https://www.leneda.eu/fr/blogs/2026/10/15/energy-id-required", "Leneda, Energy ID obligatoire")
TVA = ("https://guichet.public.lu/en/citoyens/aides/logement-construction/aides-indirectes/remboursement-tva-taux-reduit",
       "Guichet.lu, TVA à taux réduit")


def aide_pv(kwc):
    """Klimabonus 2026 : P x (1 155 - 1 155/35 x P), 10 000 € à partir de 15 kW."""
    return 10000 if kwc >= 15 else kwc * (1155 - 1155 / 35 * kwc)


def aide_batterie(kwh):
    """Klimabonus 2026 : Q x (500 - 500/18 x Q), 2 250 € à partir de 9 kWh."""
    return 2250 if kwh >= 9 else kwh * (500 - 500 / 18 * kwh)


def commune(etat, plafond):
    """Diff Primes : la moitié de l'aide de l'État, plafonnée."""
    return min(etat / 2, plafond)


def eur(x):
    return f"{int(x + 0.5):,}".replace(",", "\u00a0") + "\u00a0€"


def tableau(n, legende, tetes, lignes):
    h = "".join(f'<th scope="col">{t}</th>' for t in tetes)
    b = "".join(f'<tr><th scope="row">{x[0]}</th>' + "".join(f"<td>{c}</td>" for c in x[1:]) + "</tr>" for x in lignes)
    return (f'<table class="art-t">'
            f"<caption><b>Tableau {n}.</b> {legende}</caption><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>")


def etapes(L):
    return '<ol class="art-ol">' + "".join(f"<li><strong>{t}</strong> {d}</li>" for t, d in L) + "</ol>"


def _pv():
    r = [(f"Panneaux, {k} kWc" + (" et plus" if k == 15 else ""), aide_pv(k), commune(aide_pv(k), 5000)) for k in (5, 8, 10, 15)]
    r += [(f"Batterie, {k} kWh" + (" et plus" if k == 9 else ""), aide_batterie(k), commune(aide_batterie(k), 1125)) for k in (5, 9)]
    return [(n, eur(a), eur(b), f"<strong>{eur(a + b)}</strong>") for n, a, b in r]


ARTICLES = [
    {"slug": "e-community-differdange-prix-inscription", "court": "e-community",
     "titre": "e-community de Differdange : combien on gagne, combien on paie",
     "desc": "Prix de vente et d'achat, frais, cotisation, inscription et sortie : les tarifs publiés de l'e-community de Differdange, expliqués.",
     "chapo": "À Differdange, un habitant peut vendre son surplus solaire à ses voisins <strong>7,5 centimes le kWh</strong>, hors TVA. "
              "Un voisin sans panneaux peut l'acheter <strong>10 ou 15,1 centimes</strong> hors TVA, selon la distance. Voici tous les frais, y compris ceux qu'on oublie.",
     "corps": "<h2>Les tarifs</h2>" + tableau(1, "Tarifs publiés par l'e-community, tous hors TVA.", ["", "Vous vendez", "Vous achetez"], [
         ("Prix du kWh, à moins de 300 m", "7,5 ct", "10 ct"),
         ("Prix du kWh, ailleurs dans la commune", "7,5 ct", "15,1 ct"),
         ("Frais", "5 € par mois", "compris jusqu'à 333 kWh par mois ; au-delà, 5 € par mois et 1 ct/kWh au lieu de 2,5 ct"),
         ("Cotisation, une seule fois", "50 €", "50 €")])
     + "<p>Le contrat indique une TVA de 8 % sur l'électricité partagée et les frais, et de 17 % sur la cotisation, soit 58,50 € à l'entrée.</p>"
     "<h2>Pourquoi 300 mètres changent le prix</h2><p>Quand le vendeur et l'acheteur sont proches, il n'y a pas de frais de réseau. "
     "Plus loin dans la commune, ils s'ajoutent : 5,1 centimes par kWh. La Klima-Agence mesure les 300 mètres entre les points les plus éloignés du groupe.</p>"
     "<h2>À partir de quand vendre devient intéressant</h2><p>L'e-community compare son prix à environ 3 centimes chez un fournisseur classique. "
     "Le gain est alors de 4,5 centimes par kWh. Il faut donc partager environ <strong>111 kWh par mois</strong> pour couvrir les 5 € de frais. "
     "C'est notre calcul, hors TVA et hors cotisation : regardez le prix de rachat écrit sur votre propre contrat.</p>"
     "<h2>Le prix peut-il changer ?</h2><p>Oui. Le contrat permet de modifier le tarif. Si le nouveau tarif est moins bon pour vous, vous avez 30 jours ouvrés pour le refuser.</p>"
     "<h2>S'inscrire et partir</h2>" + etapes([
         ("Vérifiez que vous pouvez entrer.", "Il faut un contrat d'électricité à son nom dans la commune. Les locataires sont admis."),
         ("Gardez votre fournisseur et votre compteur.", "Il continue de livrer l'électricité que le partage ne couvre pas. Le compteur Smarty suffit."),
         ("Inscrivez-vous en ligne.", "Préparez une facture : votre numéro de point de livraison (POD) y figure. Prévoyez aussi vos coordonnées bancaires."),
         ("Partez quand vous voulez.", "La sortie est sans frais, avec un préavis de 30 jours.")]),
     "liens": [("Rejoindre l'e-community de Differdange", "https://portal.e-community.lu/rejoindre/differdange"),
               ("Estimer ce que rapporte votre surplus", SIMU + "?proj=B")],
     "sources": [TAR, CTR, FAQ, KAP]},
    {"slug": "pompe-a-chaleur-differdange-aides", "court": "Pompe à chaleur",
     "titre": "Pompe à chaleur à Differdange : les aides, et dans quel ordre les demander",
     "desc": "Jusqu'à 12 000 € de l'État et 5 000 € de la Ville pour remplacer une chaudière. Une prime se demande avant de commander, les autres après.",
     "chapo": "Pour remplacer une chaudière au gaz ou au mazout dans une maison existante, l'État verse <strong>jusqu'à 12 000 €</strong> et la Ville "
              "<strong>jusqu'à 5 000 €</strong>. Une troisième prime existe, mais elle se perd si la commande est signée trop tôt.",
     "corps": "<h2>Les trois aides</h2>" + tableau(1, "Pompe à chaleur air-eau, maison existante, à la place d'une chaudière fossile.", ["", "Montant", "Quand la demander"], [
         ("État (Klimabonus)", "12 000 € si la commande est passée avant le 1<sup>er</sup> juillet 2027, sinon 10 000 €", "après les travaux"),
         ("Ville (Diff Primes)", "la moitié de l'aide de l'État, 5 000 € au plus", "après l'accord de l'État, dans les 6 mois"),
         ("Fournisseur (enoprimes)", "1 700 à 2 500 €, selon le projet", "<strong>avant de signer la commande</strong>")])
     + "<p>Sans chaudière à remplacer, l'aide de l'État descend à 8 000 €, ou 6 000 € pour une commande passée après le 30 juin 2027.</p>"
     "<h2>Avant de signer</h2>" + etapes([
         ("Faites ouvrir le dossier enoprimes.", "C'est l'entreprise partenaire qui s'en charge, avant la signature."),
         ("Interrogez la commune.", "Une autorisation de bâtir peut être nécessaire selon l'installation."),
         ("Demandez le niveau de bruit par écrit.", "L'aide de l'État dépend aussi du bruit et du rendement de l'appareil."),
         ("Gardez la commande datée.", "Elle prouve votre droit au montant majoré.")])
     + "<h2>Après les travaux</h2>" + etapes([
         ("Envoyez la demande à l'État.", "Elle se fait sur MyGuichet.lu, avec la facture."),
         ("Envoyez ensuite la demande à la Ville.", "Vous avez 6 mois après le document qui confirme l'aide de l'État. Joignez ce document et la facture payée.")])
     + "<h2>Deux dates à retenir</h2><p><strong>1<sup>er</sup> janvier 2027 :</strong> le préfinancement s'ouvre aux pompes à chaleur. Une entreprise inscrite "
     "pourra déduire l'aide de l'État de votre facture. Vous n'aurez plus à avancer cette part.</p>"
     "<p><strong>30 juin 2027 :</strong> dernier jour de commande pour les 2 000 € de plus de l'État. La facture doit suivre avant la fin de 2028.</p>",
     "liens": [("Estimer votre reste à payer et vos économies", SIMU + "?proj=C")],
     "sources": [GUI, REG, ENO]},
    {"slug": "panneaux-solaires-batterie-differdange-aides", "court": "Panneaux et batterie",
     "titre": "Panneaux solaires et batterie à Differdange : combien donnent l'État et la Ville",
     "desc": "Pour 10 kWc de panneaux, l'État donne 8 250 € et la Ville 4 125 €. Les montants par taille, la batterie, le balcon et le préfinancement.",
     "chapo": f"Pour une installation de 10 kWc, l'État donne <strong>{eur(aide_pv(10))}</strong> et la Ville de Differdange "
              f"<strong>{eur(commune(aide_pv(10), 5000))}</strong>. Voici les montants pour les autres tailles, et pour une batterie.",
     "corps": "<h2>Les montants par taille</h2>" + tableau(1, "Aides estimées. Notre calcul, à partir de la formule de l'État et du règlement de la Ville.", ["", "État", "Ville", "Total"], _pv())
     + "<p>La Ville verse la moitié de l'aide de l'État, avec un plafond de 5 000 € pour les panneaux et de 1 125 € pour la batterie. "
     "Ses aides sont réservées aux particuliers et dépendent du budget disponible.</p>"
     "<h2>Un panneau de balcon</h2><p>Pour une petite installation de moins de 0,8 kWc, la Ville rembourse la moitié du prix, jusqu'à 500 €.</p>"
     "<h2>Ne pas avancer l'aide de l'État</h2><p>Avec le préfinancement, l'installateur déduit l'aide de l'État de la facture finale. Deux conditions comptent : "
     "il doit être inscrit au registre officiel, et l'acompte ne peut pas dépasser 30 % du prix. L'aide de la Ville, elle, arrive toujours après.</p>"
     "<h2>Les étapes</h2>" + etapes([
         ("Choisissez l'autoconsommation.", "L'aide de l'État l'exige : vous consommez d'abord votre électricité et vendez le reste au prix du marché ou par le partage."),
         ("Créez votre Energy ID sur Leneda.", "Il est demandé pour raccorder des panneaux depuis le 15 octobre 2026."),
         ("Vérifiez la TVA sur le devis.", "Elle est de 3 % pour des panneaux posés sur un logement."),
         ("Demandez l'aide de la Ville dans les 6 mois.", "Le délai part du document qui confirme l'aide de l'État.")]),
     "liens": [("Estimer votre reste à payer et vos économies", SIMU + "?proj=B"),
               ("Voir le solaire à Differdange en chiffres", "/fr/commune/differdange/")],
     "sources": [GUI, PRE, REG, LEN, TVA]},
]

CSS = """<style>
  .art{max-width:44rem}.art h1{max-width:none;font-size:clamp(27px,4.4vw,40px)}.art .standfirst{font-size:18px}
  .art h2{font-family:var(--display);font-size:21px;line-height:1.25;margin:34px 0 8px}
  .art p,.art li{font-size:16.5px}.art-d{font-size:13.5px!important;color:var(--ink-2);margin:12px 0 0}
  .art table.art-t{width:100%;min-width:0;table-layout:auto;border-collapse:collapse;border-top:1.5px solid var(--ink);border-bottom:1.5px solid var(--ink);margin:8px 0 14px;font:15.5px/1.45 var(--body)}
  .art table.art-t caption{text-align:left;white-space:normal;font:14px/1.45 var(--body);color:var(--ink-2);padding:0 0 8px}.art table.art-t caption b{font:inherit;font-weight:700;color:var(--ink);letter-spacing:0;text-transform:none}
  .art table.art-t th,.art table.art-t td{position:static;background:none;font:inherit;letter-spacing:0;text-transform:none;white-space:normal;text-align:left;vertical-align:top;color:var(--ink);padding:9px 16px 9px 0;border:0;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}
  .art table.art-t thead th{font-weight:600;font-size:14px;color:var(--ink-2);border-bottom:1px solid var(--ink)}.art table.art-t tbody th{font-weight:600}
  .art table.art-t th:last-child,.art table.art-t td:last-child{padding-right:0}.art table.art-t tbody tr:last-child>*{border-bottom:0}
  .art a,.art-lien a{color:var(--amber-text)}
  .art-ol{padding-left:1.3em;margin:10px 0}.art-ol li{margin:0 0 9px;padding-left:.25em}
  .art-go{border-top:1.5px solid var(--ink);margin-top:34px;padding-top:14px}.art-go p{margin:0 0 8px}.art-go a{font-weight:600}
  .art-src{font-size:14px!important}.art-src li{font-size:14px;margin-bottom:4px}
  .art-l{list-style:none;padding:0;margin:26px 0 0}.art-l li{border-top:1px solid var(--line);padding:18px 0}.art-l h2{margin:0 0 6px}.art-l p{margin:0;color:var(--ink-2)}
  @media(max-width:560px){.art table.art-t{font-size:14.5px}.art table.art-t th,.art table.art-t td{padding-right:10px}}
</style>"""
AVERT = ("Page d'information indépendante, qui n'est pas publiée par la Ville. Montants vérifiés le " + VERIFIE + ". "
         "Ce sont des estimations : l'administration décide au vu de votre dossier.")


def _typo(t):
    """Espaces insécables du français, dans le texte seulement (jamais dans les balises)."""
    def f(x):
        x = re.sub(r" (?=[:;?!»])", "\u00a0", x).replace("« ", "«\u00a0")
        x = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "\u00a0", x)
        return re.sub(r"(?<=\d) (?=(?:€|ct|kWh|kWc|m\b|mois|jours|centimes))", "\u00a0", x)
    return "".join(x if x.startswith("<") else f(x) for x in re.split(r"(<[^>]+>)", t))


def write_all(root, person):
    """Écrit l'index et les articles, relie la page communale de Differdange ; renvoie les groupes du sitemap."""
    src = (root / "fr" / "index.html").read_text()
    style = re.search(r"<style>(.*?)</style>", src, re.S).group(1)
    mast = re.search(r"<!--MASTHEAD-->.*?<!--/MASTHEAD-->", src, re.S).group(0)
    h = re.search(r'<h2 id="colophon-h">.*?</h2>', src, re.S).group(0)
    common = re.search(r"<!--COLOPHON_COMMON-->.*?<!--/COLOPHON_COMMON-->", src, re.S).group(0)
    foot = communes._colophon(h, common, [AVERT])
    home = ("Le photovoltaïque au Luxembourg", "/fr/")

    def ecrire(path, titre, desc, body, crumbs, node):
        url = SITE + path
        ld = {"@context": "https://schema.org", "@graph": [node, communes._breadcrumb(url, [(n, SITE + (u or path)) for n, u in crumbs])]}
        f = root / path.strip("/") / "index.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(communes._shell("fr", titre, desc, url, [("fr", url)], style, mast,
                                     f'{CSS}<article class="art">{ossature.crumbs(crumbs, "fr")}{_typo(body)}</article>{foot}', ld))
        return ((("fr", path),), {"fr": VERIFIE_ISO})

    groups = []
    for a in ARTICLES:
        path = BASE + a["slug"] + "/"
        body = (f'<h1>{a["titre"]}</h1><p class="standfirst">{a["chapo"]}</p><p class="art-d">Sitraka Forler, montants vérifiés le {VERIFIE}</p>'
                + a["corps"] + '<div class="art-go">' + "".join(f'<p><a href="{u}">{t}</a></p>' for t, u in a["liens"]) + "</div>"
                + '<h2>Sources</h2><ul class="art-src">' + "".join(f'<li><a href="{u}">{t}</a></li>' for u, t in a["sources"]) + "</ul>"
                + "<h2>À lire aussi</h2><ul>" + "".join(f'<li><a href="{BASE}{o["slug"]}/">{o["titre"]}</a></li>' for o in ARTICLES if o is not a) + "</ul>")
        groups.append(ecrire(path, a["titre"], a["desc"], body, [home, ("Actualités", BASE), (a["court"], None)], {
            "@type": "Article", "@id": SITE + path + "#article", "headline": a["titre"], "description": a["desc"], "inLanguage": "fr",
            "mainEntityOfPage": SITE + path, "image": SITE + "/og.png", "datePublished": VERIFIE_ISO, "dateModified": VERIFIE_ISO,
            "author": person, "publisher": person, "about": {"@type": "Place", "name": "Differdange"}, "citation": [u for u, _ in a["sources"]]}))
    titre, desc = "Solaire et pompe à chaleur à Differdange : aides et partage d'électricité", (
        "Trois guides courts et sourcés pour les habitants de Differdange : e-community, aides pour la pompe à chaleur, aides pour les panneaux et la batterie.")
    body = (f'<h1>{titre}</h1><p class="standfirst">{desc}</p><ul class="art-l">' + "".join(
        f'<li><h2><a href="{BASE}{a["slug"]}/">{a["titre"]}</a></h2><p>{a["desc"]}</p></li>' for a in ARTICLES) + "</ul>")
    groups.insert(0, ecrire(BASE, titre, desc, body, [home, ("Actualités", None)],
                            {"@type": "CollectionPage", "@id": SITE + BASE, "url": SITE + BASE, "name": titre, "description": desc, "inLanguage": "fr"}))
    p = root / "fr" / "commune" / "differdange" / "index.html"
    s = re.sub(r"<!--ACTUS-->.*?<!--/ACTUS-->", "", p.read_text(), flags=re.S)
    bloc = ('<!--ACTUS--><style>.art-lien a{color:var(--amber-text)}</style><section aria-labelledby="actus-h"><h2 id="actus-h">Pour les habitants de Differdange</h2><ul class="art-lien">'
            + "".join(f'<li><a href="{BASE}{a["slug"]}/">{a["titre"]}</a></li>' for a in ARTICLES) + "</ul></section><!--/ACTUS-->\n")
    i = s.rindex("</main>")
    p.write_text(s[:i] + _typo(bloc) + s[i:])
    return groups


if __name__ == "__main__":
    ROOT = Path(__file__).resolve().parent.parent
    G = write_all(ROOT, {"@type": "Person", "@id": "https://sitraka.lu/#person", "name": "Sitraka Forler", "url": "https://sitraka.lu/"})
    sm = ROOT / "sitemap.xml"   # même ligne que build.write_seo
    t = re.sub(r"<url><loc>[^<]*/fr/actualites/.*?</url>\n?", "", sm.read_text())
    rows = "".join(f'<url><loc>{SITE}{p}</loc><lastmod>{d["fr"]}</lastmod><xhtml:link rel="alternate" hreflang="fr" href="{SITE}{p}"/>'
                   f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{p}"/></url>\n' for ((_, p),), d in G)
    sm.write_text(t.replace("</urlset>", rows + "</urlset>"))
    print(len(G), "pages")
