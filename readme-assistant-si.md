# Assistant SI

Demonstrateur en deux modules, construit avec l'API Mistral :

1. **Pilotage tickets** : traçabilité des flux de tickets entre IWS (TMA-N2)
   et Jira (TMA-N3). Un rapport hebdomadaire calcule gratuitement tout ce qui est
   deterministe (anciennete, statuts, criticites, rapprochement bidirectionnel,
   alerte au-dela de 10 jours sans escalade) et n'appelle l'IA qu'a l'endroit ou
   elle apporte une valeur ajoutee : la synthese redigee pour le point hebdomadaire,
   avec un cadrage strict qui l'empeche d'inventer. Les regles metier sont ecrites
   avant d'etre confiees au modele : centralisation N->1 des escalades (plusieurs
   tickets N2 vers un seul N3 quand la cause est confirmee), reclassements remontes
   par le N2, seuil d'alerte a 10 jours.
2. **RAG v2** (a venir) : reprise du POC appels d'offres avec harnais
   d'evaluation (precision des chunks, reranking, cout moyen par requete).

## Cadre

- Donnees 100 % fictives (voir src/generer_donnees.py).
- Modeles : mistral-small-latest et mistral-embed.
- Tous les couts API sont consignes dans suivi_couts.md. Le projet entier a coute
  moins de 0,01 EUR : un bon manager SI doit maitriser ses couts, et ca commence
  des le demonstrateur.

## Posture

Cas d'usage metier -> industrialisation -> evaluation -> maitrise des couts.