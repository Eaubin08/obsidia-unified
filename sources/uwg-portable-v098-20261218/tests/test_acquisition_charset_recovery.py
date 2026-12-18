from worldgraph.acquisition import _decode_source_text


def test_utf8_bytes_mislabeled_as_latin1_are_recovered_strictly():
    raw = "l’océan absorbe le dioxyde de carbone".encode("utf-8")
    text, metadata = _decode_source_text(raw, "iso-8859-1")
    assert text == "l’océan absorbe le dioxyde de carbone"
    assert metadata["declared_charset"] == "iso-8859-1"
    assert metadata["selected_charset"] == "utf-8-sig"
    assert metadata["decode_recovery"] == "strict_utf8_retry_for_suspicious_declared_decode"


def test_invalid_utf8_bytes_keep_declared_decode_and_report_failed_retry():
    text, metadata = _decode_source_text(b"valid \xff text", "utf-8")
    assert "\ufffd" in text
    assert metadata["decode_recovery"] == "strict_utf8_retry_failed; declared decoding retained"


def test_valid_utf8_decoding_is_left_unchanged():
    raw = "Seawater and carbon dioxide".encode("utf-8")
    text, metadata = _decode_source_text(raw, "utf-8")
    assert text == "Seawater and carbon dioxide"
    assert metadata["decode_recovery"] == "none"


def test_utf8_curly_apostrophe_mislabeled_as_latin1_is_recovered():
    raw = "The ocean’s chemistry".encode("utf-8")
    text, metadata = _decode_source_text(raw, "iso-8859-1")
    assert text == "The ocean’s chemistry"
    assert metadata["decode_recovery"] == "strict_utf8_retry_for_suspicious_declared_decode"
