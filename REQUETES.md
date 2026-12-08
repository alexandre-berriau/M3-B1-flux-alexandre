# Requêtes d'extraction

Pour chaque requête : le besoin du service client, la requête exacte (MongoDB ou SQL), le résultat attendu sur le jeu actuel, et ce qu'il faut adapter pour la relancer.

Binôme : ALEXANDRE - WASSIM - NELSON

## Avant de lancer

MongoDB du `docker compose`, base `avis`, collection `avis_normalises` : 119 avis, issus de 129 lignes reçues. Les connexions se lisent dans `.env` (`MONGO_URL`, `MONGO_DB`).

Les cellules de la tâche 7 de `notebooks/01_ingestion.ipynb` exécutent tout ce qui suit, dans l'ordre. `NORM` y désigne la collection, `apercu()` n'est qu'un affichage.

Quatre index sont créés : `date`, `hotel_id + date`, `note_10`, `n_reservation`. Sur 119 documents ils ne changent rien, ils servent pour le jour où le flux arrivera quotidiennement.

## 1. Les avis d'une période

- Besoin : voir ce qui est arrivé sur un mois, pour la réunion d'équipe ou pour reprendre un retard.
- Base et collection : `avis` / `avis_normalises`
- Requête :

```python
debut, fin = datetime(2016, 11, 1), datetime(2016, 12, 1)
NORM.find({"date": {"$gte": debut, "$lt": fin}}).sort("date", 1)
```

- Résultat sur le jeu actuel : 7 avis en novembre 2016.
- Pour la relancer : changer `debut` et `fin`. Borne basse incluse, borne haute exclue, donc un mois entier s'écrit du 1er au 1er du mois suivant.
- À savoir : `date` n'a pas le même sens selon la source, et `date_nature` le dit pour chaque avis. Publication chez VoyaNote, saisie chez StayScore, départ du client pour les questionnaires. Un même séjour peut donc tomber dans deux mois différents selon la plateforme qui le rapporte.

## 2. Les avis d'un hôtel

- Besoin : le responsable d'un établissement ne veut que ses avis.
- Base et collection : `avis` / `avis_normalises`
- Requête :

```python
NORM.find({"hotel_id": 2, "date": {"$gte": debut, "$lt": fin}}).sort("date", 1)
```

- Résultat sur le jeu actuel : 3 avis pour l'hôtel 2 en novembre 2016. Sur toute la période, 59 avis pour l'hôtel 1 et 60 pour l'hôtel 2.
- Pour la relancer : `hotel_id` vaut 1 pour Escale Atlantique Centre (Lisbonne) et 2 pour Escale Atlantique Océan (Algarve), les mêmes identifiants que la table `hotels` de PostgreSQL. Retirer le filtre de date pour tout l'historique.
- À savoir : les trois sources nomment les hôtels autrement (`Escale Atlantique Centre - Lisboa`, `EA-LIS`, `hotel_id: 1`). La correspondance est faite à la normalisation, personne n'a à la refaire ici.

## 3. Les avis par note

- Besoin : traiter d'abord ce qui est grave.
- Base et collection : `avis` / `avis_normalises`
- Requête :

```python
NORM.find({"note_10": {"$lte": 4}}).sort([("note_10", 1), ("date", -1)])
NORM.find({"note_10": None})                   # les avis sans note, à demander à part
```

