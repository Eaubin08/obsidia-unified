# Transfert interdomaines — V0.6

## Évaluation

La capacité `methods.select_transfer` recherche les méthodes dans le graphe unique, confronte préconditions et hypothèses aux conditions/assomptions de la cible, contrôle les incompatibilités explicites et exige, pour proposer un transfert interdomaines compatible, un `EvidenceRecord` persisté et scoppé au domaine cible. Elle enregistre une relation candidate et ne lance jamais la méthode.

Résultats exposés : `TRANSFER_CANDIDATE_COMPATIBLE`, `TRANSFER_PARTIALLY_COMPATIBLE`, `TRANSFER_INCOMPATIBLE`, `INSUFFICIENT_EVIDENCE`.

## Cas testés (fixtures synthétiques)

| Cas | Verdict observé |
|---|---|
| Méthode de mesure, même domaine et préconditions satisfaites | Candidate compatible |
| Transfert physique → biologie, une condition non satisfaite | Partiellement compatible; condition manquante explicitée |
| Précondition contredite explicitement | Incompatible |
| Transfert interdomaines avec preuve persistée scoped | Candidate compatible, jamais exécutée |
| « Cell » géométrique vs cellule vivante | Sens distinct candidat, aucun merge |

Les quatre cas méthodologiques et le faux ami sont vérifiés par tests. Ils n’utilisent pas de sources réelles; les méthodes de fixture ne prouvent pas qu’un protocole particulier marche dans une discipline réelle.

## Frontière

La recherche de candidats reste lexicale; la compatibilité n’évalue pas l’exécution expérimentale. Une preuve enregistrée est une donnée liée à une source et un contexte, pas un certificat indépendant. Les suggestions nécessitent une revue et des preuves adéquates. Transversalité factuelle entre les domaines physique, mathématiques, biologie, histoire et fabrication : **PARTIAL / non démontrée par évaluation externe**.
