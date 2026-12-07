# VoyaNote — Conditions d'accès aux avis pour les établissements partenaires (extrait, version 4.1, mars 2016)

*Document fictif, créé pour la formation.*

**Art. 3 — Usage autorisé.** L'établissement peut consulter, exporter et analyser les avis le concernant afin d'améliorer ses services et de répondre aux clients. Toute réutilisation commerciale (publicité, revente, entraînement de modèles destinés à des tiers) est interdite sans accord écrit.

**Art. 4 — Données des auteurs.** Le pseudonyme et le pays de l'auteur sont fournis à titre indicatif. L'établissement ne doit pas chercher à réidentifier un auteur ni à croiser ses avis avec d'autres sources dans le but de le contacter en dehors de la plateforme.

**Art. 5 — Référence de réservation.** Le champ `booking_ref` est saisi librement par l'auteur. VoyaNote ne garantit ni sa présence, ni son format, ni son exactitude.

**Art. 6 — Conservation.** Les avis exportés peuvent être conservés tant que le partenariat est actif. Un avis supprimé par son auteur sur la plateforme doit être supprimé des copies de l'établissement dans un délai de 30 jours. La liste des avis supprimés est disponible via l'export `deleted_reviews`.

**Art. 7 — Format.** L'export est fourni en JSON (une liste d'objets). Les notes sont sur 5. Les dates sont en UTC, au format ISO 8601. Un même avis peut apparaître dans plusieurs exports successifs.
