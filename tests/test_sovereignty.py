import asyncio, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from SOVEREIGN_PATRIOT_AUDITOR_V2 import SovereignPatriotAuditor
from dynamic_kernel import DynamicThroughputKernel, example_processor

def test_auditor_counts_watermarked(monkeypatch):
    aud = SovereignPatriotAuditor()
    ledger = {"data": {"transactions": {"edges": [
        {"node": {"id": "tx1", "tags": [{"name": "a", "value": "PATRIOT_PROTOCOL_ENFORCED"}]}},
        {"node": {"id": "tx2", "tags": [{"name": "a", "value": "noise"}]}},
    ]}}}
    monkeypatch.setattr(aud, "_fetch_ledger", lambda limit=100: ledger)
    assert aud.execute_sovereign_audit() == {"verified": 1, "total": 2, "error": None}

def test_auditor_fetch_failure_is_structured(monkeypatch):
    aud = SovereignPatriotAuditor()
    def boom(limit=100): raise RuntimeError("ledger fetch failed: URLError")
    monkeypatch.setattr(aud, "_fetch_ledger", boom)
    out = aud.execute_sovereign_audit()
    assert out["verified"] == 0 and out["error"]

def test_kernel_processes_all_items():
    async def run():
        kernel = DynamicThroughputKernel(target_latency_ms=25.0,
            min_batch_size=2, max_batch_size=100, min_concurrency=1,
            max_concurrency=4)
        seen = []
        async def proc(batch): seen.extend(batch)
        workers = await kernel.start(proc)
        for i in range(50):
            await kernel.enqueue(i)
        await kernel.stop()
        for t in workers: t.cancel()
        return seen
    assert sorted(asyncio.run(run())) == list(range(50))
    assert example_processor is not None
