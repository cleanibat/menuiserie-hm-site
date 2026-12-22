# Menuiserie HM : refonte sur menuiserie-hm.be (V1)

Client de Julien Favreau (Système Devis). Gérant : Hugo Michel. Dossier client : `../menuiserie-hm/README.md`.
Site statique (HTML/CSS/JS, sans CMS) généré par `build.py` à partir de `src/data.py`. Remplace menuiserie-hm.com (CMS Vistalid, impossible d'y ajouter des pages).

- Aperçu (non indexé, envoi du formulaire simulé) : https://cleanibat.github.io/menuiserie-hm-site/
- Production : `python3 build.py` → `dist/` (`.htaccess` et `contact.php` inclus), envoyé sur l'hébergement OVH par `.github/workflows/deploy-ovh.yml` dès que les secrets FTP existent
- Aperçu : `python3 build.py --preview` → `docs/` (servi par GitHub Pages)
- Images : `python3 tools/images.py` (WebP depuis `sources/`) · Carte : `python3 tools/carte.py` (communes belges 2019)

## Arborescence
| Page | Adresse | Rôle |
|---|---|---|
| Accueil | `/` | SEO, mobilier en tête |
| Mobilier sur mesure | `/mobilier-sur-mesure/` | SEO, service n°1 (dressings, cuisines, bibliothèques, TV, salles de bain) |
| Menuiserie intérieure | `/menuiserie-interieure/` | SEO : portes, parquets, habillages ; parachèvement en bref (Hugo veut le réduire), extérieur en une ligne |
| Professionnels | `/professionnels/` | Architectes nommés en premier, puis entreprises générales, horeca, collectivités ; formulaire pro avec plans joints |
| Réalisations | `/realisations/` | 7 projets + 2 avant/après |
| Contact | `/contact/` | |
| 3 landing pages Google Ads | `/devis/meuble-sur-mesure/`, `/devis/dressing-sur-mesure/`, `/devis/menuiserie-interieure/` | Sans menu, formulaire en haut, noindex |
| Mentions légales, Confidentialité, Merci, 404 | | |

Redirections prévues dans `.htaccess` pour les anciennes adresses du .com (`/fr/page/...`), utiles si le .com est un jour pointé ici.
Jamais d'escaliers (pose seulement sur demande) ni de fenêtres / châssis : demandé par Hugo à l'appel du 17/12.

## Design (4e version, 19/12/2026)
Aymeric a rejeté le fond noir, le fond crème à petits titres, puis la version blanche à photo rognée (« horrible »). Version actuelle faite avec Taste Skill 2.6 (github.com/Leonxlnx/taste-skill, licence MIT, installé sous `~/.claude/skills/design-taste-frontend`).
- Couleur : l'orange du logo, en grands aplats. C'est presque celui du mur peint du bureau photographié chez un client.
- Retour du 19/12 : « du mieux mais pas assez adapté à une boîte locale ». L'accueil est donc celui d'un artisan du coin : photo de la cuisine contre le mur en pierre (Aymeric a refusé la vidéo puis la photo du menuisier à l'atelier), H1 avec les communes, téléphone au format belge partout, note et avis Google, cartes de services, communes en liste, coordonnées et horaires à côté du formulaire.
- Avis : fiche Google « Menuiserie HM », 5/5 (relevé du 19/12/2026, `AVIS` dans `src/data.py`). Le nombre d'avis n'est jamais affiché tant qu'il est faible (demande d'Aymeric).
- « Ouvrez les portes » (bibliothèque fermée puis ouverte, calée par `tools/recaler.py`) est sur Mobilier, Réalisations et les pages Ads.
- Règles : photos entières (jamais un bandeau rogné sous le titre), tailles variées, pas de petits titres au-dessus des titres, pas d'icônes décoratives, pas de numéros. Police Familjen Grotesk (OFL).

## Conversion et suivi
- Formulaire en 4 étapes (`id="devis-form"`) : projet → **budget par tranches** (moins de 1 000 €, 1 000-5 000, 5 000-10 000, plus de 10 000, validées à l'appel) → commune, délai, photos → nom, téléphone, e-mail facultatif.
- Moins de 1 000 € : le formulaire s'arrête et renvoie vers Newood (newood.be), comme convenu à l'appel.
- `contact.php` : CSV hors du dossier public (`leads_menuiserie_hm.csv`), e-mail à hugo@menuiserie-hm.be avec photos jointes, copie cachée à Aymeric, sujet « Projet - Budget - Nom (Commune) », redirection `/merci/`. `?test=1` = envoi à Aymeric seulement. CRM : `agence_menuiserie-hm.json` (copie dans `~/.agence/`) à déposer hors du dossier public ; le scénario Make commun de l'agence écrit dans le Google Sheet du client.
- `gclid` / `utm_*` gardés 90 jours et joints à la demande. Barre mobile fixe Appeler / Devis. Pas de WhatsApp ni de modalités de paiement (acompte, solde) sur le site : demandé par Aymeric le 21/12.
- GTM : renseigner `GTM_ID` dans `src/data.py`, puis conteneur (déclencheurs natifs formulaire + clic `tel:`) avec le skill landing-page-client. Ajouter le bandeau cookies (Consent Mode v2) en même temps.

## Photos
Depuis le 19/12/2026, toutes les photos sont de vraies réalisations (Drive d'Hugo « Menuiserie HM & Newood », 166 photos, copie dans `../menuiserie-hm/sources/drive-hugo/`). Les images de banque ont été retirées.
- Avant/après : banc sous escalier (IMG_1163 → IMG_1399), portillon (IMG_8577 → IMG_9841).
- Copies du dépôt sans EXIF ni GPS (maisons de clients) : toujours passer par `tools/images.py`, ne jamais déposer un original.
- Non utilisées : terrasse (structure seule, pas finie), verrières et baies vitrées (Hugo ne fait pas de châssis), chantiers en cours.
- À confirmer par Hugo : accord des clients pour publier, bois exact de chaque meuble (les textes disent « façades bois »), ce que son équipe a fait dans le séjour rénové (parquet, plinthes, portes).

## À valider avec Aymeric ou Hugo
1. Zone (carte) : 32 communes à moins de ~31 km de l'atelier, sans Liège ville, sans la Communauté germanophone (site en français), sans le nord de Liège. Verviers et Dison restent dans la zone : Heusy fait partie de la commune de Verviers ; les exclusions d'Hugo (Liège centre, Verviers, Dison) ne valent que pour le ciblage des pubs. À ajuster avec Hugo (`EXCLUES`, `RAYON_KM` dans `tools/carte.py`).
2. Prix : aucun montant affiché pour un type de meuble (demande d'Hugo, vocal du 21/12/2026). Seules les tranches de budget du formulaire restent, avec « Je ne sais pas encore ».
3. Délai 6 à 10 semaines, acompte 40/30/30, visite gratuite, réponse sous 48 h : repris de l'ancien site.
4. Avis Google affichés : prévenir Hugo. La fiche Google indique 4800 Heusy, le site 4910 Theux : même adresse, code postal à harmoniser.
5. Adresse e-mail de réception (`$DEST` dans `src/contact.php`) : hugo@ ou info@ ?

## Mise en ligne
1. Accès FTP de l'hébergement web OVH de menuiserie-hm.be (l'hébergement existe : page OVH « Site en construction » sur 51.91.236.255). Aymeric est contact technique du **domaine** depuis le 18/12, pas encore de l'hébergement : demander à Hugo d'ajouter on67469-ovh aussi sur l'hébergement, ou les identifiants FTP.
2. Créer les secrets FTP du dépôt → chaque push sur `main` met le site en ligne.
3. Tester `contact.php?test=1`, la réception dans Gmail, puis Search Console + sitemap.

## Design v6 (19/12/2026)

Refait après « trop Old School Divi 2021 » ; référence donnée par Aymeric : le site de Frédéric (Novéo Clean). Mise en page contenue à 1 240 px, photos arrondies en mosaïque, note Google posée sur la photo, titres en Fraunces avec accent orange, textes en DM Sans. Plus aucun aplat orange pleine largeur, plus de ligne sombre au-dessus du menu. Les sections ci-dessus qui décrivent l'ancien style sont historiques.

## Retours d'Hugo (vocaux du 21/12/2026)

- Site et design validés. Prix du dressing retiré partout, « Je ne sais pas encore » ajouté au budget.
- Bloc parachèvement (cloisons, faux plafonds, greniers : environ 30 % du chiffre d'affaires) dans /menuiserie-interieure/#parachevement. Pas en tête d'accueil ni dans les pubs : il veut développer le mobilier.
- Page /menuiserie-exterieure/ (terrasses, bardages, carports). Jamais de fenêtres, châssis ni portes extérieures.
- 22/12/2026 : 9 photos ajoutées par Hugo. Parachèvement = grenier avant, pendant, après (même chantier que les portes et le parquet). Portes = autre chantier. Atelier = caissons puis meuble assemblé. Cuisine blanche sur la carte Cuisines et la page Mobilier ; la cuisine en pierre reste en haut de l'accueil. Terrasse : HM n'a fait que la structure, ne pas dire « terrasse » pour ce chantier. Un deuxième grenier terminé arrive (photos fin décembre).
- Sur `terrasse-angle`, la plaque de la camionnette est floutée.
- L'adresse menuiserie-hm.com dans Google Ads n'a pas d'effet : l'adresse du nouveau site sera mise à la création des annonces.
