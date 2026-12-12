# -*- coding: utf-8 -*-
"""Pilotage tickets : rapport hebdo IWS (N2) / Jira (N3).

Etape 1 : calculs locaux (0 EUR d'API).
Etape 2 (a venir) : resume IA via mistral-small-latest, cout consigne
dans suivi_couts.md.
"""
import json
from datetime import datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent

def charger(nom):
    return json.loads((RACINE / "donnees" / nom).read_text(encoding="utf-8"))

def main():
    iws = charger("tickets_iws.json")
    jira = charger("tickets_jira.json")
    index_jira = {t["id_jira"]: t for t in jira}

    # Date de reference = la plus recente du jeu de donnees (jeu fictif fige)
    dates = [datetime.fromisoformat(t["date_creation"]) for t in iws + jira]
    ref = max(dates)

    # ---- Vue IWS : statuts et anciennete
    par_statut = {}
    for t in iws:
        par_statut[t["statut"]] = par_statut.get(t["statut"], 0) + 1
    anciennetes = sorted(
        ((ref - datetime.fromisoformat(t["date_creation"])).days, t["id_iws"], t["resume"])
        for t in iws
    )
    moy_j = sum(a for a, _, _ in anciennetes) / len(anciennetes)

    # ---- Vue Jira : criticites et reclassements
    par_criticite = {}
    reclasses = []
    for t in jira:
        par_criticite[t["criticite"]] = par_criticite.get(t["criticite"], 0) + 1
        if t["reclassement_manuel"]:
            reclasses.append(t)

    # ---- Controle du rapprochement
    sans_jira = [t for t in iws if not t["ids_jira_lies"]]
    vieux_sans_jira = [t for t in sans_jira
        if (ref - datetime.fromisoformat(t["date_creation"])).days > 10]
    incoherences = []
    for t in iws:
        for id_a in t["ids_jira_lies"]:
            a = index_jira.get(id_a)
            if a is None:
                incoherences.append(f"{t['id_iws']} pointe vers {id_a} inexistant")
            elif t["id_iws"] not in a["id_iws_source"]:
                incoherences.append(f"{t['id_iws']} <-> {id_a} : id_iws_source incoherent")
    ids_iws = {t["id_iws"] for t in iws}
    orphelins_jira = [a for a in jira if not set(a["id_iws_source"]) <= ids_iws]
    centralises = [a for a in jira if len(a["id_iws_source"]) > 1]

    lignes = []
    lignes.append(f"# Rapport hebdo pilotage tickets\n")
    lignes.append(f"Rapport genere le {datetime.now().strftime('%d/%m/%Y a %Hh%M')} (date de reference des donnees : {ref.strftime('%d/%m/%Y')})\n")
    lignes.append(f"## IWS (N2 Sopra) : {len(iws)} tickets\n")
    lignes.append(f"- Anciennete moyenne : {moy_j:.1f} jours | max : {anciennetes[-1][0]} jours")
    lignes.append(f"- Par statut : " + ", ".join(f"{s} : {n}" for s, n in sorted(par_statut.items())))
    lignes.append("\n### 5 tickets IWS les plus anciens\n")
    for jours, id_iws, resume in anciennetes[-5:][::-1]:
        lignes.append(f"- {id_iws} ({jours} j) : {resume}")
    lignes.append(f"\n## Jira (N3) : {len(jira)} tickets\n")
    lignes.append(f"- Par criticite : " + ", ".join(f"{c} : {n}" for c, n in sorted(par_criticite.items())))
    lignes.append(f"- Reclassements manuels : {len(reclasses)}")
    for t in reclasses:
        motif = t.get("motif_reclassement") or t["contexte"]
        lignes.append(f"  - {t['id_jira']} : auto {t['criticite_auto']} -> manuel {t['criticite']} ({motif})")
    lignes.append(f"\n## Rapprochement IWS <-> Jira\n")
    lignes.append(f"- Tickets IWS sans Jira lie : {len(sans_jira)}")
    lignes.append(f"- IWS sans Jira de plus de 10 jours : {len(vieux_sans_jira)}")
    for t in vieux_sans_jira:
        jours = (ref - datetime.fromisoformat(t["date_creation"])).days
        lignes.append(f"  - {t['id_iws']} ({jours} j) : {t['resume']}")
    lignes.append(f"- Tickets Jira orphelins : {len(orphelins_jira)}")
    lignes.append(f"- Incoherences : {len(incoherences)}")
    lignes.append(f"- Jira centralisant plusieurs IWS : {len(centralises)}")
    for inc in incoherences:
        lignes.append(f"  - {inc}")

    rapport = RACINE / "rapports" / "rapport_hebdo.md"
    rapport.parent.mkdir(exist_ok=True)
    rapport.write_text("\n".join(lignes) + "\n", encoding="utf-8")

    # ---- Etape 2 : synthese IA (1 appel, cout consigne dans suivi_couts.md)
    import os
    from mistralai.client import Mistral
    client = Mistral(api_key=os.environ["MISTRAL_API_KEY"])
    reponse = client.chat.complete(
        model="mistral-small-latest",
        messages=[
            {"role": "system", "content": (
                "Tu es l'assistant d'un DSI. A partir du rapport de pilotage ci-dessous, "
                "redige une synthese de 5 phrases maximum pour un point hebdomadaire : "
                "ce qui se degrade (anciennete, statuts), les reclassements manuels "
                "avec leur motif (un reclassement est legitime : le N2 y juge la "
                "gravite sous-estimee, plus d'utilisateurs impactes ou un blocage "
                "d'une fonction importante ; ne le presente jamais comme une "
                "anomalie a eviter), et 2 actions recommandees maximum. "
                "Les tickets IWS sans lien Jira sont restes en N2 : ce n'est pas une anomalie en soi. "
                "Mais un tel ticket de plus de 10 jours (section du rapport 'IWS sans jira de plus de "
                "10 jours') appelle une alerte de suivi : relancer et examiner le detail, en distinguant "
                "le declarant qui tarde a cloturer apres la solution du N2 (cas courant) du N2 qui tarde "
                "a solutionner ou escalader (cas plus grave). "
                "Ton factuel, aucune information absente du rapport."
            )},
            {"role": "user", "content": rapport.read_text(encoding="utf-8")},
        ],
    )
    synthese = reponse.choices[0].message.content.strip()
    with rapport.open("a", encoding="utf-8") as f:
        f.write("\n## Synthese IA\n\n" + synthese + "\n")
    print("Synthese IA ajoutee (1 appel mistral-small-latest, cout a consigner)")
    print(f"OK : rapport ecrit -> rapports/rapport_hebdo.md")

if __name__ == "__main__":
    main()
