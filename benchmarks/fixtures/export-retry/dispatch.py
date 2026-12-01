from job_store import JobStore
from receipt import decode


class ExportService:
    def __init__(self, snapshot: list[dict] | None = None):
        self.store = JobStore(snapshot)

    def enqueue(self, job_id: str) -> bool:
        return self.store.enqueue(job_id)

    def start(self, job_id: str) -> dict | None:
        return self.store.start(job_id)

    def retry(self, job_id: str) -> bool:
        return self.store.retry(job_id)

    def receive(self, payload: dict[str, object]) -> bool:
        receipt = decode(payload)
        if receipt is None:
            return False
        return self.store.finish(receipt.job_id, receipt.ok, receipt.output)

    def snapshot(self) -> list[dict]:
        return self.store.snapshot()
