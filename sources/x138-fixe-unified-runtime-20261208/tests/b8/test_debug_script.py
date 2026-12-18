import sys
sys.path.insert(0, '.')
from tests.b8.red2_support import make_claim, make_record, snapshot, request, evaluate
from tests.b8.test_b8_structural_freshness_red import _create_verification

def test_debug(b8):
    claim1 = make_claim(b8, "d12-a4-c1")
    claim2 = make_claim(b8, "d12-a4-c2")
    v1 = _create_verification(b8, claim1)
    
    c2_ver = b8.KnowledgeRecord(claim_id=claim2.claim_id, claim_version=claim2.claim_version, record_version=2, state=b8.ClaimState("VERIFIED"), previous_record_id=None, refs=(v1.identity,))
    snap = snapshot(b8, [(claim2, c2_ver)], slot_id="slot-c")
    
    stale_rec = make_record(b8, claim1, "STALE", rv=4)
    snap = b8.SlotSnapshot(slot_id="slot", slot_revision=5, records=snap.records + (stale_rec,), applied_requests={}, claims=(claim1, claim2))
    
    v1_fresh_for_c1 = _create_verification(b8, claim1, basis_record_id=stale_rec.record_id)
    req = request(b8, claim1, stale_rec, "VERIFIED", refs=[v1_fresh_for_c1.identity])
    res = evaluate(b8, snap, req, [v1_fresh_for_c1])
    print("\nVERDICT:", res.verdict.value)
    print("REASONS:", res.receipt.reasons)
