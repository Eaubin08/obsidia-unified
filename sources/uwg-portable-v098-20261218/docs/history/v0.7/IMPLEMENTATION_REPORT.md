# Universal World Graph — rapport d'implémentation V0.7

**Version :** 0.7.0 · **Freeze :** HOLD · **Release :** HOLD · **KX108 authority :** unchanged

## Résultat

La passe ajoute une couche déterministe d'alignement sémantique et de normalisation des affirmations au graphe et au runtime existants. Les identités proposées restent candidates; aucune fusion, promotion épistémique ou résolution automatique n'est effectuée. Les affirmations peuvent inclure sujet candidat, propriété, valeur/unité d'origine, normalisation, période, contexte, conditions, localisation, extrait justificatif, provenance et statut.

Capacités livrées : conversion prudente des unités prises en charge (dont température affine), vérification dimensionnelle, comparaison contextualisée, extraction de mesures ciblées, alignement d'affirmations/concepts, confrontation d'affirmations persistées avec une nouvelle acquisition, proposition de révision conservant l'ancienne représentation, accès à l'historique de révision, synthèse confrontée et façades CLI/Python/HTTP versionnées. L'HTTP demeure optionnel et loopback seulement.

Le parcours réseau a consulté quatre pages publiques en lecture seule : NIST CODATA, BIPM, NASA NSSDC et USGS NSHMP. Il a produit un accord candidat NIST/BIPM sur la vitesse de la lumière et une différence de contexte NASA/USGS entre rayon équatorial et rayon moyen authalique. Aucune contradiction factuelle réelle n'a été observée dans cette acquisition; aucun désaccord n'est revendiqué.

La comparaison BASELINE/ENRICHED est un essai synthétique étroit: une graine à 100 °C est réutilisée pour aligner 373,15 K. Le scénario enrichi obtient un candidat d'accord correct; la baseline sans assertion préalable ne propose rien. Les deux réalisent une acquisition locale du même fichier cible. Cela démontre ce comportement d'alignement ciblé, pas un gain général d'exactitude.

## Validation observée

- Suite standard: **65 passés, 1 ignoré** (test réseau opt-in).
- Suite avec réseau opt-in: **66 passés**.
- Compilation Python: réussie.
- `pip check`: aucune dépendance cassée.
- Démonstrateur réseau V0.7: 4/4 sources récupérées, 4 affirmations, 1 accord candidat, 1 différence contextuelle, redémarrage vérifié.
- Démonstrateur cumulatif: baseline 0 candidat correct; enrichi 1/1 candidat correct; 0 faux positif; mêmes 1 acquisition; 2 affirmations relues après redémarrage.
- `git diff --check`: réussi.

## Limites

L'extracteur de mesures est déterministe et ciblé; ce n'est pas une compréhension ouverte générale. L'indépendance des sources est seulement une candidate fondée sur groupes déclarés distincts, non une indépendance prouvée. Les conditions de licence item par item n'ont pas été auditées. Le jeu cumulatif est synthétique et trop petit pour estimer une précision/rappel généralisable. Les sources live n'ont pas fourni de contradiction factuelle réelle. La tolérance par défaut n'est qu'une epsilon de conversion flottante, non une incertitude expérimentale.

## Fichiers principaux

Voir `CAPABILITY_MATRIX.md`, `SEMANTIC_ALIGNMENT_REPORT.md`, `MULTISOURCE_CONFRONTATION_REPORT.md`, `REVISION_HISTORY_REPORT.md`, `CUMULATIVE_UNDERSTANDING_REPORT.md` et `FINAL_TEST_RESULTS.md`. Les sources complètes, empreintes, extraits et identifiants sont dans `artifacts/v07_live_confrontation.json`; l'évaluation synthétique est dans `artifacts/v07_cumulative_alignment.json`.