- Résultat sur le jeu actuel : 41 avis notés 4 sur 10 ou moins, et 1 avis sans note.
- Pour la relancer : changer le seuil. L'échelle est sur 10 pour les trois sources : VoyaNote est multiplié par 2, StayScore est repris tel quel, les questionnaires sont la moyenne de leurs trois sous-notes.
- Piège à connaître : **un filtre sur la note ne renvoie pas les avis sans note.** MongoDB ne compare `$lte` qu'entre valeurs de même type, et `null` n'est pas un nombre. Le seul avis sans note du jeu est « Odeur de gaz dans le couloir du 3e étage toute la soirée » (VoyaNote VN-324643, noté 0 alors que l'échelle commence à 1) : exactement le genre d'avis qu'il ne faut pas rater. Les deux requêtes vont ensemble.

## 4. Les avis sans réponse depuis plus de 48 h

- Besoin : la file d'attente du service client, et l'engagement de répondre sous 48 h.
- Base et collection : `avis` / `avis_normalises`
- Requête :

```python
maintenant = datetime.now(timezone.utc)
sans_reponse = {"repondu_le": {"$exists": False}}

# Horloge du client : 48 h depuis la date de l'avis
NORM.count_documents({**sans_reponse, "date": {"$lte": maintenant - timedelta(hours=48)}})
# Horloge du service : 48 h depuis la réception du flux
NORM.count_documents({**sans_reponse, "date_ingestion": {"$lte": maintenant - timedelta(hours=48)}})

# La file telle qu'on la prendrait : les plus mauvaises notes d'abord
NORM.find({**sans_reponse,
           "date": {"$lte": maintenant - timedelta(hours=48)},
           "note_10": {"$lte": 4}}).sort([("note_10", 1), ("date", 1)])
```

- Résultat sur le jeu actuel : 119 avis par l'horloge du client, 0 par celle du service. Les deux sont exacts : les avis datent de 2016, et ils ont été ingérés aujourd'hui.
- Pour la relancer : rien à changer, la date du jour est calculée à l'exécution. Changer `48` pour un autre engagement.
- Limite, à régler avant toute mise en service : **aucune des trois sources ne dit si un avis a reçu une réponse.** La requête est écrite sur `repondu_le` avec `$exists: false`, donc elle est juste aujourd'hui, où personne n'a ce champ, et elle le restera le jour où l'outil de réponse l'écrira. En attendant, elle mesure l'ancienneté, pas le retard.
- Quelle horloge choisir : celle du service (`date_ingestion`) pour piloter l'équipe, parce qu'on ne peut pas répondre à un avis avant de l'avoir reçu. Celle du client (`date`) pour mesurer ce qu'il a attendu, en sachant que pour un questionnaire la date est celle du départ, pas celle de la réponse.

## 5. Retrouver l'avis d'un dossier

- Besoin : le client appelle avec son numéro de réservation et parle de l'avis qu'il a laissé.
- Base et collection : `avis` / `avis_normalises`
- Requête :

```python
NORM.find({"n_reservation": 56597}, {"source": 1, "note_10": 1, "texte_masque": 1})
```

- Résultat sur le jeu actuel : 1 avis, le questionnaire du dossier 56597, noté 10 sur 10.
- Pour la relancer : remplacer le numéro. Il est stocké en entier, sans préfixe : `RES-058346` est enregistré `58346`.
- À savoir : 74 des 119 avis portent un numéro de réservation, soit 62 %. Les 45 autres n'en ont pas, et StayScore n'en fournit jamais. Le texte est masqué, donc rien n'y identifie le client : ce numéro est le seul chemin vers son dossier.

## 6. Les avis à router vers quelqu'un qui parle la langue

- Besoin : ne pas répondre en français à un avis écrit en portugais.
- Base et collection : `avis` / `avis_normalises`
- Requête :

```python
NORM.find({"langue": {"$ne": "fr"}}).sort("date", -1)
```

- Résultat sur le jeu actuel : 5 avis, 3 en anglais et 2 en portugais.
- Pour la relancer : rien à changer. Pour une langue précise, `{"langue": "pt"}`.
- À savoir : le questionnaire n'a pas de champ de langue, et ses commentaires sont souvent trop courts pour trancher (« RAS », « Merci ! »). Sa valeur est le français du formulaire. Un client qui répondrait en anglais dans le champ libre ne remonterait donc pas ici.

## 7. Volume et note moyenne par hôtel et par mois

- Besoin : suivre l'évolution, repérer le mois qui a dérapé.
- Base et collection : `avis` / `avis_normalises`
- Requête :

```python
NORM.aggregate([
    {"$group": {"_id": {"mois": {"$dateToString": {"date": "$date", "format": "%Y-%m"}},
                        "hotel": "$hotel_id"},
                "avis": {"$sum": 1}, "note": {"$avg": "$note_10"}}},
    {"$sort": {"_id.mois": 1, "_id.hotel": 1}},
])
```

- Résultat sur le jeu actuel : 24 lignes, de janvier 2016 à mars 2017. Le mois le plus bas est novembre 2016 à l'hôtel 1, 4 avis à 3,5 sur 10 ; le plus haut est juin 2016 à l'hôtel 2, 3 avis à 9,2.
- Pour la relancer : rien à changer. Ajouter `{"$match": {...}}` en première étape pour se limiter à une période ou à un hôtel.
- À savoir : `$avg` ignore les avis sans note, et une moyenne sur 2 ou 3 avis ne veut rien dire. Le volume de la même ligne sert à juger si la note mérite d'être lue.

## Les deux points à trancher avec Karim

1. **La trace des réponses.** Sans un champ écrit par l'outil de réponse, la requête 4 ne mesure que l'ancienneté des avis. C'est le seul besoin du brief qu'on ne sait pas encore satisfaire.
2. **Le sens de la date.** Trois sources, trois dates différentes. Tant que le service client filtre par période, il mélange des publications, des saisies et des départs. `date_nature` permet au moins de séparer les trois dans une requête.
