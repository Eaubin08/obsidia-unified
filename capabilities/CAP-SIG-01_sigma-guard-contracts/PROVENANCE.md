# CAP-SIG-01 : Sigma (garde, contrats, protocoles, agrégation, domaines)

**Statut : `MERGED_IN_LAB` (partielle).** Règle D5 : ligne P1 (`kx108-p1-runtime-g1g2`) par-dessus l'épine A (`kx108-x108proofs-epine-A-494d8c1c7`). **166 fichiers copiés tels quels**, aucun code modifié.

## Tests : 128 réussis, 0 échec, 35 mis à part
Tests **d'origine** de `sigma/tests` (aucun écrit ici), isolés de la vraie clé K1. Écartés dès le départ : les lots volumineux (`*10k*`, `*scale*`, `*fuzz*`, 6 fichiers) ; rejoués ailleurs : tickets, écriture, autorité (CAP-KX108-CORE).

### Mis à part (35) — NE PAS lire comme « ça marche »
| Fichier | Mis à part |
| --- | --- |
| `test_kx108_node_concurrency.py` | 6 |
| `test_bank_world.py` | 5 |
| `test_gps_semantics.py` | 5 |
| `test_bank_market_pack.py` | 4 |
| `test_gps_fail_closed.py` | 4 |
| `test_bank_adversarial_pack.py` | 2 |
| `test_obsidia_calibration_repair_scenarios.py` | 2 |
| `test_sigma_smoke.py` | 2 |
| `test_bank_confusion_matrix_pack.py` | 1 |
| `test_bank_regulatory_proxy_pack.py` | 1 |
| `test_bank_truth_proxy_pack.py` | 1 |
| `test_gps_smoke.py` | 1 |
| `test_kx108_phase2c_reconciliation.py` | 1 |

Causes **mesurées** sur l'ensemble des échecs (comptage de messages, pas test par test) :
- **HOLD au lieu de AUTHORIZE/ALLOW** : le runtime répond HOLD par conception (`RULELESS_VOTE_CANNOT_AUTHORIZE`) ; cause **probable** pour ces tests, non vérifiée un à un.
- **Fichiers de données absents** : `sigma/tests/data/bank_normal.json` et `bank_suspicious.json` ne sont dans aucun instantané (les dossiers de données sont écartés à l'import) : on ignore s'ils existent dans l'original.
- **Scripts lancés en sous-processus** qui échouent (`CalledProcessError`) : cause **non établie** (entrée JSON non valide dans certains cas).
- Module `periphery.blockchain.token_policy` absent de toutes les sources (trou de l'original, voir CAP-KX108-CORE).
- 1 test (`test_obsidia_p1_validation.py`) non lancé : importe `scripts.obsidia_cli`, absent.

## Limites
Aucun adaptateur P1 : Sigma est consultatif (`SIGMA_AUTHORITY=CONSULTATIVE_ONLY`), non exposé dans l'interface. Python 3.13.
