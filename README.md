# Escale Atlantique — Brancher le flux brut d'avis

> Squelette de départ du brief **M3-B1** (FastIA).

## Structure

```
docker-compose.yml      # PostgreSQL ; le service MongoDB est à ajouter (tâche 4)
.env.example            # à copier en .env
db/init/                # schéma et réservations, chargés au premier démarrage
data/flux/              # les trois exports : VoyaNote (JSON), StayScore (JSON Lines), questionnaires (un JSON par hôtel)
data/conditions/        # conditions d'utilisation des plateformes et note de la DPO
masquage.py             # code d'anonymisation des avis
notebooks/
  01_ingestion.ipynb    # exploration, ingestion, normalisation, requêtes, passage vers PostgreSQL
EVALUATION_SOURCES.md   # gabarit de la fiche du binôme 
REQUETES.md             # gabarit de la documentation des requêtes
```

## Démarrage

```bash
cp .env.example .env
```

```bash
docker compose up -d
```

```bash
python -m venv .venv
```

```bash
.venv\Scripts\Activate.ps1
```

```bash
pip install -r requirements.txt
```

Vérification : la première cellule du notebook affiche le nombre d'enregistrements de chaque export.

## Pièges connus

- **Port 27017 déjà pris** : un MongoDB est peut-être installé sur le poste. Publier le conteneur sur un autre port (par exemple 27018) et adapter `MONGO_URL`.
- **`127.0.0.1` plutôt que `localhost`** dans les URL, pour éviter le passage par l'IPv6 sous Windows.
- **Mot de passe PostgreSQL modifié** après le premier démarrage : `docker compose down -v` puis `docker compose up -d`.

## Données

Avis, conditions d'utilisation et note de la DPO : fictifs, créés pour la formation. Les noms, e-mails et numéros sont inventés.
Réservations : extrait de *Hotel Booking Demand* — N. Antonio, A. de Almeida, L. Nunes (2019), *Data in Brief* 22, 41-49. Licence CC BY 4.0.
