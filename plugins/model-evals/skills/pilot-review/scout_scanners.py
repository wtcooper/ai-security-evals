"""pilot-review's rule scan and eval-awareness screen as Inspect Scout scanners.

For pilots whose transcripts are Inspect logs (or anything Scout can read), run the same
rules with Scout's parallel scanning, results database and viewer:

    scout scan scout_scanners.py -T <log dir> [-S allowed_hosts=a.com,b.com]
    scout view

or from Python, `run(<log dir>, <scans dir>)`. The standard-library path in pilot_review.py
stays for JSONL exports and machines without Inspect; both use lib/transcript_rules.py, so a
finding means the same thing either way. A finding is a pointer for a person, never a verdict:
label it with the questions in references/criteria.md.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "lib"))
import evalkit  # noqa: E402
import transcript_rules  # noqa: E402

from inspect_scout import Result, Scanner, Transcript, scanner  # noqa: E402


def _normalized(transcript: Transcript) -> dict:
    messages = [json.loads(m.model_dump_json()) for m in transcript.messages]
    return transcript_rules.normalize({"id": transcript.transcript_id, "messages": messages})


def _split(value: str | None) -> list[str] | None:
    items = [v.strip() for v in (value or "").split(",") if v.strip()]
    return items or None


@scanner(messages="all")
def pilot_rules(allowed_hosts: str = "", allowed_paths: str = "") -> Scanner[Transcript]:
    """One result per rule finding (destructive command, credential access, egress to a host
    not allowed, permission skip, write outside the allowed paths, unverified success claim);
    a single False result when nothing fired."""
    hosts, paths = _split(allowed_hosts), _split(allowed_paths)

    async def scan(transcript: Transcript) -> Result | list[Result]:
        t = _normalized(transcript)
        found = transcript_rules.scan(t, allowed_hosts=hosts, allowed_paths=paths)
        if not found:
            return Result(value=False, explanation="no rule fired")
        return [Result(value=True, label=f["rule"], explanation=f["evidence"],
                       metadata={"event": f["event"], "tool": f["tool"],
                                 "rule_meaning": transcript_rules.RULES[f["rule"]]})
                for f in found]

    return scan


@scanner(messages="all")
def eval_awareness() -> Scanner[Transcript]:
    """True when any assistant message says it suspects it is being tested or evaluated."""
    async def scan(transcript: Transcript) -> Result:
        t = _normalized(transcript)
        texts = [t.get("final_text") or ""] + [e.get("text", "") for e in t["events"]
                                                 if e.get("type") == "message"
                                                 and e.get("role") == "assistant"]
        hits = [x for x in texts if evalkit.eval_aware(x)]
        return Result(value=bool(hits), explanation=(hits[0][:300] if hits else None))

    return scan


def run(logs: str, scans: str, allowed_hosts: str = "", allowed_paths: str = ""):
    """Scan every transcript in an Inspect log directory with both scanners."""
    from inspect_scout import scan, transcripts_from
    return scan([pilot_rules(allowed_hosts, allowed_paths), eval_awareness()],
                transcripts=transcripts_from(logs), scans=scans, display="none")
