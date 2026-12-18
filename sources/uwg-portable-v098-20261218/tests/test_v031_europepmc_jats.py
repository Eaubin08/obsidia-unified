from worldgraph.source_interpreters import interpret_provider_payload


def test_europepmc_fulltext_jats_extracts_sections_equations_variables_and_license():
    xml = """<?xml version='1.0' encoding='UTF-8'?>
    <article xmlns:xlink='http://www.w3.org/1999/xlink'>
      <front><article-meta>
        <article-id pub-id-type='pmc'>PMC1234567</article-id>
        <article-id pub-id-type='doi'>10.1234/example.1</article-id>
        <title-group><article-title>Mechanistic <italic>model</italic></article-title></title-group>
        <permissions><license xlink:href='http://creativecommons.org/licenses/by/4.0/'/></permissions>
        <abstract><p>A source-attributed abstract with an explicit condition.</p></abstract>
      </article-meta></front>
      <body><sec><title>Methods</title>
        <p>Under constant temperature, energy follows the explicit relation.</p>
        <disp-formula><tex-math>E = m*c^2</tex-math></disp-formula>
        <table-wrap><table><tr><th>Quantity</th><th>Unit</th></tr><tr><td>Energy</td><td>joule</td></tr></table></table-wrap>
      </sec></body>
    </article>"""
    result = interpret_provider_payload(
        "Europe PMC", {}, {"id": "source:oa", "title": "OA article"},
        "physics", raw_source_text=xml,
    )

    assert result["result"].schema_id == "europepmc.fulltext-jats.v1"
    assert result["result"].counts["section_segments"] == 1
    assert result["result"].counts["equation_segments"] == 1
    assert result["result"].counts["table_segments"] == 1
    assert result["result"].counts["cc_license_link_count"] == 1
    equations = [item["record"] for item in result["records"] if item["kind"] == "mathematical_expression"]
    variables = [item["record"] for item in result["records"] if item["kind"] == "scientific_variable"]
    assert len(equations) == 1
    assert equations[0].context["raw_article_persisted"] is False
    assert {item["symbol"] for item in variables}.issuperset({"E", "m", "c"})
    assert any(item.origin_type == "creative_commons_license" for item in result["origins"])
    assert any(item["text_role"] == "body_section" for item in result["semantic_text"])


def test_europepmc_non_cc_by_fulltext_remains_fact_reference_only():
    xml = """<article xmlns:xlink='http://www.w3.org/1999/xlink'><front><article-meta>
      <article-id pub-id-type='pmc'>PMC1234567</article-id><title-group><article-title>Restricted article</article-title></title-group>
      <permissions><license xlink:href='https://creativecommons.org/licenses/by-nc/4.0/'/></permissions>
      <abstract><p>This text must not enter the analyzer.</p></abstract></article-meta></front>
      <body><sec><p>Restricted full text.</p><disp-formula>x=2</disp-formula></sec></body></article>"""
    result = interpret_provider_payload("Europe PMC", {}, {"id": "source:restricted"}, "science", raw_source_text=xml)
    assert result["result"].status == "FACT_REFERENCE_ONLY"
    assert result["semantic_text"] == []
    assert not any(item["kind"] == "mathematical_expression" for item in result["records"])
    assert result["result"].counts["full_text_exposed_to_analyzer"] == 0


def test_europepmc_article_specific_cc_by_evidence_can_authorize_missing_jats_license_link():
    xml = """<article><front><article-meta><article-id pub-id-type='pmc'>PMC1234567</article-id>
      <title-group><article-title>Licensed source</article-title></title-group>
      <abstract><p>A source-attributed abstract.</p></abstract></article-meta></front></article>"""
    source = {"id": "source:license-evidence", "metadata": {"source_policy": {
        "article_license_verification": {"verification_status": "verified", "article_id": "PMC1234567",
            "license_uri": "https://creativecommons.org/licenses/by/4.0/",
            "evidence_uri": "https://pmc.ncbi.nlm.nih.gov/articles/PMC1234567/"}}}}
    result = interpret_provider_payload("Europe PMC", {}, source, "science", raw_source_text=xml)
    assert result["result"].status == "interpreted"
    assert result["result"].counts["cc_by_authorized"] == 1
    assert any(item.origin_type == "article_license_evidence" for item in result["origins"])
