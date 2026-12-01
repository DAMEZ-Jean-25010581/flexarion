> **Ancienne version.** Le site officiel de Flexarion, studio de jeux vidéo indépendant à Aix-en-Provence, est désormais sur **[studio-flexarion.github.io](https://studio-flexarion.github.io/)** (jeu : *Ronin of the Black Sun*).

# Flexarion — site du concours SEO

Site du studio **Flexarion** (studio de jeux vidéo SF indépendant, Aix-en-Provence) et de son jeu phare **Les Veilleurs d'Asterion**.

## Contenu du dossier

| Élément | Rôle |
|---|---|
| `build.py` | Générateur : **tout le texte du site est ici**. On modifie, puis on relance `python3 build.py`. |
| `static/` | CSS, JS, logos et illustrations (SVG + PNG). |
| `docs/` | Site généré, prêt à publier. Ne pas modifier à la main. |
| `JOURNAL_IA.md` | Journal d'usage de l'IA (livrable obligatoire, à continuer). |

Pages produites (conformes au brief §3.1) :

- `/` : accueil (présentation et positionnement, FAQ)
- `/studio/` : histoire, équipe, localisation à Aix-en-Provence
- `/jeu/` : univers, mécaniques, visuels, fiche technique, modèle économique
- `/devlog/` : blog, avec 2 articles déjà écrits
- `/contact/` : contact et kit presse (logos et visuels à télécharger)
- en plus : mentions légales, page 404, `sitemap.xml`, `robots.txt`, flux RSS

## 1. À faire AVANT de publier (5 min)

Ouvrir `build.py` et modifier le bloc **CONFIGURATION** en haut du fichier :

1. `SITE_URL` : l'adresse finale du site (voir étape 2).
2. `EMAIL` : la vraie adresse du groupe (crée par exemple une adresse Gmail dédiée au studio).
3. `TEAM` : les noms. Tu peux garder l'équipe fictive (le brief l'autorise) ou mettre les vrais membres du groupe.
4. Relancer la génération :

```bash
python3 build.py
```

## 2. Publier sur GitHub Pages (gratuit, indexation rapide)

**Astuce SEO importante** : le mot-clé dans l'adresse aide beaucoup. Crée un compte ou une organisation GitHub nommée `flexarion` ou, si ce nom est pris, `flexarion-studio`, puis un dépôt nommé exactement `<nom>.github.io`. Le site sera alors servi à la racine : `https://flexarion-studio.github.io`. Ça donne une meilleure URL, et le `robots.txt` y est lu par Google (ce n'est pas le cas dans un sous-dossier).

1. Sur GitHub, crée le dépôt public `<nom>.github.io`.
2. Mets `SITE_URL = "https://<nom>.github.io"` dans `build.py`, puis lance `python3 build.py`.
3. Pousse le dossier :

```bash
git init && git add . && git commit -m "Site Flexarion" && git branch -M main
```

```bash
git remote add origin https://github.com/<nom>/<nom>.github.io.git && git push -u origin main
```

4. Sur GitHub, va dans **Settings → Pages → Source : Deploy from a branch → `main` / dossier `/docs`**, puis clique sur Save.
5. Attends 1 à 2 minutes, puis vérifie que le site s'ouvre.

## 3. Faire indexer le site par Google (le jour même !)

1. Ouvre [Google Search Console](https://search.google.com/search-console) → Ajouter une propriété → **Préfixe de l'URL** → colle l'URL du site.
2. Choisis la validation par **fichier HTML** : télécharge le fichier `googleXXXX.html` et dépose-le dans `docs/`. La génération ne l'efface pas. Pousse ensuite sur GitHub, puis clique sur Valider.
3. Dans **Sitemaps**, soumets `sitemap.xml`.
4. Dans **Inspection d'URL**, colle l'URL de chaque page et clique sur **Demander l'indexation** : accueil, studio, jeu, devlog, puis les 2 articles.
5. Fais la même chose dans [Bing Webmaster Tools](https://www.bing.com/webmasters), qui peut importer la configuration depuis Search Console.

## 4. Ajouter un devlog

Dans `build.py`, copie un bloc de la liste `POSTS` et place-le **en tête de liste**. Change ensuite `slug`, `number`, `date`, les titres et le `body`. Relance `python3 build.py` et pousse sur GitHub. Le sitemap, le flux RSS, l'accueil et la navigation se mettent à jour tout seuls. Pense ensuite à demander l'indexation de la nouvelle URL dans Search Console.

> Les 2 articles fournis sont datés du jour de génération. Le brief demande le 2e devlog au TD3 : tu peux publier les deux tout de suite (plus de contenu indexé plus tôt, c'est mieux), puis écrire un 3e article au TD3.

## 5. Ce qui est déjà fait pour le SEO

- Mot-clé « Flexarion » placé dans chaque `<title>`, `<h1>`, meta description, URL d'image et texte alternatif, de façon naturelle (sans bourrage, conformément au brief §3.4).
- Données structurées schema.org : `Organization` (avec adresse à Aix-en-Provence), `WebSite`, `FAQPage`, `VideoGame`, `Blog`/`BlogPosting`, `BreadcrumbList`, `ContactPage`.
- Balises Open Graph et Twitter, avec une image de partage 1200×630.
- Architecture en silo : accueil → studio / jeu / devlog → articles. Les articles renvoient vers la page du jeu et vers le studio, et un fil d'Ariane est présent sur chaque page.
- `sitemap.xml`, `robots.txt`, URL canoniques, page 404 en `noindex`, flux RSS.
- Site statique léger, responsive et accessible (contrastes, lien d'évitement, textes alternatifs, `prefers-reduced-motion`).

## 6. Après la publication : netlinking et réseaux sociaux (autorisés)

Chaque profil créé au nom de « Flexarion » qui pointe vers le site est un backlink et un signal de marque. Renseigne leurs URL dans `SOCIALS` (`build.py`) : elles s'afficheront sur le site et dans le `sameAs` du schema, ce qui aide Google à relier les profils au site.

- **Réseaux** : Instagram ou TikTok (visuels et coulisses), X ou Bluesky (devlogs), YouTube (une courte vidéo du « jeu » montée avec les concept arts), LinkedIn (page entreprise).
- **Profils jeu vidéo** : itch.io (page studio et page du jeu), IndieDB, Game Jolt, un serveur Discord.
- **Contenu** : publier chaque devlog en version courte sur Reddit (r/IndieDev, r/godot) avec un lien, ou sur Medium ou dev.to (article tech Godot), en précisant que l'article original est sur le site.
- Écrire chaque bio sous la forme : « Flexarion — studio de jeux vidéo SF indépendant à Aix-en-Provence » + le lien du site.
- ⚠️ Règles du brief : pas de liens entre les sites des différents groupes, pas de fermes de liens, pas de contenu dupliqué.

## 7. Le journal d'IA

`JOURNAL_IA.md` liste ce qui a été fait avec l'IA pour créer ce site. Complète-le à chaque nouvel usage. La **synthèse réflexive finale** doit, elle, être écrite **sans IA** (brief §6) : je ne l'ai donc pas rédigée.
