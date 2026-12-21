# -*- coding: utf-8 -*-
"""Contenu du site Menuiserie HM (menuiserie-hm.be).

Sources : ancien site menuiserie-hm.com (textes d'Hugo), appel de lancement du 17/12/2026, newood.be.
Règles d'Hugo : pousser le mobilier sur mesure ; ne jamais parler d'escaliers (pose seulement sur demande)
ni de fenêtres, châssis ou portes extérieures ; viser le haut de gamme, les petits budgets vont vers Newood.
"""

BRAND = 'Menuiserie HM'
DOMAIN = 'https://www.menuiserie-hm.be'
PHONE_DISPLAY = '0492 06 08 10'
PHONE_INTL = '+32492060810'
WHATSAPP = 'https://wa.me/32492060810'
EMAIL = 'info@menuiserie-hm.be'
ADDRESS = ('47 Drève de Maison Bois', '4910', 'Theux')
TVA = 'BE 0795.413.559'
HOURS = 'du lundi au vendredi, de 7 h 30 à 17 h 30'
NEWOOD = 'https://newood.be/'
FACEBOOK = 'https://www.facebook.com/menuiseriehugomichel/'
INSTAGRAM = 'https://www.instagram.com/menuiseriehm/'
GTM_ID = ''   # ex. 'GTM-XXXXXXX' : vide = GTM désactivé

ZONE_VILLES = ['Theux', 'Spa', 'Stavelot', 'Malmedy', 'Trois-Ponts', 'Aywaille', 'Jalhay', 'Pepinster',
               'Sprimont', 'Esneux', 'Stoumont', 'Herve', 'Chaudfontaine', 'Waimes']

# Réassurance : uniquement des faits tirés du site d'Hugo
REASSURANCE = [
    ('Fabriqué dans notre atelier', 'Dessiné et fabriqué par nos menuisiers, à Heusy.'),
    ('Visite et métré gratuits', 'Nous venons mesurer chez vous, sans engagement.'),
    ('Réponse sous 48 h', 'Chaque demande reçoit une réponse sous 48 heures ouvrables.'),
    ('Délai annoncé', '6 à 10 semaines en moyenne pour un meuble sur mesure.'),
]

ETAPES = [
    ('Votre demande', 'Par le formulaire, au téléphone ou avec des photos sur WhatsApp.', None),
    ('Visite et métré', 'Nous venons mesurer, conseiller et comprendre l’usage. Gratuit.', None),
    ('Devis détaillé', 'Chaque poste est chiffré clairement.', 'Acompte de 40 % à la signature'),
    ('Fabrication', 'Dans notre atelier de Heusy, en 6 à 10 semaines en moyenne.', '30 % au lancement'),
    ('Pose et réception', 'Notre équipe pose, nettoie et vérifie avec vous.', 'Solde de 30 % à la réception'),
]

MATERIAUX = [
    ('Bois massif', 'Chêne, hêtre ou noyer, pour les pièces qui se touchent et qui durent.', 'massif'),
    ('Plaqué bois', 'Le veinage du vrai bois sur un panneau stable, pour les grandes façades.', 'plaque'),
    ('Mélaminé', 'Robuste et facile à entretenir, pour les intérieurs de dressings et de placards.', 'melamine'),
    ('Laqué', 'Une couleur unie et mate ou satinée, assortie à vos murs.', 'laque'),
]

# Projets proposés dans le formulaire (étape 1)
PROJETS = ['Dressing ou placard', 'Cuisine', 'Bibliothèque ou meuble TV', 'Salle de bain', 'Agencement complet',
           'Portes ou parquet', 'Cloisons ou grenier', 'Terrasse ou bardage', 'Autre projet']

# Tranches de budget validées à l'appel du 17/12/2026 (moins de 1 000 € : orienté vers Newood)
BUDGETS = [('Moins de 1 000 €', 'petit'), ('1 000 à 5 000 €', ''), ('5 000 à 10 000 €', ''), ('Plus de 10 000 €', ''), ('Je ne sais pas encore', '')]
DELAIS = ['Dans les 3 mois', 'Dans 3 à 6 mois', 'Plus tard, je me renseigne']

