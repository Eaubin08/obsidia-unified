# Doctrine de construction — V0.1

## Invariants structurels

1. Un dépôt physique autonome.
2. Un runtime central.
3. Une entrée canonique : `python -m worldgraph` (cible, non implémentation confirmée).
4. Un orchestrateur et un registre de capacités.
5. Contrats, identifiants, provenance et statuts communs.
6. Capacités spécialisées internes, sans moteur concurrent.
7. Mémoire native unique via une passerelle ; aucune duplication injustifiée.
8. Graphe de connaissances transversal, non catalogue documentaire.
9. Interface publique versionnée pour consommateurs futurs.
10. Fonctionnement initial sans démarrage d'Obsidia.

## Autorité

Le runtime propose, explore et synthétise. Les mécanismes de vérification distinguent proposition et résultat établi. La revue humaine peut orienter. Aucun raccordement actuel à KX108 n'est présumé ; son autorité demeure inchangée dans l'architecture Obsidia.

## Gouvernance des sources

Lecture extérieure autorisée et contrôlée ; sources initialement listées ; contenu externe traité comme donnée non fiable ; provenance préservée ; droits d'accès respectés. Aucun contenu intégral ou données sensibles publiés automatiquement.

## Public aujourd'hui, privé ultérieurement

Pendant la visibilité publique : pas de clés, secrets, données personnelles, code privé, archives internes ou composants natifs dont la publication n'est pas autorisée. Un changement ultérieur de visibilité ne révoque pas les copies anciennes.

## Méthode de construction

Implémenter par familles intégrées au runtime, puis effectuer la campagne globale de tests en fin de passe. Les garde-fous minimaux de sécurité et d'intégrité restent actifs pendant la construction. Aucun `PASS` déclaratif, aucun faux mécanisme natif, aucune promotion sans preuve.

`FREEZE=HOLD` et `RELEASE=HOLD` tant que la validation réelle n'est pas obtenue.
