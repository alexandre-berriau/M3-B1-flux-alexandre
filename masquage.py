"""Masquage minimal des données personnelles dans un avis

Règles simples : e-mails, téléphones, numéros de dossier, numéros de chambre, civilité suivie d'un nom.
Ne détecte PAS les prénoms isolés, les noms sans civilité, ni les données écrites en toutes lettres.
"""
import re

_REGLES = [
    (re.compile(r"[\w.+-]+(?:@|\s?\(at\)\s?)[\w-]+\.[\w.]+"), "[EMAIL]"),
    (re.compile(r"(?:\+33\s?|0)[1-9](?:[\s.-]?\d{2}){4}"), "[TELEPHONE]"),
    (re.compile(r"\b(?:RES|ESC)-\d{4,6}\b"), "[RESERVATION]"),
    (re.compile(r"\b(chambre|suite)\s+\d{2,4}[A-Z]?\b", re.I), r"\1 [CHAMBRE]"),
    (re.compile(r"\b(M\.|Mme|Mlle|Monsieur|Madame)\s+(?:(?:Da|De|Du|Des|Le|La|Van|Von)\s+)?[A-Z][\w'-]+"), r"\1 [NOM]"),
]


def masquer(texte: str) -> str:
    """Renvoie le texte avec les données personnelles reconnues remplacées par une étiquette."""
    if not isinstance(texte, str):
        return texte
    for motif, remplacement in _REGLES:
        texte = motif.sub(remplacement, texte)
    return texte