MOBILIER = [
    ('Dressings et placards', 'Jusqu’au plafond, même sous une pente de toit.', 'dressing'),
    ('Cuisines', 'Dessinées, fabriquées et posées par la même équipe.', 'cuisine'),
    ('Bibliothèques murales', 'Du sol au plafond, avec des étagères qui ne plient pas.', 'biblio'),
    ('Meubles TV', 'Câbles cachés, rangements fermés, niches ouvertes.', 'tv'),
    ('Salles de bain', 'Meubles adaptés à l’humidité et à vos sanitaires.', 'sdb'),
    ('Meubles d’entrée', 'Vestiaire, banc et rangement à chaussures.', 'entree'),
    ('Sous pente et sous escalier', 'Chaque centimètre utilisé, là où un meuble standard ne rentre pas.', 'pente'),
    ('Bureaux, têtes de lit, banquettes', 'Le mobilier intégré qui finit une pièce.', 'bureau'),
]

FAQ_MOBILIER = [
    ('Combien de temps faut-il pour un meuble sur mesure ?',
     'En moyenne 6 à 10 semaines entre la signature du devis et la pose, selon la taille du projet. Nous annonçons le délai dès la signature.'),
    ('Pourquoi le sur mesure plutôt qu’un meuble standard ?',
     'Il utilise tout l’espace et rattrape les murs et les sols rarement d’équerre des maisons de la région. Le meuble est fait pour durer.'),
    ('La visite à domicile est-elle payante ?', 'Non. La visite, le métré et le devis sont gratuits et sans engagement.'),
    ('Quels matériaux utilisez-vous ?',
     'Bois massif, panneaux plaqués bois, mélaminés ou laqués. Nous vous conseillons selon l’usage, l’humidité de la pièce et votre budget.'),
    ('Combien coûte un meuble sur mesure ?',
     'Cela dépend des dimensions, des matériaux, des finitions et de ce qui est intégré, comme l’éclairage. Deux dressings de même taille peuvent avoir des prix très différents. Après la visite, vous recevez un devis où chaque poste est chiffré.'),
    ('Comment se passe le paiement ?',
     'Un acompte de 40 % à la signature, 30 % au lancement de la fabrication et le solde de 30 % à la réception des travaux.'),
]

FAQ_INTERIEUR = [
    ('Posez-vous des portes de toutes dimensions ?',
     'Oui. Quand l’ouverture n’a pas une taille courante, ce qui arrive souvent dans les maisons anciennes, nous fabriquons la porte sur mesure dans notre atelier.'),
    ('Quels parquets posez-vous ?', 'Des parquets massifs, contrecollés ou flottants, avec les plinthes et les finitions assorties.'),
    ('Pouvez-vous coordonner plusieurs travaux ?',
     'Oui. Une seule équipe pour le mobilier, les portes, les sols et les finitions : moins d’intervenants et des raccords propres.'),
    ('La visite est-elle gratuite ?', 'Oui. La visite, le métré et le devis sont gratuits et sans engagement.'),
]

FAQ_EXTERIEUR = [
    ('Combien coûte une terrasse en bois ?',
     'Cela dépend de la surface, de la hauteur, du terrain et du bois choisi. Après la visite, vous recevez un devis où chaque poste est chiffré.'),
    ('Pouvez-vous construire une terrasse en hauteur ?',
     'Oui. Quand le jardin est en contrebas, nous montons une structure en bois avec poteaux, poutres et solives, à hauteur de vos pièces de vie.'),
    ('Travaillez-vous avec des architectes ?', 'Oui, toute l’année. Vous pouvez nous transmettre les plans avec votre demande.'),
    ('La visite est-elle gratuite ?', 'Oui. La visite, le métré et le devis sont gratuits et sans engagement.'),
]

