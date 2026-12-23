"""Parallel evidence collection and a deterministic release gate."""
import asyncio
from dataclasses import asdict, dataclass

CASES = {
    "Routine release": (0.2, True, "ok"),
    "High error rate": (4.5, True, "ok"),
    "Missing approval": (0.1, False, "ok"),
    "Transient timeout": (0.5, True, "retry"),
    "Unavailable metrics": (0.5, True, "offline"),
}


@dataclass(frozen=True)
class Finding:
    source: str
    status: str
    evidence: str
    attempts: int


async def metrics(rate):
    await asyncio.sleep(0)
    if not 0 <= rate <= 100:
        raise ValueError("Invalid percentage")
    return rate < 1, f"Error rate {rate}% (limit below 1%)"


async def approvals(approved):
    await asyncio.sleep(0)
    return approved is True, "Recorded" if approved is True else "Missing"


async def worker(name, task, timeout=0.2):
    for attempt in (1, 2):
        try:
            ok, evidence = await asyncio.wait_for(task(attempt), timeout)
            return Finding(name, "pass" if ok else "block", evidence, attempt)
        except (asyncio.TimeoutError, ConnectionError):
            if attempt == 2:
                return Finding(name, "unknown", "No response", attempt)
            await asyncio.sleep(0.01)
        except ValueError:
            return Finding(name, "unknown", "Invalid input", attempt)


async def review(rate, approved, mode):
    async def fetch(attempt):
        if mode == "offline" or (mode == "retry" and attempt == 1):
            raise asyncio.TimeoutError
        return await metrics(rate)

    findings = await asyncio.gather(worker("metrics", fetch),
                                    worker("change record", lambda _: approvals(approved)))
    states = {item.status for item in findings}
    decision = "hold" if "block" in states else "escalate" if "unknown" in states else "ready"
    return {"decision": decision, "findings": [asdict(item) for item in findings]}


def run(case):
    return asyncio.run(review(*CASES[case]))
