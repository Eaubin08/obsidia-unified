# capabilities/

Une capacité = un dossier `CAP-XXX-NN_nom/` avec :
- `PROVENANCE.md` : d'où elle vient (source, branche, empreinte du manifeste) ;
- le code retenu, sans doublon d'un autre moteur ;
- `adapter_p1.py` : l'adaptateur vers P1 (jamais de contournement de KX108) ;
- `tests/` : les tests qui prouvent qu'elle fonctionne.

Rien n'entre ici sans passer la liste de `POLICY.md`.
