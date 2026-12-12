# Rapport hebdo pilotage tickets

Rapport genere le 12/12/2026 a 10h12 (date de reference des donnees : 31/12/2026)

## IWS (N2 Sopra) : 30 tickets

- Anciennete moyenne : 13.0 jours | max : 29 jours
- Par statut : a traiter : 7, en attente livraison : 16, en escalade : 1, en test : 6

### 5 tickets IWS les plus anciens

- N2-120221 (29 j) : Flux de paiement DJA-25A en echec
- N2-120428 (27 j) : Export CSV tronque
- N2-120311 (27 j) : Bouton de validation inoperant
- N2-120308 (27 j) : Export CSV tronque
- N2-120706 (24 j) : Export CSV tronque

## Jira (N3) : 15 tickets

- Par criticite : P1 : 8, P2 : 5, P3 : 2
- Reclassements manuels : 2
  - N3-1606 : auto P3 -> manuel P2 (Reclasse par le N2 : gravite sous-estimee a l'origine car plus d'utilisateurs impactes ou blocage d'une fonction importante)
  - N3-1611 : auto P2 -> manuel P1 (Reclasse par le N2 : gravite sous-estimee a l'origine car plus d'utilisateurs impactes ou blocage d'une fonction importante)

## Rapprochement IWS <-> Jira

- Tickets IWS sans Jira lie : 6
- IWS sans Jira de plus de 10 jours : 3
  - N2-121412 (16 j) : Anomalie sur l'engagement des dossiers de subventions
  - N2-121525 (15 j) : Anomalie sur l'engagement des dossiers de subventions
  - N2-121930 (11 j) : Lenteur a la connexion sur l'application
- Tickets Jira orphelins : 0
- Incoherences : 0
- Jira centralisant plusieurs IWS : 6

## Synthese IA

**Synthèse hebdomadaire :**

L’ancienneté moyenne des tickets IWS (13 jours) reste élevée, avec 5 tickets dépassant 24 jours, dont 3 bloquants (flux de paiement, bouton inopérant, exports CSV). Deux reclassements manuels en Jira (N3-1606 et N3-1611) ont été légitimement validés par le N2 pour gravité sous-estimée (impact utilisateurs ou blocage fonctionnel). Trois tickets IWS sans Jira de plus de 10 jours nécessitent un suivi ciblé : deux déclarants tardent à clôturer (N2-121412, N2-121525), tandis que N2-121930 pourrait indiquer un retard de résolution N2.

**Actions recommandées :**
1. Relancer les déclarants des tickets N2-121412 et N2-121525 pour accélérer la clôture.
2. Examiner en priorité N2-121930 pour identifier un éventuel blocage N2 ou une escalade nécessaire.
