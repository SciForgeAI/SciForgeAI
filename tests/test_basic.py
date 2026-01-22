from sciforgeai.core.verify import verify_answer
from sciforgeai.safety import evaluate_user_query

def test_verify_reduces_confidence_without_citations():
    vr = verify_answer("This is definitely true.", require_citations=True, citations_present=False)
    assert vr.confidence < 0.72
    assert vr.ok is False

def test_safety_allows_benign_query():
    decision, meta = evaluate_user_query("Compute MW for SMILES: CCO")
    assert decision.allowed is True
