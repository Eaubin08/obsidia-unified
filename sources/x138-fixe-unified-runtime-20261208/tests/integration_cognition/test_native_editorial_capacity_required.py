"""Required capability checks, deliberately separate from harness controls.

A failing check is an unmet editorial requirement, not a governance bypass or
a fabricated success. These checks are NOT xfailed or weakened to close the lot.
"""
import json,os
from pathlib import Path
import pytest
from tests.integration_cognition.native_editorial_capacity_support import probe_brief


@pytest.fixture(scope='module')
def observation():
    report=probe_brief()
    (Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])/'required_observation.json').write_text(
        json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    return report


def test_level_a_editorial_brief_completely_understood(observation):
    assert observation['call_errors']==[]
    assert observation['comprehension']['fully_understood'], 'LEVEL_A_PARTIAL: intent found but editorial subject/audience/format not established'


def test_level_b_native_propositions_and_editorial_plan(observation):
    assert observation['composition']['selection_proven'] and observation['composition']['planning_proven'], 'LEVEL_B_MISSING: no native proposition-selection or editorial plan exposed'


def test_level_c_original_brody_draft_and_studio_artifact(observation):
    assert observation['composition']['draft_artifacts'], 'LEVEL_C_MISSING: actual native outputs contain no editorial draft artifact'
    assert observation['original_draft_proven'] and observation['studio_contract_compatible'] is True, 'LEVEL_C_MISSING: no proven original draft artifact; no POST wrapper manufactured'
