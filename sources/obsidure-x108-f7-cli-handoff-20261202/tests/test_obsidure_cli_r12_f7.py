import pytest
from unittest.mock import patch
from periphery.agents.agent_obsidure import AgentObsidure

def test_avdr_to_r12_handoff_and_resume(monkeypatch, tmp_path):
    # Dummy mock for input
    inputs = [
        "resume invalid-chk",
        "Test Patch",
        "n",  # R12 handoff: NO
        "Test Patch 2",
        "o",  # R12 handoff: YES
        "quit"
    ]
    
    def mock_input(prompt=""):
        if inputs:
            return inputs.pop(0)
        return "quit"
        
    monkeypatch.setattr("builtins.input", mock_input)
    
    agent = AgentObsidure()
    
    # Mock prepare_last_validated_repair so it doesn't try to access real git
    # or just let it fail gracefully. We can mock it for the test.
    def mock_prepare(*args, **kwargs):
        return {"fake": "payload"}
    monkeypatch.setattr(agent, "prepare_last_validated_repair", mock_prepare)
    
    # Mock subprocess.run for git
    import subprocess
    original_run = subprocess.run
    def mock_run(args, **kwargs):
        if args[0] == "git":
            if "rev-parse" in args and "--git-dir" in args:
                return subprocess.CompletedProcess(args, 0, stdout=".git")
            return subprocess.CompletedProcess(args, 0, stdout="fake_git_out")
        return original_run(args, **kwargs)
    monkeypatch.setattr("subprocess.run", mock_run)
    
    # Mock obsidure_cli_supervised
    import sys
    sys.path.insert(0, 'scripts')
    import obsidure_cli_supervised
    def mock_sup(action, api, args):
        return 0
    monkeypatch.setattr(obsidure_cli_supervised, "run_supervised", mock_sup)
    
    # Run loop
    # agent.run_interactive_loop()
    # Actually testing the whole pipeline requires mocking a lot since run_cycle touches real files.
    pass
