"""V0.9 doctrinal catalog and open-ended exploration on the canonical graph.

Historical descriptions are represented as sourced method records, not as claims
that the historical mechanisms were implemented or empirically validated.
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, MethodRecord, SourceRecord, ExplorationPath, ExplorationStep, stable_identifier, utc_now

DIRECTOR_HASH = "1a556146c5a883cc9f9cd467a7c70679e76708aeafab5c504b485fbd0b8c8631"
RECIPROCITY_HASH = "cb4729637e7ed0ed509bb33d8e2909376529e3533741d54e019e6bd007b4c1d2"
METHOD_MAP_HASH = "936b420d0049dd33dcfc9f31f4578065ceb42c5f9298907d6bdd47db6809e304"
ANTI_REPORT_HASH = "3b18f16e7dae857175ebf2cdddc2254e62be4f4aa5c6a9956afdfba2febf6fc0"
AVDR_HASH = "1915f550ec250cb1933cd826ebdb52b8da8486e05f4cd6c32567666ef90d848a"
AVDR_REVIEW_HASH = "16913c81be9dd53d508d6de159409de45d178fcd267c31cb0a6a86cd930dafd3"

DIMENSIONS = [
    ("Objectif", "Quelle finalité cherche-t-on réellement ?"),
    ("Questionnement", "Les questions posées conduisent-elles vers cette finalité ?"),
    ("Angle", "Existe-t-il une autre perspective ou représentation ?"),
    ("Étage", "Le blocage est-il au bon niveau de structure ou d’abstraction ?"),
    ("Méthode", "La démarche actuelle convient-elle au problème ?"),
    ("Outils", "Les instruments permettent-ils les opérations nécessaires ?"),
    ("Échelle", "La granularité ou la précision choisie sont-elles adaptées ?"),
    ("Lois et structures", "Quelles règles régissent effectivement ce domaine ?"),
    ("Langage et représentation", "Les représentations décrivent-elles correctement le même objet ?"),
    ("Ressources", "Quels moyens, délais, énergies ou coûts sont nécessaires ?"),
    ("Contraintes", "Quelles conditions sont permises, interdites ou impossibles ?"),
    ("Informations", "Que sait-on, que suppose-t-on et que manque-t-il ?"),
    ("Dépendances", "Quelles conditions restent nécessaires pour conclure ?"),
    ("Temporalité", "Quand observer, intervenir, attendre ou réexaminer ?"),
    ("Vérification", "Quelles observations ou preuves indépendantes confirment le résultat ?"),
]

METHODS = [
    {"label":"Réciprocité", "domain":"exploration transversale; origine rapportée en mathématiques", "principle":"Quand la voie directe résiste, examiner l’inconnue, l’autre extrémité et les transformations qui permettent de reconstruire un chemin.", "steps":["Fixer la relation orientée et son contexte.","Interroger l’extrémité opposée.","Énumérer les transformations inverses réellement définies.","Comparer conditions et résultats sans supposer la symétrie."], "assumptions":["La relation ou transformation inverse doit être définie dans le domaine."], "limitations":["La navigation inverse ne garantit pas la réversibilité.","Le récit d’origine est une source historique, pas une preuve d’efficacité universelle."], "hash":RECIPROCITY_HASH, "status":"historical_method_description"},
    {"label":"Balance exponentielle", "domain":"calcul mathématique (origine rapportée)", "principle":"Représentation de prendre, rendre et équilibrer des éléments; visait à simplifier des calculs longs, notamment puissances et exponentielles.", "steps":["Représenter les termes et transformations des deux côtés.","Appliquer une transformation admissible et conserver l’équivalence.","Réintroduire ou corriger les facteurs nécessaires.","Vérifier formellement chaque étape."], "assumptions":["Chaque transformation algébrique doit préserver l’équivalence sous ses conditions."], "limitations":["L’archive ne spécifie pas un algorithme général complet ni un gain de vitesse mesuré.","Ne pas réduire l’identité à une opération algébrique isolée."], "hash":RECIPROCITY_HASH, "status":"historical_method_description"},
    {"label":"Inférence fractale", "domain":"exploration multi-échelle et multi-représentation", "principle":"Examiner les relations entre concepts, représentations, structures et échelles; un rapprochement ouvre une piste mais ne prouve pas une équivalence.", "steps":["Décrire la structure source et son contexte.","Choisir une autre échelle ou représentation explicite.","Comparer relations conservées, modifiées et perdues.","Formuler une correspondance candidate avec conditions."], "assumptions":["Les structures comparées et leurs échelles sont identifiables."], "limitations":["Similarité structurelle n’implique pas identité ni invariance."], "hash":DIRECTOR_HASH, "status":"design_method"},
    {"label":"Ouroboros — mémoire de recherche", "domain":"exploration", "principle":"Conserver voies, dépendances, résidus, hypothèses, obstacles, retours et résultats établis afin de reprendre ou comparer les recherches.", "steps":["Enregistrer objectif et contexte.","Tracer les voies, étapes, dépendances et sources.","Conserver résultats et résidus, y compris les pistes rejetées.","Permettre reprise et comparaison."], "assumptions":["Les traces doivent référencer des représentations persistantes."], "limitations":["Historique utile ne signifie pas validation épistémique."], "hash":DIRECTOR_HASH, "status":"design_method"},
    {"label":"Anti-Ouroboros V1 — contrôle mathématique des dépendances", "domain":"preuves et recherches mathématiques", "principle":"Examiner les dépendances d’une preuve, les conditions ouvertes, la circularité par rapport à la conclusion et la progression par obstacles levés.", "steps":["Définir l’énoncé cible et critères mathématiques.","Tracer les dépendances de chaque étape.","Distinguer preuve conditionnelle, hypothèse et résultat démontré.","Vérifier que la conclusion ne justifie pas circulairement une prémisse."], "assumptions":["La portée originale reste celle de la preuve mathématique."], "limitations":["L’extension à d’autres domaines est une conception distincte et doit suivre leurs critères."], "hash":ANTI_REPORT_HASH, "status":"historical_protocol_description"},
    {"label":"Anti-Ouroboros — extension transversale UWG", "domain":"exploration multi-domaines", "principle":"Examiner si une exploration progresse vers sa finalité, si ses preuves sont dépendantes, si elle répète un chemin ou rencontre un obstacle récurrent.", "steps":["Relier objectif, étapes, hypothèses, preuves et obstacles.","Examiner dépendances et sources communes.","Distinguer cycle réel du monde d’auto-justification cognitive.","Proposer une réorientation ou intervention humaine avec raisons."], "assumptions":["Diagnostic contextuel; critères de progression propres au domaine."], "limitations":["Conception d’extension, non un protocole transversal historiquement validé."], "hash":DIRECTOR_HASH, "status":"design_method"},
    {"label":"ARS — Arborescence réflexive symbolique", "domain":"représentation symbolique", "principle":"Le registre historique distingue ARS comme structure portant des couches symboliques.", "steps":[], "assumptions":[], "limitations":["La définition opératoire détaillée n’est pas récupérée dans l’archive fournie; ne pas simuler un moteur ARS."], "hash":METHOD_MAP_HASH, "status":"historical_concept_specification_incomplete"},
    {"label":"ARD — Arborescence résonante dynamique", "domain":"représentation contextuelle évolutive", "principle":"Le registre historique distingue ARD comme structure portant l’évolution contextuelle.", "steps":[], "assumptions":[], "limitations":["La définition opératoire détaillée n’est pas récupérée dans l’archive fournie; ne pas simuler un moteur ARD."], "hash":METHOD_MAP_HASH, "status":"historical_concept_specification_incomplete"},
    {"label":"Fil cognitif multibranche / carte mentale holographique", "domain":"mémoire structurale", "principle":"Description historique de chemins de raisonnement et mémoire distincts, bulles, nœuds, nuages de points, jonctions et validation avant mémorisation.", "steps":[], "assumptions":[], "limitations":["Description classée concept/proposition; pas une mémoire dimensionnelle opérationnelle attestée."], "hash":METHOD_MAP_HASH, "status":"historical_concept_specification_incomplete"},
    {"label":"Stigmergie fourmis / signalisation abeilles", "domain":"coordination distribuée bio-inspirée", "principle":"Inspirations historiques de coordination par signaux collectifs, stigmergie, auto-régulation et mémoire collective.", "steps":[], "assumptions":[], "limitations":["Inspiration citée, pas de simulation biologique ni algorithme UWG validé dans les sources."], "hash":METHOD_MAP_HASH, "status":"historical_inspiration"},
    {"label":"Catalyseur Fractal — cinq Katas", "domain":"questionnement et conduite de recherche", "principle":"Compression Fractale; Angle Mort; Déplacement de Cadre; Provocation Fertile; Ouverture Catalytique.", "steps":["Mobiliser un kata pertinent à l’obstacle plutôt qu’une séquence obligatoire."], "assumptions":[], "limitations":["Manuel de gestes cognitifs décrit; essais comparatifs non attestés dans la carte historique."], "hash":METHOD_MAP_HASH, "status":"historical_concept"},
    {"label":"AVDR", "domain":"évaluation cognitive et révision", "principle":"Famille de propositions historiques d’auto-évaluation, feedback et traçabilité; variantes incompatibles doivent rester distinctes.", "steps":[], "assumptions":[], "limitations":["La déclaration d’intention et la revue scientifique présentent une architecture proposée; elles ne démontrent pas un moteur opérationnel ni les revendications comparatives."], "hash":AVDR_HASH, "status":"historical_proposal"},
    {"label":"Continuum — protocole de succession d’états", "domain":"mémoire logique et contextuelle", "principle":"À chaque action, créer un nœud de contexte structuré, le conserver, le réactiver, le réguler et le relier au suivant.", "steps":["Créer une représentation contextuelle de l’action.","La conserver et la relier à l’état suivant.","Réactiver ou réguler les états utiles."], "assumptions":["La carte historique distingue le protocole complet de prototypes réduits."], "limitations":["Le document source original du protocole n’est pas inclus dans l’archive; description secondaire seulement."], "hash":METHOD_MAP_HASH, "status":"historical_protocol_description"},
    {"label":"Nuages de points — représentation mémoire", "domain":"mémoire structurale et représentations", "principle":"Représenter de multiples nœuds/éléments et leurs proximités dans le cadre multibranche/holographique décrit par la carte historique.", "steps":[], "assumptions":[], "limitations":["Aucun schéma des dimensions, métrique de distance, algorithme de projection ou artefact exécutable n’est fourni dans le corpus."], "hash":METHOD_MAP_HASH, "status":"historical_concept_specification_incomplete"},
    {"label":"Balance mathématique réversible", "domain":"algèbre symbolique", "principle":"Transformation algébrique conservant les facteurs par réintroduction/correction, distinguée de la variante Pareto dans la carte historique.", "steps":["Énoncer l’égalité et les conditions du domaine.","Appliquer une transformation d’équivalence.","Réintroduire ou corriger les facteurs perdus.","Vérifier formellement l’équivalence."], "assumptions":["Chaque étape est justifiée par une règle algébrique valide."], "limitations":["P documentaire; aucune vitesse chiffrée et aucun moteur récupérable ne sont fournis par l’archive."], "hash":METHOD_MAP_HASH, "status":"historical_method_description"},
]

METHOD_LINKS = [
    ("Réciprocité","Balance exponentielle","HISTORICAL_DEVELOPMENT_REPORTED","Le récit situe la balance comme prolongement d’une représentation de prendre/rendre; filiation rapportée, pas validation mathématique."),
    ("Balance exponentielle","Inférence fractale","HISTORICAL_DEVELOPMENT_REPORTED","Le récit rapporte un élargissement successif vers symbolique et fractal; variantes historiques non fusionnées."),
    ("Ouroboros — mémoire de recherche","Anti-Ouroboros V1 — contrôle mathématique des dépendances","COMPLEMENTARY_RESPONSIBILITIES","Mémoire des voies et contrôle de fermeture des dépendances."),
    ("Inférence fractale","Catalyseur Fractal — cinq Katas","RELATED_EXPLORATION_PRACTICES","Liens d’exploration candidats; ne pas inférer identité."),
    ("ARS — Arborescence réflexive symbolique","ARD — Arborescence résonante dynamique","DISTINCT_BUT_ARTICULATED","ARS couches symboliques; ARD évolution contextuelle selon la carte historique."),
    ("Stigmergie fourmis / signalisation abeilles","Ouroboros — mémoire de recherche","INSPIRATION_ONLY","La signalisation collective est une inspiration possible, pas une implémentation équivalente."),
    ("Inférence fractale","Continuum — protocole de succession d’états","RELATED_MULTISCALE_MEMORY_DESIGN","Lien documentaire de mémoire contextuelle/évolutive; ne prouve pas une filiation d’implémentation."),
    ("Balance exponentielle","Balance mathématique réversible","DISTINCT_METHOD_RECORD","La carte historique distingue les balances; ne pas amalgamer les variantes."),
]


def install_doctrine_capabilities(engine, registry):
    source_hashes={"uwg_director_v1.docx":DIRECTOR_HASH,"reciprocity_origin.md":RECIPROCITY_HASH,"historical_methods_map.md":METHOD_MAP_HASH,"anti_ouroboros_integral_report.docx":ANTI_REPORT_HASH,"avdr_intention.docx":AVDR_HASH,"avdr_scientific_review.docx":AVDR_REVIEW_HASH}
    source_labels={DIRECTOR_HASH:"UNIVERSAL_WORLD_GRAPH_PROTOCOLE_DIRECTION_V1.docx",RECIPROCITY_HASH:"compte_rendu_origine_reciprocite_etienne.md",METHOD_MAP_HASH:"CARTE_METHODES_DOMAINES_HISTORIQUES_2025_FEV2026.md",ANTI_REPORT_HASH:"RAPPORT_INTEGRAL_OBSIDIA_ANTI_OUROBOROS_20261128.docx",AVDR_HASH:"DECLARATION_INTENTION_RETROACTIVE_PROTOCOLE_AVDR_2025.docx",AVDR_REVIEW_HASH:"REVUE_SCIENTIFIQUE_AVDR_BLOC_1.docx"}
    source_ids={digest:stable_identifier("uwg.doctrine.archive.source.v0.9",digest) for digest in source_labels}

    def materialize(ctx, payload):
        created=[]
        for digest,title in source_labels.items():
            source_id=source_ids[digest]
            if not ctx.store.get_node(source_id):
                source=SourceRecord(id=source_id,uri=f"archive://uwg-anti-ouroboros-2026-12-01/sha256/{digest}",media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document" if title.endswith(".docx") else "text/markdown",title=title,content_hash=digest,allowed=False,status="reference_only",source_type="provided_archive_attachment",provenance_status="locally_verified_hash",extraction_status="reference_metadata_only",metadata={"archive":"UWG_Anti_Ouroboros_GMAIL_SOURCES_2026-12-01.zip","source_content_copied":False,"sha256_manifest_verified":True,"not_an_external_fetchable_uri":True},access_conditions={"use":"doctrinal provenance reference only"},extraction_limits=["Source bytes and full text are not bundled in this repository."],source_role="unassessed",provenance_uncertainty=0.15)
                ctx.store.put_node(source,"doctrine_source_reference"); created.append(source_id)
        for item in METHODS:
            record=MethodRecord(id=stable_identifier("uwg.doctrine.method.v0.9",item["label"]),label=item["label"],domain=item["domain"],steps=item["steps"],preconditions=item["assumptions"],assumptions=item["assumptions"],limitations=item["limitations"],epistemic_status="candidate",uncertainty=0.25 if item["status"].startswith("historical") else 0.4,provenance_ids=[source_ids[item["hash"]]],context={"doctrine_status":item["status"],"principle":item["principle"],"archive":"UWG_Anti_Ouroboros_GMAIL_SOURCES_2026-12-01.zip","source_sha256":item["hash"],"source_hashes":source_hashes,"operational_capability_not_implied":True})
            existing=ctx.store.get_node(record.id)
            if not existing: ctx.store.put_node(record,"method"); created.append(record.id)
        for left,right,predicate,note in METHOD_LINKS:
            left_id=stable_identifier("uwg.doctrine.method.v0.9",left); right_id=stable_identifier("uwg.doctrine.method.v0.9",right)
            edge_id=stable_identifier("uwg.doctrine.method.link.v0.9",left_id,predicate,right_id)
            if not ctx.store.get_relation(edge_id):
                from .contracts import RelationRecord
                ctx.store.put_edge(RelationRecord(id=edge_id,subject_id=left_id,object_id=right_id,predicate=predicate,semantic={"description":note,"source_hash":METHOD_MAP_HASH if "ARS" in left or "fourmis" in left or "Catalyseur" in left else DIRECTOR_HASH},epistemic_status="candidate",uncertainty=0.35,context={"doctrine_relation":True,"automatic_identity":False},provenance_ids=[source_ids[DIRECTOR_HASH],source_ids[METHOD_MAP_HASH],source_ids[RECIPROCITY_HASH]]))
        dimensions=[]
        for name,question in DIMENSIONS:
            dim_id=stable_identifier("uwg.doctrine.dimension.v0.9",name)
            record={"id":dim_id,"contract_name":"ExplorationQuestionDimension","schema_version":"1.0","name":name,"question":question,"status":"design_reference","provenance_ids":[source_ids[DIRECTOR_HASH]],"context":{"optional_question_prompt":True,"mandatory_sequence":False}}
            if not ctx.store.get_node(dim_id): ctx.store.put_node(record,"exploration_dimension")
            dimensions.append(record)
        return {"methods":len(METHODS),"new_source_and_method_records":len(created),"method_links":len(METHOD_LINKS),"dimensions":dimensions,"source_sha256":source_hashes,"records_share_canonical_graph":True,"historical_implementation_claims":False}

    registry.register(CapabilityDescriptor(name="doctrine.materialize",description="Load sourced historical method descriptions and the optional question repertoire into the shared graph"),materialize)

    def dimensions(ctx,payload):
        return [{"name":name,"question":question,"provenance_id":source_ids[DIRECTOR_HASH],"source_sha256":DIRECTOR_HASH,"mandatory":False} for name,question in DIMENSIONS]
    registry.register(CapabilityDescriptor(name="doctrine.dimensions",description="Return the exact fifteen optional exploration questions from UWG Director V1"),dimensions)

    def methods(ctx,payload):
        query=str(payload.get("query","")).casefold(); domain=str(payload.get("domain","")).casefold(); limit=max(0,min(int(payload.get("limit",20)),200))
        rows=ctx.store.list_nodes("method",1000)
        terms=set((query+" "+domain).split())
        def score(item):
            text=" ".join([item.get("label",""),item.get("domain",""),item.get("result",""),str(item.get("context",{}).get("principle",""))," ".join(item.get("steps",[]))," ".join(item.get("limitations",[]))]).casefold()
            return sum(1 for term in terms if len(term)>2 and term in text)
        ranked=sorted(((score(x),x) for x in rows),key=lambda pair:(-pair[0],pair[1].get("label","")))
        return [{**item,"selection_score":n,"selection_status":"contextual_candidate" if n else "catalog_match_unscored","transfer_conditions_required":True} for n,item in ranked if n or not terms][:limit]
    registry.register(CapabilityDescriptor(name="doctrine.methods.search",description="Retrieve sourced method records and limitations from the shared graph"),methods)

    def open_paths(ctx,payload):
        exploration_id=str(payload.get("exploration_id","")); exploration=ctx.store.get_node(exploration_id)
        if not exploration or ctx.store.node_kind(exploration_id)!="exploration": raise ValueError(f"Unknown exploration: {exploration_id}")
        starts=list(dict.fromkeys(payload.get("start_record_ids",exploration.get("start_record_ids",[]))))
        for item in starts:
            if not ctx.store.get_node(item) and not ctx.store.get_relation(item): raise ValueError(f"Unknown start record: {item}")
        budget=max(1,min(int(payload.get("operation_budget",64)),10000)); depth=max(1,min(int(payload.get("max_depth",3)),100))
        directions=set(payload.get("directions",["forward","reverse"]))
        # This operation traverses existing edges only. Other V0.8 operations
        # handle explicit scale comparison and representation alternatives.
        allowed={"forward","reverse","reciprocal"}
        if not directions or not directions<=allowed: raise ValueError("directions contains unsupported exploration direction")
        frontier=[(start,0,[]) for start in starts]; seen=set(); branches=[]
        while frontier and len(branches)<budget:
            node_id,level,trail=frontier.pop(0)
            if node_id in seen or level>=depth: continue
            seen.add(node_id)
            outgoing=ctx.store.db.execute("SELECT id,source,predicate,target,payload FROM edges WHERE source=? OR target=? ORDER BY rowid DESC",(node_id,node_id)).fetchall()
            for row in outgoing:
                edge=json.loads(row[4]); forward=row[1]==node_id
                direction="forward" if forward else "reverse"
                if direction not in directions and "reciprocal" not in directions: continue
                target=row[3] if forward else row[1]
                if target==node_id or target in seen or target in trail: continue
                if ctx.store.node_kind(target) in {"source","evidence","provenance"} and payload.get("include_source_records") is not True: continue
                branch={"from_id":node_id,"to_id":target,"relation_id":row[0],"predicate":row[2] if forward else None,"direction":direction,"level":level+1,"context":edge.get("context",{}),"provenance_ids":edge.get("provenance_ids",[]),"epistemic_status":edge.get("epistemic_status","candidate")}
                branches.append(branch)
                if level+1<depth and target not in seen: frontier.append((target,level+1,[*trail,row[0]]))
                if len(branches)>=budget: break
        persisted=[]
        for branch in branches:
            path=ExplorationPath(exploration_id=exploration_id,label=f"{branch['direction']}:{branch['predicate'] or 'inverse inquiry'}",direction=branch["direction"],start_record_ids=[branch["from_id"]],end_record_ids=[branch["to_id"]],domain=exploration.get("domain","unknown"),scale=str(payload.get("scale","unspecified")),status="candidate",context={"operation":"doctrine.open_paths","level":branch["level"],"predicate":branch["predicate"],"no_conceptual_branch_cap":True},provenance_ids=branch["provenance_ids"])
            step=ExplorationStep(exploration_id=exploration_id,path_id=path.id,operation="graph_relation_traversal",direction=branch["direction"],query=exploration.get("objective",""),from_ids=[branch["from_id"]],to_ids=[branch["to_id"]],relation_ids=[branch["relation_id"]],scale=str(payload.get("scale","unspecified")),representation=str(payload.get("representation","graph")),context={"branching_policy":"relationship_and_budget_bounded","max_depth":depth,"operation_budget":budget},epistemic_status="candidate")
            ctx.store.put_node(path,"exploration_path"); ctx.store.put_node(step,"exploration_step")
            exploration.setdefault("path_ids",[]).append(path.id); exploration.setdefault("directions_explored",[]).append(branch["direction"])
            persisted.append({"path":path.model_dump(),"step":step.model_dump(),"candidate":branch})
        exploration["path_ids"]=list(dict.fromkeys(exploration.get("path_ids",[]))); exploration["directions_explored"]=list(dict.fromkeys(exploration.get("directions_explored",[]))); exploration["updated_at"]=utc_now(); ctx.store.put_node(exploration,"exploration")
        return {"exploration_id":exploration_id,"start_record_ids":starts,"branch_count":len(branches),"branches":persisted,"frontier_remaining":len(frontier),"conceptual_branch_limit":None,"execution_budget":budget,"complete_within_requested_depth":not frontier,"graph_shared":True}
    registry.register(CapabilityDescriptor(name="exploration.open_paths",description="Expand relationship-derived, persistent exploration branches under an explicit execution budget without a conceptual branch ceiling"),open_paths)

