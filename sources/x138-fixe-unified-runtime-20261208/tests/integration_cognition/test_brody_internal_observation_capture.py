"""Real offline acquisition; outputs are not B8 attestations."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import hashlib,json,os
from periphery.blockchain import oracle_freshness_gate as oracle

def test_capture_oracle_two_thresholds(monkeypatch):
    instant=datetime(2026,1,1,tzinfo=timezone.utc)
    class Clock(datetime):
        @classmethod
        def now(cls,tz=None):return instant
    runs=[]
    with monkeypatch.context() as patch:
        patch.setattr(oracle,'datetime',Clock)
        for threshold in (302,300):
            inputs={'oracle_id':'local:observation:oracle','last_update_iso':(instant-timedelta(seconds=301)).isoformat(),'threshold_seconds':threshold}
            runs.append({'inputs':inputs,'output':oracle.evaluate_oracle_freshness(**inputs).to_dict()})
    assert [r['output']['gate'] for r in runs]==['ALLOW','HOLD']
    assert all(r['output']['data_age_seconds']==301 for r in runs)
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    serialize=lambda x:json.dumps(x,sort_keys=True,ensure_ascii=False).encode('utf-8')
    sha=lambda x:hashlib.sha256(x).hexdigest()
    clock={'fixed':True,'iso':instant.isoformat()}
    trace={'schema':'BRODY_INTERNAL_OBSERVATION_TRACE_V1','clock':clock,'runs':runs}
    (a/'ACQUIRED_TRACE.json').write_bytes(serialize(trace))
    source=Path(oracle.__file__)
    observation={'schema':'BRODY_INTERNAL_OBSERVATION_V1','mechanism':'evaluate_oracle_freshness',
      'code_sha256':sha(source.read_bytes()),'test_identity':str(Path(__file__).resolve())+'::test_capture_oracle_two_thresholds',
      'clock':clock,'variable':'threshold_seconds','scope':'oracle_freshness:fixed_clock:two_thresholds',
      'runs':runs,'trace_sha256':sha(serialize(trace)),'provenance':'OFFLINE_CONTRACT_TEST'}
    (a/'ACQUIRED_OBSERVATION.json').write_bytes(serialize(observation))
    (a/'ACQUISITION_TEST_PIN.json').write_bytes(serialize({'test_path':str(Path(__file__).resolve()),
      'test_sha256':sha(Path(__file__).read_bytes()),'test_function':'test_capture_oracle_two_thresholds'}))
