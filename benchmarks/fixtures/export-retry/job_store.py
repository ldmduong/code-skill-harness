from dataclasses import asdict, dataclass


@dataclass
class Job:
    job_id: str
    status: str = "queued"
    attempt: int = 0
    output: str | None = None


class JobStore:
    def __init__(self, snapshot: list[dict] | None = None):
        self.jobs = {}
        for row in snapshot or []:
            job = Job(**row)
            self.jobs[job.job_id] = job

    def enqueue(self, job_id: str) -> bool:
        if job_id in self.jobs:
            return False
        self.jobs[job_id] = Job(job_id)
        return True

    def start(self, job_id: str) -> dict | None:
        job = self.jobs.get(job_id)
        if job is None or job.status != "queued":
            return None
        job.attempt += 1
        job.status = "running"
        return {"job_id": job_id, "attempt": job.attempt}

    def retry(self, job_id: str) -> bool:
        job = self.jobs.get(job_id)
        if job is None or job.status not in {"running", "failed"}:
            return False
        job.status = "queued"
        return True

    def finish(self, job_id: str, ok: bool, output: str | None) -> bool:
        job = self.jobs.get(job_id)
        if job is None or job.status != "running":
            return False
        job.status = "succeeded" if ok else "failed"
        job.output = output
        return True

    def snapshot(self) -> list[dict]:
        return [asdict(job) for job in self.jobs.values()]
