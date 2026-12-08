# Évaluation des sources du flux d'avis

Binôme : ALEXANDRE - WASSIM - NELSON

Chiffres : cellules de la tâche 2 de `notebooks/01_ingestion.ipynb`.

## Vue d'ensemble

| | VoyaNote | StayScore | Questionnaires |
|---|---|---|---|
| Enregistrements | 41 lignes, 37 uniques | 31 | 57 (25 hôtel 1, 32 hôtel 2) |
| Format | JSON imbriqué (`rating`, `author`, `content`) | JSON Lines, objet plat | 2 fichiers : entête + liste `reponses` |
| Échelle | `rating.overall` de 1 à 5 | `score` de 1 à 10, demi-points | 3 sous-notes /5, pas de globale, + `q_recommande` en texte |
| Date | `published` ISO 8601 UTC, **publication** | `date` JJ/MM/AAAA, sans heure | `date_depart`, **séjour** et non réponse |
| Réservation | `booking_ref` 18/41, 3 écritures : `49133`, `RES-058346`, `res 41961` | aucun champ | `n_reservation` entier, 57/57 |
| Langues | `fr` 37, `en` 4 | `FR` 29, `PT` 2 | champ absent |
| Doublons | 4 lignes en trop : VN-300896, VN-324643, VN-443254, VN-556732 | 0 | 0 |
| Doublons entre sources | 5 avis aussi chez StayScore : VN-901577, VN-360247, VN-224205, VN-536390, VN-685181 | les mêmes 5 : 5480547, 5063556, 5998160, 5098907, 5271782 | 0 |
| Champs incomplets | `author.country` 82,9 % | `traveller_type` 45,2 % | `commentaire` 77,2 % (13 notes sans texte) |
| Incohérences | VN-324643 noté **0** hors échelle ; avis jusqu'au 2017-03-04 alors que les réservations s'arrêtent au 2016-12-31 | score **85** (avis 5098907) ; date **31/02/2016** (avis 5509231) | `q_chambre = -1` pour « pas de réponse » ; 1 départ au 2017-01-02, après l'export du 2016-12-31 |

129 lignes reçues, 120 avis distincts, 74 rattachables à une réservation (62 %).
12 noms propres de personnes dans les textes, clients et personnel.

## Contraintes d'utilisation et de confidentialité

| | VoyaNote | StayScore | Questionnaires |
|---|---|---|---|
| Usage autorisé | analyser et répondre (Art. 3). Pas de revente ni d'entraînement de modèles tiers. Pas de croisement pour contacter l'auteur hors plateforme (Art. 4) | qualité et relation client, en interne (§1). Pas de republication du texte. Analyse automatisée OK (§2) | finalité DPO : aider le service client à répondre. Pas de marketing, pas de profilage, pas d'évaluation des employés |
| Durée | tant que le partenariat est actif (Art. 6), plafonné à 24 mois par la DPO | 24 mois après publication (§4), la plus courte du lot. Échéances 2018-02-07 → 2018-12-30 | 24 mois, comptés depuis `date_depart` faute de date de réponse |
| À écarter ou masquer | `author.pseudo`, `author.country`, et 3 n° de chambre dans les textes | `reviewer`, et dans les textes 1 e-mail, 1 n° de chambre, 2 n° de dossier | `email_client` (DPO 2), et 1 n° de dossier |
| Suppression | avis retiré par son auteur : 30 jours (Art. 6) via l'export `deleted_reviews`, **non livré** | purge à 24 mois, rien à la demande | effacement demandé à l'hôtel. Source et date d'ingestion obligatoires (DPO 6) |

Règles DPO valables pour les trois :

- masquage avant analyse, texte d'origine dans le brut à accès restreint. Notre MongoDB n'a pas d'authentification.
- 7 avis parlent de santé : blessure, allergie, intoxication, médicaments, nourrisson. Aucune colonne structurée là-dessus.
- rien ne part chez un tiers (DPO 7). 6 avis non francophones : traduction et détection de langue en local.
- source et date d'ingestion sur chaque document. Les trois durées diffèrent, la purge se pilote par source.

## Champs utiles au service client

Le brut garde tout. Ce tri vaut pour la collection normalisée.

| Conservé | Origine | Sert à |
|---|---|---|
| `id_avis` | `review_id`, `id`, ou `hotel_id` + `n_reservation` | retrouver l'avis sur la plateforme, dédoublonner |
| `source` | ajouté | purge par plateforme, traçabilité |
| `date_ingestion` | ajouté | point de départ des purges |
| `date` | `published`, `date`, `date_depart` | filtrer par période |
| `note_10` | conversion des 3 échelles | trier par gravité |
| `texte_masque` | `content.body`, `text`, `commentaire` + `masquer()` | ce à quoi on répond |
| `langue` | `lang`, `language`, déduite | router vers qui parle la langue |
| `hotel_id` | nom, `property_code`, `hotel_id` ramenés à 1 et 2 | filtrer par hôtel, joindre `reservations` |
| `n_reservation` | `booking_ref` nettoyé, `n_reservation` | retrouver le dossier sans stocker l'e-mail |

| Écarté | Pourquoi |
|---|---|
| `content.title` | `content.body` coupé à 40 caractères, 41 fois sur 41 |
| `author.pseudo`, `author.country` | indicatifs (Art. 4), `review_id` suffit pour répondre |
| `reviewer` | même raison |
| `email_client` | interdit dans les bases d'analyse (DPO 2) |
| `traveller_type` | déclaratif, 45 %, et le profilage est exclu |
| `rating.scale` | constante à 5, absorbée par la conversion |
| `export`, `version_questionnaire` | métadonnées de fichier, utiles au brut seulement |

Un champ inutile au besoin ne va pas dans la base d'analyse. C'est la minimisation, pas un choix de confort.

## Points à remonter à Karim

1. StayScore ne livre aucune référence de réservation : 31 avis non rattachables, quoi qu'on fasse.
2. Aucune source ne trace les réponses. La requête « sans réponse depuis plus de 48 h » (tâche 7) est incalculable en l'état.
3. La date ne veut pas dire la même chose selon la source : publication, saisie, départ. Un filtre par période mélange les trois.
4. Score 85 (avis 5098907) et date 31/02/2016 (avis 5509231) sont à arbitrer, pas à deviner. Le même avis est noté 1/5 chez VoyaNote : 85 n'est pas un 8,5 mal saisi, le corriger ainsi transformerait une réclamation grave en avis positif.
5. Pas de note globale dans les questionnaires. La règle de calcul est une décision métier, et `-1` doit en être exclu.
6. VoyaNote renvoie des avis jusqu'au 2017-03-04, au-delà des réservations qui s'arrêtent au 2016-12-31.
7. Les avis citent le personnel par son prénom. Le masquage par motifs ne les voit pas.
8. 5 avis arrivent par les deux plateformes. Sans rapprochement par le texte, le service client les traite deux fois. Et l'avis tombe sous deux jeux de conditions : on retient la plus stricte, 24 mois.
9. L'export `deleted_reviews` de VoyaNote manque. Sans lui, le retrait sous 30 jours est impossible à tenir.
10. Le brut doit être à accès restreint (DPO 3). Notre MongoDB n'a pas d'authentification.
11. 6 avis ne sont pas en français et rien ne doit partir chez un tiers (DPO 7). Traduction et détection de langue restent locales.
12. Croiser avis et réservation est permis en interne, pas pour recontacter l'auteur hors de VoyaNote (Art. 4). À dire au service client avant qu'il n'envoie un e-mail.
