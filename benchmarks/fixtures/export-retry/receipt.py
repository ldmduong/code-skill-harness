from dataclasses import dataclass


@dataclass(frozen=True)
class Receipt:
    job_id: str
    ok: bool
    output: str | None


def decode(payload: dict[str, object]) -> Receipt | None:
    job_id = payload.get("job_id")
    ok = payload.get("ok")
    output = payload.get("output")
    if not isinstance(job_id, str) or not isinstance(ok, bool):
        return None
    if ok and not isinstance(output, str):
        return None
    return Receipt(job_id, ok, output if ok else None)
