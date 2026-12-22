# CAP-OBS-05 — runtime natif Obsidure (reprise du 22/12/2026)
Base : `sources/obsidure-portable-reorg-20261125/SOURCES_GIT_WORKTREES/G575_OBSIDURE_PC2_VERIFY`. 151 fichiers (empreintes dans `_copies.json`), dont 2 fichiers de données lus par les tests (`periphery/math_core/omega_space.py`, `periphery/reverse_os.py`) et `french_grammar.py` copié à la main (sha256 0f6acca22ab2…).
Contenu : décomposeur, plan, exécuteurs natifs (champ, fonction, méthode, programme) avec échec fermé, proposition de réparation, cycle de réparation, consommateurs d'état désiré, porte d'exécution C278, essais de bac à sable (modifier un fichier existant, un champ, une méthode, plusieurs étapes).
Tests rejoués : 21 fichiers, 170 réussis ; 2 mis à part (pipeline complet de Brody).
Cette capacité sait MODIFIER du code existant (champ, méthode, fonction) : c'est ce qu'Obsidure du produit P1 ne faisait pas. Elle n'est pas branchée au produit : l'exécution passe par KX108.
