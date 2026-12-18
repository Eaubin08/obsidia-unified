import sqlite3

def _en_nps_x73(nouns, pl=False):
    dets = ["the", "these"] if pl else ["the", "this"]
    mods = ["", "small ", "old ", "young ", "small old ", "old small ", "young small ", "old young ",
            "small young ", "young old ", "small old young ", "old young small ", "young small old "]
    return [f"{d} {m}{n}" for d in dets for m in mods for n in nouns]

def _fr_nps_x73(nouns, fem=False, pl=False):
    if pl:
        dets = ["les", "ces"]
        mods = (["", "petites ", "grandes ", "vieilles ", "petites vieilles ", "grandes petites ",
                 "vieilles grandes ", "petites grandes ", "grandes vieilles ", "vieilles petites "]
                if fem else
                ["", "petits ", "grands ", "vieux ", "petits vieux ", "grands petits ",
                 "vieux grands ", "petits grands ", "grands vieux ", "vieux petits "])
    else:
        dets = ["la", "cette"] if fem else ["le", "ce"]
        mods = (["", "petite ", "grande ", "vieille ", "petite vieille ", "grande petite ",
                 "vieille grande ", "petite grande ", "grande vieille ", "vieille petite "]
                if fem else
                ["", "petit ", "grand ", "vieux ", "petit vieux ", "grand petit ",
                 "vieux grand ", "petit grand ", "grand vieux ", "vieux petit "])
    return [f"{d} {m}{n}" for d in dets for m in mods for n in nouns]

def load_multiwords_slice(conn: sqlite3.Connection, lang: str, offset: int = 260, limit: int = 260):
    """Disjoint slice of attested 2-to-3 word purely alphabetic multiword expressions (unseen in X72)."""
    rows = conn.execute(
        """SELECT lemma, GROUP_CONCAT(DISTINCT source_id)
           FROM senses WHERE lang=? AND lemma LIKE '% %' AND length(lemma) BETWEEN 6 AND 28
           GROUP BY lemma ORDER BY lemma""",
        (lang,),
    ).fetchall()
    valid = []
    for lemma, sources in rows:
        parts = lemma.split(" ")
        if not (2 <= len(parts) <= 3):
            continue
        if any(not p.isalpha() or not p.islower() for p in parts):
            continue
        if lang == "fr" and any(p in {"ou", "et", "de"} and len(parts) == 2 for p in parts):
            continue
        valid.append((lemma, sorted(set((sources or "").split(",")))))
    sliced = valid[offset:offset + limit]
    assert len(sliced) >= 210, f"Insufficient disjoint multiwords for {lang}: {len(sliced)}"
    return sliced
