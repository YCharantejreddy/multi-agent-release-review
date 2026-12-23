# Multi-Agent Release Review

Two asynchronous workers check a synthetic change record and an error rate in parallel. A deterministic coordinator returns a release recommendation and the evidence for each decision.

[Interactive examples](https://yanamalacharantejreddysportfoliosite.netlify.app/multi-agent-release-review.html) · [Source](app.py) · [Tests](test_app.py) · [All outputs](examples.json)

## Run locally

Python 3.11 and its standard library are sufficient for the default demo. Run from this directory.

~~~sh
python demo.py --case "Transient timeout"
python demo.py
python -m unittest -v
~~~

Alternatively run `docker compose run --rm --build demo`. The container runs the tests during build and the example command runs without network access.

## Decision flow

~~~mermaid
flowchart LR
  Change --> Metrics
  Change --> Approvals
  Metrics --> Coordinator
  Approvals --> Coordinator
  Coordinator --> Ready
  Coordinator --> Hold
  Coordinator --> Escalate
~~~

## Example output

~~~json
{
  "decision": "ready",
  "findings": [
    {
      "source": "metrics",
      "status": "pass",
      "evidence": "Error rate 0.5% (limit below 1%)",
      "attempts": 2
    },
    {
      "source": "change record",
      "status": "pass",
      "evidence": "Recorded",
      "attempts": 1
    }
  ]
}
~~~

## Design and limits

Each worker gets two attempts for timeouts or connection failures. Invalid readings skip retry. A failed check blocks release even if the other worker is unavailable. Unknown evidence otherwise escalates. Both checks must pass for a ready result. The workers use explicit rules, no language model or deployment API. The timeout scenario injects an exception and a separate test exercises a real asyncio deadline.

## Reproducibility

The suite contains 8 tests. Regenerate the scenario outputs with `python demo.py` and compare with [examples.json](examples.json). These are independent learning examples using fictional data. No employer code, client data or production credentials are required.
