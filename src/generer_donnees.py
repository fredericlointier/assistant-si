# V2 : escalade OK N->1 -*- coding: utf-8 -*-
"""Genere des donnees de tickets fictives : IWS (TMA-N2) et Jira (TMA-N3).

Regles :
- Rapprochement N:1 : plusieurs tickets IWS partageant la meme cause confirmee
  sont centralises dans UN SEUL ticket N3. Jamais 1 IWS vers plusieurs JIRA.
- ~25 % des IWS restent en N2 (non escalades).
- Criticite N3 (reclassement manuel possible) :
  P1 : des 10 agents impactes avec blocage de l'avancement des dossiers de subventions
  P2 : contournement possible, meme a 50 impactes
  P3 : ergonomie
"""
import json, random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(2026)

# (resume, contexte, blocage, contournement, ergonomie, nb_min, nb_max)
SCENARIOS = [
    ("Flux de paiement DJA-25A en echec", "Paiement bloque : flux vers ASP KO", True, False, False, 5, 30),
    ("Anomalie sur l'engagement des dossiers de subventions", "Blocage de l'etape des dossiers de subventions", True, False, False, 10, 60),
    ("Erreur de calcul sur notification d'attribution", "Montant errone sur dossiers en cours", True, True, False, 8, 50),
    ("Flux ASP en echec (engagement / performance / controle)", "Autre flux bloque vers ASP", True, False, False, 10, 70),
    ("Documents non transmis au portail", "Contournement possible par envoi mail", False, True, False, 3, 30),
    ("Export CSV tronque", "Contournement possible par export PDF", False, True, False, 3, 30),
    ("Bouton de validation inoperant", "Contournement possible par rechargement de page", False, True, True, 1, 20),
    ("Lenteur a la connexion sur l'application", "Confort d'utilisation degrade, pas de blocage", False, False, True, 1, 30),
]
STATUTS = ["a traiter", "en escalade", "en test", "en attente livraison"]

def criticite_auto(nb_users, blocage, contournement, ergonomie):
    if blocage and nb_users >= 10:
        return "P1"
    if contournement:
        return "P2"
    if ergonomie:
        return "P3"
    return "P2"

def main():
    base = datetime(2026, 12, 1, 8, 30)
    tickets_iws = []
    for i in range(30):
        resume, contexte, blocage, contournement, ergonomie, nb_min, nb_max = random.choice(SCENARIOS)
        d = base + timedelta(days=random.randint(0, 30), hours=random.randint(0, 9), minutes=random.randint(0, 59))
        tickets_iws.append({
            "id_iws": "N2-" + d.strftime("%m%d") + str(i + 1).zfill(2),
            "date_creation": d.isoformat(),
            "statut": random.choice(STATUTS),
            "resume": resume,
            "contexte": contexte,
            "blocage": blocage, "contournement": contournement, "ergonomie": ergonomie,
            "nb_min": nb_min, "nb_max": nb_max,
            "ids_jira_lies": [],
        })

    # Regroupement des IWS escalades par cause (meme resume) -> clusters de 1 a 3
    par_cause = {}
    for t in tickets_iws:
        if random.random() < 0.75:
            par_cause.setdefault(t["resume"], []).append(t)

    tickets_jira = []
    num_ep = 1600
    for resume, groupe in par_cause.items():
        random.shuffle(groupe)
        k = 0
        while k < len(groupe):
            cluster = groupe[k:k + random.choice([1, 2, 3])]
            k += len(cluster)
        #for k in range(0, len(groupe), random.choice([1, 2, 3])):
            #cluster = groupe[k:k + 3]
            #if len(cluster) > 1 and random.random() < 0.4:
            #    cluster = [cluster[0]]  # varier la taille des clusters
            premier = min(cluster, key=lambda t: t["date_creation"])
            d_jira = datetime.fromisoformat(premier["date_creation"]) + timedelta(hours=random.randint(2, 24))
            _, _, blocage, contournement, ergonomie, nb_min, nb_max = next(s for s in SCENARIOS if s[0] == resume)
            nb_users = random.randint(nb_min, nb_max)
            auto = criticite_auto(nb_users, blocage, contournement, ergonomie)
            ordre = ["P3", "P2", "P1"]
            reclasse = random.random() < 0.2 and auto != "P1"   # on ne descend jamais, P1 ne monte plus
            if reclasse:
                gain = 2 if (blocage and random.random() < 0.5) else 1
                crit = ordre[min(ordre.index(auto) + gain, 2)]
            else:
                crit = auto
    
            num_ep += 1
            id_jira = "N3-" + str(num_ep)
            tickets_jira.append({
                "id_jira": id_jira,
                "id_iws_source": [t["id_iws"] for t in cluster],  # liste : plusieurs N2 pour 1 N3
                "criticite_auto": auto,
                "criticite": crit,
                "reclassement_manuel": reclasse,
                "motif_reclassement": ("Reclasse par le N2 : gravite sous-estimee a l'origine car plus d'utilisateurs impactes ou blocage d'une fonction importante" if reclasse else None),
                "nb_utilisateurs_impactes": nb_users,
                "contexte": next(t["contexte"] for t in cluster),
                "statut": random.choice(STATUTS),
                "date_creation": d_jira.isoformat(),
            })
            for t in cluster:
                t["ids_jira_lies"] = [id_jira]

    # Nettoyage : on ne garde dans les JSON que les champs utiles au rapport
    champs_utiles = ("id_iws", "date_creation", "statut", "resume", "ids_jira_lies")
    tickets_iws = [{c: t[c] for c in champs_utiles} for t in tickets_iws]

    dossier = Path(__file__).resolve().parent.parent / "donnees"
    dossier.mkdir(exist_ok=True)
    (dossier / "tickets_iws.json").write_text(json.dumps(tickets_iws, ensure_ascii=False, indent=2), encoding="utf-8")
    (dossier / "tickets_jira.json").write_text(json.dumps(tickets_jira, ensure_ascii=False, indent=2), encoding="utf-8")
    escalades = sum(1 for t in tickets_iws if t["ids_jira_lies"])
    print(f"OK : {len(tickets_iws)} IWS dont {escalades} escalades, {len(tickets_jira)} N3 -> donnees/")
    escalades = sum(len(t["ids_jira_lies"]) for t in tickets_iws)#nv controle
    centralises = sum(len(a["id_iws_source"]) for a in tickets_jira)#ligne 2/3
    print(f"Verif : {escalades} liens N2 -> N3, {centralises} liens N3 -> N2 (doivent etre egaux)")#ligne 3/3

if __name__ == "__main__":
    main()
