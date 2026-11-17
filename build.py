#!/usr/bin/env python3
"""
Générateur du site Flexarion.

    python3 build.py

Produit le site statique complet dans le dossier docs/ (prêt pour GitHub Pages).
Tout le contenu des pages est dans ce fichier : modifiez le texte ici, relancez
la commande, puis poussez sur GitHub. Ne modifiez pas docs/ à la main (écrasé à
chaque génération), sauf pour y déposer le fichier de validation Google.
"""
import json
import shutil
from datetime import date
from html import escape
from pathlib import Path

# =====================================================================
# CONFIGURATION — à adapter par le groupe
# =====================================================================

# Adresse publique du site, SANS slash final.
# GitHub Pages (dépôt "flexarion") : https://<pseudo-github>.github.io/flexarion
SITE_URL = "https://damez-jean-25010581.github.io/flexarion"

EMAIL = "flexarion.studio@example.com"  # remplacez par la vraie adresse du groupe

# Réseaux sociaux : renseignez l'URL dès que le compte existe (laisser "" sinon).
# Les liens apparaissent automatiquement dans le pied de page, la page contact
# et les données structurées (sameAs), ce qui aide Google à relier les profils.
SOCIALS = [
    ("Instagram", ""),
    ("TikTok", ""),
    ("X / Twitter", ""),
    ("Bluesky", ""),
    ("YouTube", ""),
    ("LinkedIn", ""),
    ("itch.io", ""),
    ("Discord", ""),
]

GAME = "Les Veilleurs d'Asterion"
TODAY = date.today().isoformat()

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
STATIC = ROOT / "static"

# =====================================================================
# Outils de gabarit
# =====================================================================

NAV = [
    ("", "Accueil"),
    ("studio/", "Le studio"),
    ("jeu/", "Le jeu"),
    ("devlog/", "Devlog"),
    ("contact/", "Contact & presse"),
]

TEAM = [
    ("IM", "Inès Marchetti", "Direction créative & narration", "#ffb35a",
     "Ancienne développeuse web devenue autrice. Elle écrit l'histoire d'Asterion et tient le carnet de bord du studio."),
    ("TR", "Théo Rambert", "Programmation gameplay", "#5fe1ff",
     "Spécialiste de Godot et de la physique de jeu. C'est lui qui fait tourner la gravité de la Couronne."),
    ("YB", "Yanis Belkacem", "Direction artistique & 3D", "#ff8f6b",
     "Il peint la lumière avant de modéliser les formes. Responsable de l'identité visuelle de Flexarion."),
    ("CV", "Clara Vidal", "Son & musique", "#b6a4ff",
     "Compositrice, elle enregistre des sons dans les carrières de Bibémus pour fabriquer la voix des Résonants."),
]


def url(path):
    return f"{SITE_URL}/{path}"


def rel(depth):
    return "../" * depth


def socials_active():
    return [(n, u) for n, u in SOCIALS if u]


def jsonld(data):
    return ('<script type="application/ld+json">'
            + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
            + "</script>")


ORG_ID = f"{SITE_URL}/#organisation"
ORGANIZATION = {
    "@context": "https://schema.org",
    "@type": "Organization",
    "@id": ORG_ID,
    "name": "Flexarion",
    "alternateName": ["Flexarion Studio", "Studio Flexarion"],
    "url": f"{SITE_URL}/",
    "logo": url("assets/img/flexarion-logo-512.png"),
    "image": url("assets/img/og-image.png"),
    "description": "Flexarion est un studio de développement de jeux vidéo indépendant, spécialisé dans la science-fiction, basé à Aix-en-Provence.",
    "foundingDate": "2023",
    "foundingLocation": {"@type": "Place", "name": "Aix-en-Provence"},
    "address": {
        "@type": "PostalAddress",
        "addressLocality": "Aix-en-Provence",
        "postalCode": "13100",
        "addressRegion": "Provence-Alpes-Côte d'Azur",
        "addressCountry": "FR",
    },
    "areaServed": "FR",
    "email": EMAIL,
    "numberOfEmployees": {"@type": "QuantitativeValue", "value": 4},
    "knowsAbout": ["jeu vidéo", "science-fiction", "Godot Engine", "game design", "jeu indépendant"],
    "sameAs": [u for _, u in socials_active()],
}


def breadcrumb_ld(items):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url(path)}
            for i, (name, path) in enumerate(items)
        ],
    }


def breadcrumb_html(items, depth):
    lis = []
    for i, (name, path) in enumerate(items):
        if i == len(items) - 1:
            lis.append(f'<li aria-current="page">{escape(name)}</li>')
        else:
            lis.append(f'<li><a href="{rel(depth)}{path}">{escape(name)}</a></li>')
    return f'<nav class="breadcrumb" aria-label="Fil d\'Ariane"><ol>{"".join(lis)}</ol></nav>'


def page(*, path, title, description, body, ld=(), og_type="website",
         og_image="assets/img/og-image.png", extra_head="", noindex=False, absolute=False):
    """Assemble une page complète. `path` = chemin relatif ("" pour l'accueil)."""
    depth = path.count("/")
    base = f"{SITE_URL}/" if absolute else rel(depth)
    canonical = url(path)

    nav_items = []
    for p, label in NAV:
        current = ' aria-current="page"' if (p == path or (p and path.startswith(p))) else ""
        nav_items.append(f'<li><a href="{base}{p}"{current}>{label}</a></li>')

    footer_social = "".join(
        f'<li><a href="{escape(u)}" rel="me noopener" target="_blank">{escape(n)}</a></li>'
        for n, u in socials_active()
    ) or '<li><a href="' + base + 'contact/">Réseaux sociaux : bientôt</a></li>'

    robots = "noindex, follow" if noindex else "index, follow, max-image-preview:large"
    ld_html = "".join(jsonld(x) for x in ld)

    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#07080e">