# Landing pages Google Ads (/devis/<slug>/) : sans menu, formulaire dans le haut de page, noindex
LPS = [
    {
        'slug': 'devis/meuble-sur-mesure/', 'source': 'LP Meuble sur mesure', 'preset': '',
        'title': 'Meuble sur mesure en province de Liège · Devis gratuit · Menuiserie HM',
        'desc': 'Dressings, cuisines, bibliothèques et meubles TV fabriqués dans notre atelier de Heusy et posés chez vous. Visite et devis gratuits.',
        'h1': 'Votre meuble sur mesure, <strong>fabriqué dans notre atelier</strong> et posé chez vous',
        'lead': 'Dressings, cuisines, bibliothèques et meubles TV dessinés pour votre pièce, autour de Theux, Spa, Stavelot et Malmedy.',
        'photo': 'cuisine-pierre',
        'bande': ['cuisine-pierre', 'table-chene', 'bureau-orange', 'sous-escalier', 'dressing-chene-haut', 'cuisine-blanche', 'bureau-clair'],
    },
    {
        'slug': 'devis/dressing-sur-mesure/', 'source': 'LP Dressing sur mesure', 'preset': 'Dressing ou placard',
        'title': 'Dressing sur mesure en province de Liège · Devis gratuit · Menuiserie HM',
        'desc': 'Dressings et placards sur mesure jusqu’au plafond, même sous une pente de toit. Fabriqués à Heusy, posés par notre équipe. Visite gratuite.',
        'h1': 'Un dressing sur mesure <strong>du sol au plafond</strong>, même sous une pente',
        'lead': 'Penderies, tiroirs et étagères pensés pour ce que vous rangez. Fabriqué dans notre atelier de Heusy et posé par notre équipe.',
        'photo': 'dressing-chene-haut',
        'bande': ['sous-escalier', 'dressing-chene-haut', 'biblio-ouverte', 'bureau-clair'],
    },
    {
        'slug': 'devis/menuiserie-interieure/', 'source': 'LP Menuiserie intérieure', 'preset': 'Portes ou parquet',
        'title': 'Menuisier intérieur en province de Liège · Portes, parquets · Menuiserie HM',
        'desc': 'Portes intérieures sur mesure, parquets et habillages bois posés par notre équipe autour de Theux, Spa et Stavelot. Visite et devis gratuits.',
        'h1': 'Portes, parquets et habillages bois, <strong>posés par la même équipe</strong>',
        'lead': 'Portes intérieures standards ou fabriquées sur mesure, parquets massifs ou contrecollés, habillages muraux. Visite et devis gratuits.',
        'photo': 'sejour-parquet',
        'bande': ['couloir-portes', 'sous-escalier', 'table-chene', 'cuisine-blanche'],
    },
]

# Fiche Google « Menuiserie HM » relevée le 19/12/2026 : 5/5. Textes repris tels quels, coupes signalées par […].
# Ne pas afficher le nombre d'avis tant qu'il est faible (demande d'Aymeric). Dernier champ : passage mis en couleur.
GOOGLE_NOTE = '5/5'
AVIS = [
    ('Mathilde Sikora', 'Parquet et portes', 'Travail sérieux et impeccable ! Il est intervenu entre autre pour la pose de parquet et l’installation de portes. Le résultat est vraiment parfait. […] Il a travaillé avec soin et rapidité.', 'Le résultat est vraiment parfait.'),
    ('Marie-Pierre Crahay', 'Cuisine', 'Installation de volets de cuisine sur mesure : de bons conseils pour le choix, travail propre et finition top.', ''),
    ('Cathy Carnier', 'Avis Google', 'Travail soigné et de qualité. Je recommande vivement.', ''),
    ('waltermoulart', 'Porte coulissante', 'J’ai fait appel à Hugo pour un souci avec une porte coulissante. […] Travail très propre, rapide et soigné. Je sais désormais qui rappeler si j’ai d’autres soucis du même type.', ''),
]
# Cartes « Ce que nous faisons » de l'accueil : titre, phrase, photo, lien
CARTES = [
    ('Cuisines', 'Dessinées pour votre pièce, des meubles au plan de travail.', 'cuisine-blanche', 'mobilier-sur-mesure/#cuisines'),
    ('Dressings et placards', 'Jusqu’au plafond, même sous une pente de toit.', 'armoire-bois', 'mobilier-sur-mesure/#dressings'),
    ('Bibliothèques et meubles TV', 'Du sol au plafond, autour d’une fenêtre ou d’une télé.', 'biblio-fenetre-haut', 'mobilier-sur-mesure/#meubles'),
    ('Portes et parquets', 'Portes intérieures, parquets, cloisons et finitions.', 'couloir-portes', 'menuiserie-interieure/'),
    ('Rangements sous escalier', 'Placards, bancs et tiroirs là où rien ne rentre.', 'sous-escalier', 'mobilier-sur-mesure/#meubles'),
    ('Bureaux et commerces', 'Postes de travail, comptoirs et rangements.', 'bureau-orange', 'professionnels/'),
]
