# CAP-P1-GOVERNANCE : CLI gouvernée, pont OS4 → Sigma, traducteur de domaines, frontière Obsidure (ligne P1)

**Statut : `MERGED_IN_LAB` (partielle).** Ajoutée par OBSIDIA_UNIFIED. Règle D5 appliquée : la ligne **P1** (`kx108-p1-runtime-g1g2`, 16/12) **par-dessus** l'épine A (`kx108-x108proofs-epine-A-494d8c1c7`, 21/11). **262 fichiers copiés tels quels** (192 de P1, 70 de A ; dont 3 ajoutés parce que les tests les lisent à l'exécution). Aucune modification de code.

## Tests : 549 réussis, 0 échec, 154 mis à part
Ce sont les tests **d'origine** du dépôt produit (aucun test écrit ici), isolés de la vraie clé K1 de la machine.

### Ce qui passe (549), donc vérifié ici
Le pont OS4 → Sigma (registre, liaison, gardes canoniques, recalcul), la CLI gouvernée en lecture seule, le traducteur de domaines, la frontière gouvernée d'Obsidure, la chaîne C257–C267, la séparation de provenance C278, les contrats PRE de création, l'inspection des effets Obsidure.

### Ce qui est mis à part (154) — à NE PAS lire comme « ça marche »
| Fichier de tests | Mis à part |
| --- | --- |
| `test_k1_governed_singlewrite_v1.py` | 56 |
| `test_governed_content_apply_c2_v0.py` | 23 |
| `test_kx108_post_pre_binding_v0.py` | 21 |
| `test_p1_product_authenticated_admin_v1.py` | 13 |
| `test_k1_pre_action_binding_positive_v1.py` | 11 |
| `test_kx108_k1_ticket_decision_binding.py` | 11 |
| `test_p1_g4q_policy_succession_consumers.py` | 6 |
| `test_sigma_rule_measurements_candidate_v1.py` | 4 |
| `test_p1_r07a_constitution_connections_v1.py` | 2 |
| `test_k1_pre_action_binding_red_v1.py` | 1 |
| `test_kx108_pre_execution_gate_v0.py` | 1 |
| `test_kx108_world_action_additive_v0.py` | 1 |
| `test_p1_genesis_g4q_convergence_v1.py` | 1 |
| `test_p1_portability_contract_stdlib_v1.py` | 1 |
| `test_p1_priority_closure_contracts.py` | 1 |
| `test_p1_s11_native_mandate_lifecycle.py` | 1 |

- **Chaîne d'écriture gouvernée** (clé K1, PRE/POST, application de contenu, rollback) : cause **probable, non vérifiée test par test** : le runtime assemblé répond HOLD par conception là où ces tests attendent ALLOW (même constat que dans le dépôt produit). **Donc l'exécution gouvernée de bout en bout n'est PAS démontrée ici.**
- **`test_p1_product_authenticated_admin_v1`** : lit un dossier externe de la machine, hors périmètre rapatrié.
- 4 + 6 + 2 tests (Sigma, G4Q, R07A) : **cause non établie**.
- **2 fichiers de tests non lancés** (voir `lab.json`, `not_run`) : dépendent de scripts portables absents des 22 instantanés (`tools/export_k1_missing_deps_portable_v1.py`, `recover_c2_portable_v4`) : **à chercher dans l'export du fixe**. Un autre fichier (`scripts/obsidure_cli.py`) est aussi absent.

## Limites
- Aucun adaptateur P1 : noyau et gouvernance, non exposés dans l'interface (`FRONTEND_AUTHORITY=NONE`).
- Python 3.13 sur ce portable.