<meta name="author" content="Flexarion">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Flexarion">
<meta property="og:locale" content="fr_FR">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:image" content="{url(og_image)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Flexarion, studio de jeux vidéo de science-fiction à Aix-en-Provence">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(title)}">
<meta name="twitter:description" content="{escape(description)}">
<meta name="twitter:image" content="{url(og_image)}">
<link rel="icon" href="{base}assets/img/favicon-48.png" type="image/png" sizes="48x48">
<link rel="icon" href="{base}assets/img/favicon-192.png" type="image/png" sizes="192x192">
<link rel="icon" href="{base}assets/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{base}assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;700&display=swap">
<link rel="stylesheet" href="{base}assets/css/style.css">
<link rel="alternate" type="application/rss+xml" title="Devlog Flexarion" href="{url('devlog/rss.xml')}">
<script>document.documentElement.classList.add("js")</script>
{extra_head}{ld_html}
</head>
<body>
<a class="skip-link" href="#contenu">Aller au contenu</a>
<header class="site-header">
  <div class="container header-inner">
    <a class="brand" href="{base}" aria-label="Flexarion, retour à l'accueil">
      <img src="{base}assets/img/flexarion-logo-mark.svg" alt="" width="36" height="36">
      <span>FLEXARION</span>
    </a>
    <button class="nav-toggle" aria-expanded="false" aria-controls="menu" aria-label="Ouvrir le menu"><span></span></button>
    <nav class="site-nav" id="menu" aria-label="Navigation principale">
      <ul>{"".join(nav_items)}</ul>
    </nav>
  </div>
</header>
<main id="contenu">
{body}
</main>
<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-about">
        <a class="brand" href="{base}"><img src="{base}assets/img/flexarion-logo-mark.svg" alt="" width="36" height="36"><span>FLEXARION</span></a>
        <p style="margin-top:14px"><strong>Flexarion</strong> est un studio de jeux vidéo indépendant spécialisé dans la science-fiction, basé à Aix-en-Provence. En développement : <a href="{base}jeu/">{GAME}</a>.</p>
      </div>
      <div>
        <h2>Explorer</h2>
        <ul>
          <li><a href="{base}studio/">Le studio Flexarion</a></li>
          <li><a href="{base}jeu/">{GAME}</a></li>
          <li><a href="{base}devlog/">Devlog</a></li>
          <li><a href="{base}contact/">Contact & kit presse</a></li>
        </ul>
      </div>
      <div>
        <h2>Suivre Flexarion</h2>
        <ul>{footer_social}<li><a href="{base}devlog/rss.xml">Flux RSS du devlog</a></li></ul>
      </div>
    </div>
    <div class="footer-bottom">
      <span>© {date.today().year} Flexarion — Studio de jeux vidéo, Aix-en-Provence</span>
      <a href="{base}mentions-legales/">Mentions légales</a>
    </div>
  </div>
</footer>
<script src="{base}assets/js/main.js" defer></script>
</body>
</html>
"""


ICONS = {
    "orbit": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="3.2"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(-25 12 12)"/></svg>',
    "sun": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></svg>',
    "wave": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M2 12c2-5 4-5 6 0s4 5 6 0 4-5 6 0"/><circle cx="12" cy="12" r="1"/></svg>',
    "memory": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M12 2l8.5 5v10L12 22l-8.5-5V7z"/><path d="M12 7v10M7.5 9.5l9 5M16.5 9.5l-9 5"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
    "team": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="8" cy="9" r="3"/><circle cx="17" cy="10" r="2.5"/><path d="M2.5 20c.8-3.5 3-5 5.5-5s4.7 1.5 5.5 5M14 15.5c2.6-.6 5.5.6 6.5 4"/></svg>',
}


def card(icon, title, text):
    return f'<article class="card reveal"><div class="icon">{ICONS[icon]}</div><h3>{title}</h3><p>{text}</p></article>'


# =====================================================================
# DEVLOG — ajouter un article = ajouter un dict en tête de liste
# =====================================================================

POSTS = [
    {
        "slug": "gravite-tournante-godot",
        "number": 2,
        "date": "2026-11-16",
        "title": "Devlog #2 — Simuler la gravité tournante de la Couronne dans Godot 4",
        "h1": "Devlog #2 : simuler la gravité tournante de la Couronne dans Godot 4",
        "description": "Comment le studio Flexarion simule la gravité d'un anneau en rotation dans Godot 4 pour Les Veilleurs d'Asterion : calculs, code GDScript et prototypes ratés.",
        "excerpt": "Marcher au plafond d'un anneau de 2 km de diamètre, sans donner le mal de mer au joueur : nos trois prototypes, les calculs et le code.",
        "author": "Théo Rambert",
        "author_initials": "TR",
        "author_color": "#5fe1ff",
        "image": "flexarion-la-couronne-anneau-alien.svg",
        "image_alt": "Vue intérieure de la Couronne, l'anneau extraterrestre dont le sol remonte vers le ciel",
        "reading": 6,
        "tags": ["Programmation", "Godot 4", "Physique"],
        "body": """
<p>Dans <a href="../../jeu/">Les Veilleurs d'Asterion</a>, presque tout le jeu se déroule à l'intérieur de <strong>la Couronne</strong>, un anneau extraterrestre qui tourne sur lui-même pour recréer une pesanteur. C'est une idée vieille comme la science-fiction (on la trouve chez Arthur C. Clarke comme dans <em>2001</em>), mais la mettre dans les mains d'un joueur, c'est une autre histoire. Voici comment on s'y est pris chez Flexarion, et ce qui n'a pas marché.</p>

<h2>Un peu de physique (promis, c'est court)</h2>
<p>Sur un anneau en rotation, il n'y a pas de « vraie » gravité : c'est le sol qui pousse en permanence le personnage vers le centre pour l'obliger à tourner avec lui. Pour la personne qui se tient debout, cela ressemble exactement à une force qui la tire <em>vers l'extérieur</em>. Son intensité vaut :</p>
<blockquote><strong>g = ω² × r</strong> — où ω est la vitesse de rotation (en radians par seconde) et r la distance à l'axe.</blockquote>
<p>Notre Couronne mesure 1 km de rayon. Pour obtenir une pesanteur proche de celle de la Terre (9,81 m/s²), il faut donc ω ≈ 0,099 rad/s, soit <strong>un tour complet toutes les 63 secondes environ</strong>. Les joueurs ne le verront jamais directement, mais les ombres portées par Asterion, elles, défilent à ce rythme : c'est devenu l'horloge du jeu.</p>
<p>Conséquence intéressante : la pesanteur dépend du rayon. Plus on monte dans les rayons qui relient l'anneau à son moyeu central, plus on devient léger. À mi-hauteur, on pèse moitié moins ; au centre, on flotte.</p>

<h2>Prototype 1 : tourner vraiment le décor (abandonné)</h2>
<p>Notre première idée était la plus « honnête » : faire réellement tourner tout le niveau autour de son axe et laisser le moteur physique faire le reste. Résultat : des objets qui tremblent, des collisions qui ratent à grande vitesse en bord d'anneau, et un éclairage à recalculer en permanence. Au bout de deux jours, on a rangé ce prototype.</p>

<h2>Prototype 2 : une gravité radiale par personnage</h2>
<p>On a inversé le problème : <strong>le décor reste immobile</strong> et chaque corps reçoit sa propre gravité, dirigée de l'axe de l'anneau vers l'extérieur. Dans Godot 4, il suffit de mettre à jour <code>up_direction</code> du <code>CharacterBody3D</code> à chaque image, puis de réaligner doucement le personnage :</p>
<pre><code>extends CharacterBody3D

@export var ring_center := Vector3.ZERO
@export var ring_axis := Vector3.FORWARD   # axe de rotation de la Couronne
@export var spin_speed := 0.099            # ω en rad/s

func ring_gravity() -> Vector3:
    # Distance à l'axe : on retire la composante parallèle à l'axe
    var offset := global_position - ring_center
    var radial := offset - ring_axis * offset.dot(ring_axis)
    # g = ω² × r, dirigée vers l'extérieur de l'anneau
    return radial * spin_speed * spin_speed

func _physics_process(delta: float) -> void:
    var g := ring_gravity()
    up_direction = -g.normalized()
    velocity += g * delta

    # Réaligne le personnage sur le nouveau « haut » sans à-coup
    var forward := (-global_basis.z).slide(up_direction).normalized()
    var target := Basis.looking_at(forward, up_direction)
    global_basis = global_basis.slerp(target, 1.0 - exp(-8.0 * delta))

    move_and_slide()</code></pre>
<p>La fonction <code>ring_gravity()</code> applique directement la formule g = ω² × r : la légèreté dans les rayons apparaît donc toute seule, sans code spécifique. Le lissage exponentiel de la dernière ligne évite que la caméra « claque » quand on passe d'un sol à un mur.</p>

<h2>Prototype 3 : le mal des transports</h2>
<p>Lors de notre premier test avec six personnes extérieures au studio, deux ont dû poser la manette au bout de dix minutes. En cause : la caméra suivait trop fidèlement la rotation du personnage. Nous avons donc :</p>
<ul>
  <li>découplé la caméra du corps, avec son propre lissage plus lent ;</li>
  <li>gardé l'horizon visuel (la courbe de l'anneau) toujours visible en haut de l'écran ;</li>
  <li>ajouté une option d'accessibilité qui réduit la vitesse de réalignement.</li>
</ul>
<p>Au deuxième test, plus personne n'a décroché. Une joueuse nous a même dit que marcher vers le plafond était « la chose la plus calme qu'elle ait faite dans un jeu ». On garde la phrase.</p>

<div class="callout"><strong>Et l'effet Coriolis ?</strong> Sur un vrai anneau de cette taille, un objet lâché ne tomberait pas tout droit : il dévierait légèrement. Nous le simulons uniquement sur les sauts longs dans les rayons, où il devient une mécanique de visée. Partout ailleurs, il rendait le jeu frustrant sans rien apporter.</div>

<h2>Ce que ça change pour le game design</h2>
<p>La gravité variable n'est plus un simple décor : elle est devenue un outil d'exploration. Plus on approche du moyeu, plus les sauts portent loin, et certaines salles des Résonants ne sont accessibles qu'en « tombant vers le haut ». Dans le prochain devlog, Yanis vous montrera comment la lumière mourante d'Asterion dessine ces chemins.</p>
""",
    },
    {
        "slug": "pourquoi-une-etoile-mourante",
        "number": 1,
        "date": "2026-11-16",
        "title": "Devlog #1 — Pourquoi Flexarion fait un jeu sur une étoile qui meurt",
        "h1": "Devlog #1 : pourquoi Flexarion fait un jeu sur une étoile qui meurt",
        "description": "Premier devlog du studio Flexarion : l'origine des Veilleurs d'Asterion, un jeu de science-fiction contemplatif né face à la Sainte-Victoire, à Aix-en-Provence.",
        "excerpt": "Un coucher de soleil sur la Sainte-Victoire, une question qui ne nous a plus quittés, et notre choix de faire un jeu de science-fiction sans arme.",
        "author": "Inès Marchetti",
        "author_initials": "IM",
        "author_color": "#ffb35a",
        "image": "flexarion-asterion-etoile-mourante.svg",
        "image_alt": "Asterion, géante rouge en fin de vie entourée de l'anneau de la Couronne",
        "reading": 5,
        "tags": ["Studio", "Game design", "Univers"],
        "body": """
<p>Bienvenue sur le journal de développement de <strong>Flexarion</strong> ! Ici, nous allons raconter, sans filtre, la fabrication de notre premier jeu, <a href="../../jeu/">Les Veilleurs d'Asterion</a>. Prototypes ratés, choix techniques, croquis : tout y passera. Pour commencer, il fallait bien répondre à la question qu'on nous pose le plus souvent : <em>pourquoi un jeu sur une étoile qui meurt ?</em></p>

<h2>Tout est parti d'une montagne</h2>
<p>Un soir de septembre, depuis les hauteurs d'Aix-en-Provence, nous regardions le soleil se coucher derrière nous et allumer la Sainte-Victoire en rouge. Pendant quelques minutes, la montagne avait la couleur d'une braise. Théo a dit en riant : « On dirait une planète qui regarde son soleil mourir. » Personne n'a ri très longtemps. On tenait quelque chose.</p>
<p>La question qui a suivi ne nous a plus quittés : <strong>si tout devait disparaître dans quelques heures, que choisirait-on de sauver ?</strong> C'est devenu le cœur des Veilleurs d'Asterion.</p>

<figure class="figure">
  <img src="../../assets/img/flexarion-aix-en-provence-sainte-victoire.svg" alt="Silhouette de la montagne Sainte-Victoire devant un soleil rouge" width="800" height="420" loading="lazy">
  <figcaption>La Sainte-Victoire au crépuscule : la première « étoile mourante » du studio.</figcaption>
</figure>

<h2>Une science-fiction qui ne tire pas</h2>
<p>Nous aimons les jeux de science-fiction spectaculaires, mais nous voulions faire autre chose. Dans Les Veilleurs d'Asterion, il n'y a <strong>ni arme ni ennemi</strong>. Vous incarnez Sol, une petite intelligence artificielle de maintenance réveillée après 40 000 ans de veille. Votre seul adversaire, c'est le temps : Asterion, l'étoile autour de laquelle orbite la Couronne, est en train de s'éteindre.</p>
<p>Ce choix a beaucoup simplifié notre production (pas d'IA de combat à équilibrer pour une équipe de quatre) mais il nous a surtout obligés à rendre l'exploration intéressante par elle-même : par la gravité, la lumière, le son.</p>

<h2>Ce qu'on garde de la « hard SF »</h2>
<p>Asterion n'est pas une étoile inventée au hasard. C'est une <strong>géante rouge</strong>, le stade que traversera notre Soleil dans environ cinq milliards d'années : l'étoile a épuisé l'hydrogène de son cœur, ses couches extérieures ont enflé et se refroidissent, d'où cette couleur rouge orangé. Dans le jeu, nous compressons évidemment des millénaires en quelques heures, mais nous tenons à ce que les phénomènes soient crédibles : vents stellaires, éruptions, lumière qui faiblit d'un cycle à l'autre.</p>
<p>Même exigence pour la Couronne : un anneau qui tourne sur lui-même pour créer une gravité artificielle. Théo explique comment il l'a programmé dans <a href="../gravite-tournante-godot/">le devlog #2 sur la gravité tournante</a>.</p>

<h2>Pourquoi un studio indépendant à Aix-en-Provence ?</h2>
<p>Parce que c'est ici que nous nous sommes rencontrés, et parce que la lumière de Provence est un vrai sujet de travail pour un directeur artistique. Cézanne a peint la Sainte-Victoire plus de quatre-vingts fois en cherchant à capter la même montagne sous des lumières différentes : c'est exactement ce que nous essayons de faire avec Asterion. Vous pouvez lire <a href="../../studio/">l'histoire complète du studio Flexarion</a>.</p>

<h2>Et maintenant ?</h2>
<p>Nous publierons un devlog toutes les deux à trois semaines. Au programme des prochains : la gravité tournante, la lumière comme ressource, et la création sonore de la langue des Résonants. Si vous êtes journaliste, créateur ou créatrice de contenu, notre <a href="../../contact/">kit presse est disponible ici</a>.</p>
<p>Merci de nous lire, et à très vite dans la Couronne.</p>
""",
    },
]


def post_card(post, depth, heading="h3"):
    d = date.fromisoformat(post["date"])
    return f"""<a class="card post-card reveal" href="{rel(depth)}devlog/{post['slug']}/">
  <img src="{rel(depth)}assets/img/{post['image']}" alt="{escape(post['image_alt'])}" width="800" height="450" loading="lazy">
  <span class="meta">Devlog #{post['number']} · <time datetime="{post['date']}">{fr_date(d)}</time> · {post['reading']} min</span>
  <{heading}>{escape(post['h1'])}</{heading}>
  <p>{escape(post['excerpt'])}</p>
  <span class="more">Lire l'article →</span>
</a>"""


MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]


def fr_date(d):
    return f"{d.day} {MOIS[d.month - 1]} {d.year}"


# =====================================================================
# PAGES
# =====================================================================

def page_home():
    faq = [
        ("Qu'est-ce que Flexarion ?",
         "Flexarion est un studio de développement de jeux vidéo indépendant, spécialisé dans la science-fiction. Fondé en 2023 à Aix-en-Provence par une équipe de quatre personnes, il développe actuellement son premier jeu, Les Veilleurs d'Asterion."),
        ("Où est basé le studio Flexarion ?",
         "Le studio Flexarion est basé à Aix-en-Provence, dans les Bouches-du-Rhône (13), en Provence-Alpes-Côte d'Azur. L'équipe travaille depuis un atelier partagé du centre-ville."),
        ("Quel est le premier jeu de Flexarion ?",
         "Les Veilleurs d'Asterion est un jeu d'exploration narrative en science-fiction, sans combat. Le joueur incarne Sol, une intelligence artificielle qui doit sauver la mémoire d'une civilisation disparue avant la mort de son étoile."),
        ("Quand sortira Les Veilleurs d'Asterion ?",
         "Une démo gratuite est prévue sur itch.io au printemps 2027, suivie d'un accès anticipé sur PC. Les dates précises seront annoncées sur le devlog et les réseaux sociaux de Flexarion."),
        ("Le studio Flexarion recrute-t-il ?",
         "Pas pour le moment, mais nous sommes toujours ravis d'échanger avec des artistes, des développeurs et des testeurs de la région d'Aix-Marseille. Écrivez-nous depuis la page contact."),
    ]
    faq_html = "".join(
        f"<details><summary>{escape(q)}</summary><div><p>{escape(a)}</p></div></details>" for q, a in faq)
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq],
    }
    website_ld = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": f"{SITE_URL}/#site",
        "url": f"{SITE_URL}/",
        "name": "Flexarion",
        "alternateName": "Flexarion Studio",
        "inLanguage": "fr-FR",
        "publisher": {"@id": ORG_ID},
    }

    body = f"""
<section class="hero">
  <div class="container hero-grid">
    <div>
      <span class="kicker">Studio indépendant · Aix-en-Provence</span>
      <h1><span class="h1-main">Flexarion</span><span class="h1-sub">Studio de jeux vidéo de science-fiction à Aix-en-Provence</span></h1>
      <p class="lead">Nous fabriquons des mondes qui s'éteignent lentement, et des raisons d'y rester. Notre premier jeu, <strong>{GAME}</strong>, vous confie la mémoire d'une civilisation disparue, quelques heures avant que son étoile ne meure.</p>
      <div class="actions">
        <a class="btn btn-primary" href="jeu/">Découvrir {GAME}</a>
        <a class="btn btn-ghost" href="devlog/">Lire le devlog</a>
      </div>
    </div>
    <figure class="hero-art">
      <img src="assets/img/flexarion-asterion-etoile-mourante.svg" alt="Asterion, l'étoile mourante du jeu {GAME}, entourée de l'anneau extraterrestre de la Couronne" width="1200" height="800" fetchpriority="high">
    </figure>
  </div>
</section>

<section class="section section-alt" aria-labelledby="h-studio">
  <div class="container">
    <div class="section-head reveal">
      <span class="kicker">Le studio</span>
      <h2 id="h-studio">Flexarion en trois mots</h2>
      <p>Une petite équipe aixoise, un genre que nous aimons profondément, et l'envie de faire des jeux de science-fiction qui laissent de la place au silence.</p>
    </div>
    <div class="grid grid-3">
      {card("team", "Indépendant", "Quatre personnes, zéro éditeur. Flexarion est autofinancé et garde le contrôle de ses choix créatifs, du premier croquis à la sortie.")}
      {card("orbit", "Science-fiction", "Une SF crédible et contemplative : étoiles mourantes, mégastructures, intelligences artificielles. Moins d'explosions, plus de vertige.")}
      {card("pin", "Made in Aix-en-Provence", "Né face à la Sainte-Victoire, le studio s'inspire de la lumière de Provence et participe à la scène du jeu vidéo d'Aix-Marseille.")}
    </div>
    <p class="reveal" style="margin-top:28px"><a href="studio/">Découvrir l'histoire et l'équipe du studio Flexarion →</a></p>
  </div>
</section>

<section class="section" aria-labelledby="h-jeu">
  <div class="container split">
    <figure class="figure reveal">
      <img src="assets/img/flexarion-la-couronne-anneau-alien.svg" alt="Concept art Flexarion : l'intérieur de la Couronne, un anneau extraterrestre dont le sol remonte vers le ciel" width="800" height="500" loading="lazy">
      <figcaption>Concept art : l'intérieur de la Couronne, éclairé par Asterion.</figcaption>
    </figure>
    <div class="reveal">
      <span class="kicker">Notre jeu phare</span>
      <h2 id="h-jeu">{GAME}</h2>
      <p>En orbite d'Asterion, une géante rouge à l'agonie, flotte <strong>la Couronne</strong> : un anneau de plusieurs kilomètres bâti par une civilisation disparue, les Résonants. Vous êtes <strong>Sol</strong>, une petite IA de maintenance réveillée après 40 000 ans. Votre mémoire est limitée. Le temps aussi.</p>
      <ul class="check-list">
        <li>Exploration narrative de science-fiction, sans combat</li>
        <li>Gravité tournante : marchez sur les murs et au plafond</li>
        <li>Une langue extraterrestre à déchiffrer par le son</li>
        <li>Choisissez ce que vous sauvez : plusieurs fins possibles</li>
      </ul>
      <a class="btn btn-ghost" href="jeu/">Univers, mécaniques et visuels →</a>
    </div>
  </div>
</section>

<section class="section section-alt" aria-labelledby="h-devlog">
  <div class="container">
    <div class="section-head reveal">
      <span class="kicker">Journal de développement</span>
      <h2 id="h-devlog">Les derniers devlogs de Flexarion</h2>
      <p>Nous racontons la fabrication du jeu au fil de l'eau : prototypes, code, direction artistique et doutes compris.</p>
    </div>
    <div class="grid grid-2">{"".join(post_card(p, 0) for p in POSTS[:2])}</div>
  </div>
</section>

<section class="section" aria-label="Manifeste">
  <div class="container reveal">
    <p class="manifesto">« Les étoiles ne meurent pas d'un coup. Elles prennent le temps de nous montrer <em>ce qui compte</em>. Chez Flexarion, nous faisons des jeux pour ces quelques minutes-là. »</p>
    <p class="manifesto-sign">— Le studio Flexarion</p>
  </div>
</section>

<section class="section section-alt" aria-labelledby="h-faq">
  <div class="narrow faq">
    <div class="section-head reveal">
      <span class="kicker">FAQ</span>
      <h2 id="h-faq">Questions fréquentes sur Flexarion</h2>
    </div>
    {faq_html}
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="cta reveal">
      <h2>Journaliste, créateur ou simple curieux ?</h2>
      <p>Le kit presse de Flexarion (logos, visuels, fiche studio) est en libre téléchargement. Pour toute question, l'équipe répond elle-même.</p>
      <div class="actions"><a class="btn btn-primary" href="contact/">Contact & presse</a></div>
    </div>
  </div>
</section>
"""
    return page(
        path="",
        title="Flexarion — Studio de jeux vidéo de science-fiction à Aix-en-Provence",
        description="Flexarion est un studio indépendant de jeux vidéo de science-fiction basé à Aix-en-Provence. Découvrez notre premier jeu, Les Veilleurs d'Asterion, et notre devlog.",
        body=body,
        ld=[ORGANIZATION, website_ld, faq_ld],
    )


def page_studio():
    crumbs = [("Accueil", ""), ("Le studio", "studio/")]
    team_html = "".join(
        f"""<article class="card member reveal"><div class="avatar" style="background:{color}" aria-hidden="true">{ini}</div>
<h3>{escape(name)}</h3><span class="role">{escape(role)}</span><p>{escape(bio)}</p></article>"""
        for ini, name, role, color, bio in TEAM)
    about_ld = {
        "@context": "https://schema.org",
        "@type": "AboutPage",
        "url": url("studio/"),
        "name": "Le studio Flexarion",
        "about": {"@id": ORG_ID},
        "inLanguage": "fr-FR",
    }
    org = dict(ORGANIZATION)
    org["founder"] = [{"@type": "Person", "name": n, "jobTitle": r} for _, n, r, _, _ in TEAM[:3]]
    org["member"] = [{"@type": "Person", "name": n, "jobTitle": r} for _, n, r, _, _ in TEAM]

    body = f"""
<section class="page-hero">
  <div class="container">
    {breadcrumb_html(crumbs, 1)}
    <span class="kicker">Notre histoire</span>
    <h1>Le studio Flexarion : une équipe de jeu vidéo indépendante à Aix-en-Provence</h1>
    <p class="lead">Flexarion, c'est quatre passionnés de science-fiction qui ont décidé de fabriquer, depuis Aix-en-Provence, les jeux qu'ils auraient aimé trouver : lents, beaux, et un peu vertigineux.</p>
  </div>
</section>

<section class="section" aria-labelledby="h-histoire">
  <div class="container split">
    <div class="reveal">
      <h2 id="h-histoire">L'histoire de Flexarion</h2>
      <p>Tout commence sur les bancs du département informatique de l'IUT d'Aix, où Inès, Théo et Yanis passent plus de temps à prototyper des jeux qu'à réviser leurs partiels. Le nom <strong>Flexarion</strong> vient d'un mot inventé pour leur tout premier projet : un vaisseau capable de « plier » (<em>flex</em>) sa coque pour traverser les nébuleuses. Le vaisseau n'a jamais volé, le nom est resté.</p>
      <ol class="timeline">
        <li><span class="year">2021</span>Rencontre des fondateurs et premières game jams à Aix-en-Provence et Marseille.</li>
        <li><span class="year">2023</span>Création officielle du studio Flexarion. Premier prototype de la Couronne réalisé en 48 heures lors d'une game jam.</li>
        <li><span class="year">2024</span>Le studio adopte le moteur libre Godot. Clara Vidal rejoint l'équipe pour la création sonore.</li>
        <li><span class="year">2025</span>Production d'une tranche verticale jouable des Veilleurs d'Asterion, montrée lors de rencontres de développeurs en région Sud.</li>
        <li><span class="year">2026</span>Lancement du devlog public et de la présence de Flexarion sur les réseaux sociaux.</li>
        <li class="future"><span class="year">2027</span>Objectif : démo gratuite puis accès anticipé sur PC.</li>
      </ol>
    </div>
    <figure class="figure reveal">
      <img src="../assets/img/flexarion-aix-en-provence-sainte-victoire.svg" alt="La montagne Sainte-Victoire à Aix-en-Provence au coucher du soleil, source d'inspiration du studio Flexarion" width="800" height="420" loading="lazy">
      <figcaption>La Sainte-Victoire, vue depuis Aix : l'image qui a donné naissance à Asterion.</figcaption>
    </figure>
  </div>
</section>

<section class="section section-alt" aria-labelledby="h-equipe">
  <div class="container">
    <div class="section-head reveal">
      <span class="kicker">L'équipe</span>
      <h2 id="h-equipe">Qui fabrique les jeux Flexarion ?</h2>
      <p>Une équipe volontairement petite, où chacun touche à tout mais garde sa spécialité.</p>
    </div>
    <div class="grid grid-4">{team_html}</div>
  </div>
</section>

<section class="section" aria-labelledby="h-aix">
  <div class="container split reverse">
    <div class="reveal">
      <span class="kicker">Localisation</span>
      <h2 id="h-aix">Pourquoi Aix-en-Provence ?</h2>
      <p>Le studio Flexarion travaille depuis un atelier partagé du centre d'<strong>Aix-en-Provence</strong>, à quelques minutes du cours Mirabeau. Ce n'est pas un hasard :</p>
      <ul class="check-list">
        <li><strong>La lumière.</strong> Cézanne a peint la Sainte-Victoire plus de quatre-vingts fois pour en saisir les variations. Notre direction artistique suit la même obsession, appliquée à une étoile.</li>
        <li><strong>L'écosystème.</strong> Entre Aix et Marseille, la région compte des studios, des écoles et des événements consacrés au jeu vidéo. On y trouve testeurs, conseils et coups de main.</li>
        <li><strong>Le territoire.</strong> Clara enregistre une partie des sons du jeu dans la campagne aixoise : les carrières de Bibémus résonnent étonnamment bien.</li>
      </ul>
      <p><a href="https://www.openstreetmap.org/search?query=Aix-en-Provence" rel="noopener" target="_blank">Voir Aix-en-Provence sur la carte</a></p>
    </div>
    <div class="grid reveal">
      {card("sun", "Nos valeurs", "Des jeux sans violence gratuite, accessibles (options de confort, sous-titres complets), et une communication honnête sur l'avancement du développement.")}
      {card("wave", "Notre façon de travailler", "Prototyper vite, tester souvent avec de vrais joueurs, et documenter publiquement nos choix dans le devlog.")}
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="cta reveal">
      <h2>Envie de voir ce que l'on prépare ?</h2>
      <p>Découvrez l'univers, les mécaniques et les premiers visuels de notre jeu de science-fiction.</p>
      <div class="actions"><a class="btn btn-primary" href="../jeu/">{GAME}</a><a class="btn btn-ghost" href="../devlog/">Le devlog</a></div>
    </div>
  </div>
</section>
"""
    return page(
        path="studio/",
        title="Le studio Flexarion — Histoire et équipe, jeu vidéo à Aix-en-Provence",
        description="Découvrez Flexarion : l'histoire du studio de jeux vidéo indépendant fondé en 2023 à Aix-en-Provence, son équipe de quatre passionnés de science-fiction et ses valeurs.",
        body=body,
        ld=[org, about_ld, breadcrumb_ld(crumbs)],
    )


def page_game():
    crumbs = [("Accueil", ""), (GAME, "jeu/")]
    game_ld = {
        "@context": "https://schema.org",
        "@type": "VideoGame",
        "name": GAME,
        "url": url("jeu/"),
        "image": url("assets/img/flexarion-asterion-etoile-mourante.svg"),
        "description": "Jeu d'exploration narrative de science-fiction sans combat : incarnez Sol, une IA veilleuse, et sauvez la mémoire d'une civilisation disparue avant la mort de l'étoile Asterion.",
        "genre": ["Science-fiction", "Exploration", "Aventure narrative"],
        "gamePlatform": ["PC", "Windows", "Linux", "Steam Deck"],
        "playMode": "SinglePlayer",
        "inLanguage": ["fr", "en"],
        "author": {"@id": ORG_ID},
        "publisher": {"@id": ORG_ID},
        "creator": {"@id": ORG_ID},
        "gameLocation": "La Couronne, en orbite de l'étoile Asterion",
        "characterAttribute": "Sol, intelligence artificielle de maintenance",
    }
    shots = [
        ("flexarion-asterion-etoile-mourante.svg", 1200, 800, "Asterion, géante rouge en fin de vie, et la Couronne en orbite", "Asterion et la Couronne : le décor du jeu."),
        ("flexarion-la-couronne-anneau-alien.svg", 800, 500, "Intérieur de la Couronne : le sol de l'anneau remonte jusqu'au ciel", "L'intérieur de l'anneau : ici, l'horizon monte."),
        ("flexarion-archives-resonantes-glyphes.svg", 800, 500, "Mur de glyphes extraterrestres des Résonants qui s'illuminent au son", "Les Archives résonantes : une langue qui se lit à l'oreille."),
        ("flexarion-sol-la-veilleuse-ia.svg", 800, 500, "Sol, le drone-lanterne incarné par le joueur, dans un couloir sombre", "Sol, la veilleuse que vous incarnez."),
    ]
    gallery = "".join(
        f'<figure class="figure reveal"><img src="../assets/img/{f}" alt="{escape(alt)}" width="{w}" height="{h}" loading="lazy"><figcaption>{escape(cap)}</figcaption></figure>'
        for f, w, h, alt, cap in shots)

    body = f"""
<section class="page-hero">
  <div class="container">
    {breadcrumb_html(crumbs, 1)}
    <span class="kicker">Le jeu phare de Flexarion</span>
    <h1>{GAME} : un jeu de science-fiction contemplatif</h1>
    <p class="lead">Une étoile s'éteint. Une civilisation a disparu. Il ne reste qu'une petite intelligence artificielle, quelques heures, et une mémoire bien trop petite pour tout sauver.</p>
    <div class="actions">
      <a class="btn btn-primary" href="../devlog/">Suivre le développement</a>
      <a class="btn btn-ghost" href="#fiche">Fiche du jeu</a>
    </div>
  </div>
</section>

<section class="section" aria-labelledby="h-univers">
  <div class="container split">
    <div class="reveal">
      <span class="kicker">Univers</span>
      <h2 id="h-univers">Asterion, la Couronne et les Résonants</h2>
      <p><strong>Asterion</strong> est une géante rouge arrivée au bout de sa vie. Autour d'elle tourne <strong>la Couronne</strong>, un anneau de deux kilomètres de diamètre construit par les <strong>Résonants</strong>, un peuple qui ne communiquait que par le son. Ils sont partis, ou ont disparu, depuis 40 000 ans.</p>
      <p>Vous êtes <strong>Sol</strong>, l'une des milliers de « veilleuses » chargées d'entretenir l'anneau. Toutes les autres se sont éteintes. Votre réveil coïncide avec les dernières heures d'Asterion : avant l'effondrement, vous pouvez transmettre <strong>une seule archive</strong> vers les étoiles. Qu'est-ce qui mérite de survivre à une civilisation ?</p>
      <p>Le ton du jeu est volontairement calme et poétique : une science-fiction de l'émerveillement plus que de la guerre, dans la lignée des récits d'exploration.</p>
    </div>
    <figure class="figure reveal">
      <img src="../assets/img/flexarion-asterion-etoile-mourante.svg" alt="Illustration de l'étoile Asterion et de la Couronne, décor des Veilleurs d'Asterion" width="1200" height="800" loading="lazy">
      <figcaption>Asterion vue depuis l'espace, la Couronne en premier plan.</figcaption>
    </figure>
  </div>
</section>

<section class="section section-alt" aria-labelledby="h-meca">
  <div class="container">
    <div class="section-head reveal">
      <span class="kicker">Mécaniques de jeu</span>
      <h2 id="h-meca">Comment on joue aux Veilleurs d'Asterion</h2>
      <p>Pas d'arme, pas d'ennemi : chaque mécanique sert l'exploration et le choix final.</p>
    </div>
    <div class="grid grid-4">
      {card("orbit", "Gravité tournante", "La Couronne tourne pour créer sa pesanteur. Marchez sur les parois, grimpez vers le moyeu où vous devenez plus léger, et « tombez vers le haut » pour atteindre des salles oubliées.")}
      {card("sun", "La lumière comme ressource", "Sol se recharge à la lumière d'Asterion. Chaque rotation de l'anneau déplace les zones d'ombre : il faut planifier ses trajets au rythme de l'étoile.")}
      {card("wave", "Archives résonantes", "La langue des Résonants se lit à l'oreille. Associez sons et glyphes pour reconstruire leur vocabulaire et débloquer leurs souvenirs.")}
      {card("memory", "Le dernier transfert", "Votre mémoire est limitée. Chaque archive gardée en efface une autre. Vos choix déterminent ce que l'univers retiendra des Résonants, et la fin du jeu.")}
    </div>
  </div>
</section>

<section class="section" aria-labelledby="h-visuels">
  <div class="container">
    <div class="section-head reveal">
      <span class="kicker">Visuels</span>
      <h2 id="h-visuels">Concept arts du jeu</h2>
      <p>Premières recherches graphiques de Yanis Belkacem. La palette oppose l'orange mourant d'Asterion au cyan froid de la technologie des Résonants.</p>
    </div>
    <div class="grid grid-2">{gallery}</div>
  </div>
</section>

<section class="section section-alt" id="fiche" aria-labelledby="h-fiche">
  <div class="container split">
    <div class="reveal">
      <span class="kicker">Fiche technique</span>
      <h2 id="h-fiche">{GAME} en bref</h2>
      <table class="facts">
        <tr><th scope="row">Studio</th><td>Flexarion (Aix-en-Provence)</td></tr>
        <tr><th scope="row">Genre</th><td>Exploration narrative, science-fiction</td></tr>
        <tr><th scope="row">Mode</th><td>Solo, sans combat</td></tr>
        <tr><th scope="row">Plateformes</th><td>PC (Windows, Linux), compatible Steam Deck visé</td></tr>
        <tr><th scope="row">Moteur</th><td>Godot 4</td></tr>
        <tr><th scope="row">Durée de vie</th><td>6 à 8 heures, plusieurs fins</td></tr>
        <tr><th scope="row">Langues</th><td>Français, anglais (textes et sous-titres)</td></tr>
        <tr><th scope="row">Statut</th><td>En développement</td></tr>
      </table>
    </div>
    <div class="reveal">
      <h3>Modèle économique et feuille de route</h3>
      <p>{GAME} sera un <strong>jeu premium</strong>, sans microtransaction ni publicité, vendu à un prix envisagé autour de 18 €.</p>
      <ol class="timeline">
        <li><span class="year">Printemps 2027</span>Démo gratuite sur itch.io (le premier tiers de la Couronne).</li>
        <li class="future"><span class="year">Fin 2027</span>Accès anticipé sur PC, avec mises à jour régulières guidées par la communauté.</li>
        <li class="future"><span class="year">2028</span>Version 1.0 et toutes les fins.</li>
      </ol>
      <p>Pour ne rien manquer, suivez <a href="../devlog/">le devlog de Flexarion</a>.</p>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="cta reveal">
      <h2>Vous voulez en parler ?</h2>
      <p>Presse, créateurs de contenu, festivals : demandez une version de test ou une interview à l'équipe Flexarion.</p>
      <div class="actions"><a class="btn btn-primary" href="../contact/">Contacter le studio</a></div>
    </div>
  </div>
</section>
"""
    return page(
        path="jeu/",
        title=f"{GAME} — Le jeu de science-fiction du studio Flexarion",
        description=f"{GAME}, premier jeu du studio Flexarion : une exploration de science-fiction sans combat autour d'une étoile mourante. Univers, mécaniques, visuels.",
        body=body,
        ld=[game_ld, breadcrumb_ld(crumbs)],
    )


def page_devlog_index():
    crumbs = [("Accueil", ""), ("Devlog", "devlog/")]
    blog_ld = {
        "@context": "https://schema.org",
        "@type": "Blog",
        "name": "Devlog Flexarion",
        "url": url("devlog/"),
        "inLanguage": "fr-FR",
        "publisher": {"@id": ORG_ID},
        "blogPost": [{"@type": "BlogPosting", "headline": p["title"],
                      "url": url(f"devlog/{p['slug']}/"), "datePublished": p["date"]} for p in POSTS],
    }
    body = f"""
<section class="page-hero">
  <div class="container">
    {breadcrumb_html(crumbs, 1)}
    <span class="kicker">Journal de développement</span>
    <h1>Le devlog de Flexarion</h1>
    <p class="lead">Les coulisses de la création des Veilleurs d'Asterion, racontées par l'équipe du studio : game design, programmation, direction artistique et son.</p>
  </div>
</section>
<section class="section" style="padding-top:12px" aria-label="Articles">
  <div class="container">
    <div class="grid grid-2">{"".join(post_card(p, 1, "h2") for p in POSTS)}</div>
  </div>
</section>
<section class="section">
  <div class="container">
    <div class="cta reveal">
      <h2>Ne ratez pas le prochain devlog</h2>
      <p>Abonnez-vous au flux RSS ou suivez Flexarion sur les réseaux sociaux.</p>
      <div class="actions"><a class="btn btn-primary" href="rss.xml">Flux RSS</a><a class="btn btn-ghost" href="../contact/">Nos réseaux</a></div>
    </div>
  </div>
</section>
"""
    return page(
        path="devlog/",
        title="Devlog Flexarion — Journal de développement des Veilleurs d'Asterion",
        description="Le devlog du studio Flexarion : coulisses du développement des Veilleurs d'Asterion, prototypes Godot, direction artistique et création sonore.",
        body=body,
        ld=[blog_ld, breadcrumb_ld(crumbs)],
    )


def page_post(post, idx):
    crumbs = [("Accueil", ""), ("Devlog", "devlog/"), (f"Devlog #{post['number']}", f"devlog/{post['slug']}/")]
    path = f"devlog/{post['slug']}/"
    d = date.fromisoformat(post["date"])
    article_ld = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": post["title"],
        "description": post["description"],
        "image": url(f"assets/img/{post['image']}"),
        "datePublished": post["date"],
        "dateModified": post.get("updated", post["date"]),
        "inLanguage": "fr-FR",
        "author": {"@type": "Person", "name": post["author"], "worksFor": {"@id": ORG_ID}},
        "publisher": {"@id": ORG_ID},
        "mainEntityOfPage": url(path),
        "about": {"@type": "VideoGame", "name": GAME, "url": url("jeu/")},
        "keywords": ", ".join(["Flexarion", GAME] + post["tags"]),
    }
    newer = POSTS[idx - 1] if idx > 0 else None
    older = POSTS[idx + 1] if idx + 1 < len(POSTS) else None
    nav = ""
    if older or newer:
        nav = '<nav class="post-nav" aria-label="Autres articles">'
        nav += (f'<a class="card post-card" href="../{older["slug"]}/"><span class="meta">← Article précédent</span><strong>{escape(older["title"])}</strong></a>' if older else "<span></span>")
        nav += (f'<a class="card post-card" href="../{newer["slug"]}/"><span class="meta">Article suivant →</span><strong>{escape(newer["title"])}</strong></a>' if newer else "")
        nav += "</nav>"
    tags = " ".join(f'<span class="tag">{escape(t)}</span>' for t in post["tags"])

    body = f"""
<article class="section" style="padding-top:clamp(32px,5vw,56px)">
  <div class="narrow">
    {breadcrumb_html(crumbs, 2)}
    <h1 style="font-size:clamp(1.9rem,4.2vw,2.8rem)">{escape(post['h1'])}</h1>
    <div class="article-meta">
      <span>Par <strong>{escape(post['author'])}</strong>, studio Flexarion</span>
      <span>Publié le <time datetime="{post['date']}">{fr_date(d)}</time></span>
      <span>{post['reading']} min de lecture</span>
    </div>
    <figure class="figure" style="margin-bottom:32px">
      <img src="../../assets/img/{post['image']}" alt="{escape(post['image_alt'])}" width="1200" height="700" fetchpriority="high">
    </figure>
    <div class="prose">{post['body']}</div>
    <p style="margin-top:28px">{tags}</p>
    <div class="author-box card">
      <div class="avatar" style="background:{post['author_color']}" aria-hidden="true">{post['author_initials']}</div>
      <div><strong>{escape(post['author'])}</strong><br><span style="color:var(--muted)">Membre de l'équipe <a href="../../studio/">Flexarion</a>, studio de jeux vidéo indépendant à Aix-en-Provence.</span></div>
    </div>
    {nav}
    <p style="margin-top:32px"><a href="../">← Tous les devlogs de Flexarion</a> · <a href="../../jeu/">Découvrir {GAME}</a></p>
  </div>
</article>
"""
    return page(
        path=path,
        title=post["title"] + " | Flexarion",
        description=post["description"],
        body=body,
        og_type="article",
        ld=[article_ld, breadcrumb_ld(crumbs)],
        extra_head=f'<meta property="article:published_time" content="{post["date"]}">\n',
    )


def page_contact():
    crumbs = [("Accueil", ""), ("Contact & presse", "contact/")]
    socials = socials_active()
    if socials:
        socials_html = '<ul class="socials">' + "".join(
            f'<li><a href="{escape(u)}" rel="me noopener" target="_blank">{escape(n)}</a></li>' for n, u in socials) + "</ul>"
    else:
        socials_html = "<p>Nos comptes officiels arrivent très bientôt. En attendant, le devlog reste le meilleur moyen de suivre le studio.</p>"
    contact_ld = {
        "@context": "https://schema.org",
        "@type": "ContactPage",
        "url": url("contact/"),
        "name": "Contacter le studio Flexarion",
        "about": {"@id": ORG_ID},
        "mainEntity": {
            "@type": "Organization", "@id": ORG_ID, "name": "Flexarion",
            "contactPoint": [{"@type": "ContactPoint", "contactType": "press", "email": EMAIL, "availableLanguage": ["French", "English"]}],
        },
    }
    body = f"""
<section class="page-hero">
  <div class="container">
    {breadcrumb_html(crumbs, 1)}
    <span class="kicker">Contact & presse</span>
    <h1>Contacter le studio Flexarion</h1>
    <p class="lead">Presse, créateurs de contenu, festivals, partenaires ou joueurs : l'équipe de Flexarion lit et répond à tous les messages, en français ou en anglais.</p>
  </div>
</section>

<section class="section" style="padding-top:12px">
  <div class="container grid grid-2">
    <div class="card reveal">
      <h2 style="font-size:1.5rem">Écrire au studio</h2>
      <p>Pour toute demande (interview, clé de test, collaboration, candidature spontanée) :</p>
      <p class="contact-mail"><a href="mailto:{EMAIL}">{EMAIL}</a></p>
      <p style="color:var(--muted)">Réponse sous 72 heures ouvrées. Studio basé à Aix-en-Provence (13100), France. Rencontres sur rendez-vous uniquement.</p>
    </div>
    <div class="card reveal">
      <h2 style="font-size:1.5rem">Suivre Flexarion</h2>
      {socials_html}
      <p style="margin-top:16px"><a href="../devlog/rss.xml">S'abonner au flux RSS du devlog</a></p>
    </div>
  </div>
</section>

<section class="section section-alt" aria-labelledby="h-presse">
  <div class="container">
    <div class="section-head reveal">
      <span class="kicker">Kit presse</span>
      <h2 id="h-presse">Kit presse Flexarion</h2>
      <p>Tous les éléments ci-dessous sont libres d'utilisation pour parler du studio et de ses jeux.</p>
    </div>
    <div class="split" style="align-items:start">
      <div class="reveal">
        <h3>Fiche studio</h3>
        <table class="facts">
          <tr><th scope="row">Nom</th><td>Flexarion</td></tr>
          <tr><th scope="row">Activité</th><td>Studio de développement de jeux vidéo indépendant</td></tr>
          <tr><th scope="row">Spécialité</th><td>Science-fiction</td></tr>
          <tr><th scope="row">Fondation</th><td>2023</td></tr>
          <tr><th scope="row">Localisation</th><td>Aix-en-Provence, France</td></tr>
          <tr><th scope="row">Équipe</th><td>4 personnes</td></tr>
          <tr><th scope="row">Jeu en cours</th><td><a href="../jeu/">{GAME}</a> (PC)</td></tr>
          <tr><th scope="row">Contact presse</th><td><a href="mailto:{EMAIL}">{EMAIL}</a></td></tr>
        </table>
        <h3 style="margin-top:32px">Présentation courte</h3>
        <p>Flexarion est un studio de jeux vidéo indépendant basé à Aix-en-Provence, spécialisé dans la science-fiction contemplative. Son premier jeu, {GAME}, est une aventure d'exploration sans combat autour d'une étoile mourante.</p>
        <h3>Présentation longue</h3>
        <p>Fondé en 2023 par trois anciens étudiants en informatique d'Aix-en-Provence, rejoints en 2024 par une compositrice, Flexarion développe des jeux de science-fiction où l'émerveillement remplace l'affrontement. {GAME}, réalisé avec le moteur libre Godot, place le joueur dans la peau de Sol, une IA de maintenance réveillée sur un anneau extraterrestre quelques heures avant la mort de son étoile. Le jeu explore une question simple : que choisit-on de sauver quand on ne peut pas tout garder ?</p>
      </div>
      <div class="reveal">
        <h3>Logos et visuels</h3>
        <ul class="download-list">
          <li><span>Logo Flexarion (SVG, horizontal)</span><a href="../assets/img/flexarion-logo.svg" download>Télécharger</a></li>
          <li><span>Logo Flexarion (PNG 512 px)</span><a href="../assets/img/flexarion-logo-512.png" download>Télécharger</a></li>
          <li><span>Symbole seul (SVG)</span><a href="../assets/img/flexarion-logo-mark.svg" download>Télécharger</a></li>
          <li><span>Visuel clé (PNG 1200 × 630)</span><a href="../assets/img/og-image.png" download>Télécharger</a></li>
          <li><span>Concept art : Asterion</span><a href="../assets/img/flexarion-asterion-etoile-mourante.svg" download>Télécharger</a></li>
          <li><span>Concept art : la Couronne</span><a href="../assets/img/flexarion-la-couronne-anneau-alien.svg" download>Télécharger</a></li>
          <li><span>Concept art : Archives résonantes</span><a href="../assets/img/flexarion-archives-resonantes-glyphes.svg" download>Télécharger</a></li>
          <li><span>Concept art : Sol</span><a href="../assets/img/flexarion-sol-la-veilleuse-ia.svg" download>Télécharger</a></li>
        </ul>
        <figure class="figure" style="margin-top:24px">
          <img src="../assets/img/flexarion-logo-512.png" alt="Logo du studio Flexarion : une étoile orange entourée d'un anneau cyan" width="512" height="512" loading="lazy" style="max-width:240px">
        </figure>
      </div>
    </div>
  </div>
</section>
"""
    return page(
        path="contact/",
        title="Contact & kit presse — Flexarion, studio de jeux vidéo à Aix-en-Provence",
        description="Contactez Flexarion, studio de jeux vidéo de science-fiction à Aix-en-Provence. Kit presse : fiche studio, logos et visuels des Veilleurs d'Asterion à télécharger.",
        body=body,
        ld=[contact_ld, breadcrumb_ld(crumbs)],
    )


def page_legal():
    crumbs = [("Accueil", ""), ("Mentions légales", "mentions-legales/")]
    body = f"""
<section class="section" style="padding-top:clamp(32px,5vw,56px)">
  <div class="narrow prose">
    {breadcrumb_html(crumbs, 1)}
    <h1 style="font-size:clamp(1.9rem,4vw,2.6rem)">Mentions légales</h1>
    <h2>Éditeur du site</h2>
    <p>Ce site présente Flexarion, studio de jeux vidéo fictif créé dans le cadre d'un projet pédagogique du BUT Informatique (IUT d'Aix-Marseille, Aix-Marseille Université) consacré à la communication et au webmarketing. Les personnes, le studio et le jeu présentés sont des créations du groupe d'étudiants.</p>
    <p>Contact : <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    <h2>Hébergement</h2>
    <p>GitHub Pages — GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis.</p>
    <h2>Données personnelles et cookies</h2>
    <p>Ce site ne dépose aucun cookie de suivi et ne collecte aucune donnée personnelle. Les polices d'écriture sont chargées depuis Google Fonts.</p>
    <h2>Propriété intellectuelle</h2>
    <p>Les textes et illustrations de ce site ont été produits par le groupe, avec l'aide d'outils d'intelligence artificielle documentés dans le journal d'usage du projet. Les éléments du kit presse peuvent être librement réutilisés pour parler de Flexarion.</p>
  </div>
</section>
"""
    return page(
        path="mentions-legales/",
        title="Mentions légales | Flexarion",
        description="Mentions légales du site de Flexarion, studio de jeux vidéo de science-fiction à Aix-en-Provence.",
        body=body,
        ld=[breadcrumb_ld(crumbs)],
    )


def page_404():
    body = f"""
<section class="section">
  <div class="narrow" style="text-align:center">
    <span class="kicker">Erreur 404</span>
    <h1>Cette page s'est perdue en orbite</h1>
    <p class="lead" style="margin-inline:auto">Même Sol ne la retrouve pas dans les archives de la Couronne. Elle a peut-être été déplacée.</p>
    <div class="actions" style="justify-content:center">
      <a class="btn btn-primary" href="{SITE_URL}/">Retour à l'accueil de Flexarion</a>
      <a class="btn btn-ghost" href="{SITE_URL}/devlog/">Lire le devlog</a>
    </div>
  </div>
</section>
"""
    return page(path="404.html", title="Page introuvable | Flexarion",
                description="Cette page du site Flexarion n'existe pas ou a été déplacée.",
                body=body, noindex=True, absolute=True)


# =====================================================================
# Fichiers techniques SEO
# =====================================================================

def sitemap(paths):
    entries = []
    for p, prio, lastmod in paths:
        entries.append(f"  <url><loc>{url(p)}</loc><lastmod>{lastmod}</lastmod><priority>{prio}</priority></url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(entries) + "\n</urlset>\n")


def rss():
    from email.utils import format_datetime
    from datetime import datetime, timezone
    items = []
    for p in POSTS:
        dt = datetime.fromisoformat(p["date"]).replace(hour=9, tzinfo=timezone.utc)
        link = url(f"devlog/{p['slug']}/")
        items.append(f"""  <item>
    <title>{escape(p['title'])}</title>
    <link>{link}</link>
    <guid>{link}</guid>
    <pubDate>{format_datetime(dt)}</pubDate>
    <description>{escape(p['excerpt'])}</description>
  </item>""")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
<channel>
  <title>Devlog Flexarion</title>
  <link>{url('devlog/')}</link>
  <description>Journal de développement de Flexarion, studio de jeux vidéo de science-fiction à Aix-en-Provence.</description>
  <language>fr-FR</language>
{chr(10).join(items)}
</channel>
</rss>
"""


def write(path, content):
    target = OUT / path
    if path.endswith("/") or path == "":
        target = target / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def main():
    OUT.mkdir(exist_ok=True)
    # Ressources statiques
    if (OUT / "assets").exists():
        shutil.rmtree(OUT / "assets")
    shutil.copytree(STATIC, OUT / "assets")
    shutil.copy(STATIC / "img" / "favicon-48.png", OUT / "favicon.ico")  # navigateurs qui demandent /favicon.ico
    (OUT / ".nojekyll").write_text("")

    write("", page_home())
    write("studio/", page_studio())
    write("jeu/", page_game())
    write("devlog/", page_devlog_index())
    for i, post in enumerate(POSTS):
        write(f"devlog/{post['slug']}/", page_post(post, i))
    write("contact/", page_contact())
    write("mentions-legales/", page_legal())
    write("404.html", page_404())
    write("devlog/rss.xml", rss())

    newest = max(p["date"] for p in POSTS)
    write("sitemap.xml", sitemap(
        [("", "1.0", TODAY), ("studio/", "0.8", TODAY), ("jeu/", "0.9", TODAY),
         ("devlog/", "0.8", newest), ("contact/", "0.6", TODAY)]
        + [(f"devlog/{p['slug']}/", "0.7", p.get("updated", p["date"])) for p in POSTS]
        + [("mentions-legales/", "0.2", TODAY)]))
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {url('sitemap.xml')}\n")

    if "VOTRE-PSEUDO" in SITE_URL:
        print("⚠  Pensez à renseigner SITE_URL en haut de build.py avant de publier.")
    print(f"Site généré dans {OUT}")


if __name__ == "__main__":
    main()
