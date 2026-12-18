"""tests/orchestration/test_runtime_cli.py — Tests d'intégration du runtime CLI unifié Brody."""
from __future__ import annotations

from pathlib import Path
import subprocess
import sys

from brody.orchestration import BrodyConversationalPipeline, BrodyDialogueSession
from brody.runtime_cli import build_arg_parser, format_turn_trace, main, probe_voice_readiness


def test_runtime_cli_arg_parser_defaults():
    parser = build_arg_parser()
    args = parser.parse_args([])
    assert args.mode == "text"
    assert args.language == "fr"
    assert args.allow_qwen is False
    assert args.trace is False
    assert args.once is None


def test_probe_voice_readiness_returns_structured_report():
    report = probe_voice_readiness()
    assert isinstance(report.voice_ready, bool)
    assert isinstance(report.missing_dependencies, tuple)
    assert isinstance(report.notes, str) and len(report.notes) > 0


def test_pipeline_linguistic_analysis_executes_native_parser():
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession(session_id="test_ling")
    turn = pipeline.process_turn("Analyse la phrase : Paul regarde la lune", session=session)
    assert turn.status == "SUCCESS"
    assert "brody.linguistic.parse_utterance" in turn.native_modules_invoked
    assert "brody.linguistic.decipher_frame" in turn.native_modules_invoked
    assert "regarde" in turn.answer_text
    assert "lune" in turn.answer_text
    assert turn.is_qwen_recourse is False


def test_pipeline_session_continuity_recall():
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession(session_id="test_recall")
    t1 = pipeline.process_turn("Combien font 12 + 30 ?", session=session)
    assert "42" in t1.answer_text
    t2 = pipeline.process_turn("De quoi avons-nous parlé précédemment ?", session=session)
    assert t2.status == "SUCCESS"
    assert "brody.context.working_state_registry" in t2.native_modules_invoked
    assert "Combien font 12 + 30 ?" in t2.answer_text
    assert "42" in t2.answer_text


def test_runtime_cli_once_execution(capsys):
    rc = main(["--once", "Combien font 7 * 9 ?", "--trace"])
    assert rc == 0
    captured = capsys.readouterr()
    assert "63" in captured.out
    assert "[TRACE]" in captured.out
    assert "Qwen utilisé : NON" in captured.out


def test_python_m_brody_subprocess_clean_exit():
    repo_root = str(Path(__file__).resolve().parents[2])
    proc = subprocess.run(
        [sys.executable, "-m", "brody", "--once", "Bonjour Brody"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc.returncode == 0
    assert "Brody" in proc.stdout
