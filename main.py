"""Entry program for u-anhtan7d123-one-line-real-pain-deploying-on-a-friday-437e15b5.

Writes the Friday-deploy one-liner to entry.txt under
MAKEFUN_OUTPUT_DIR (default /output). Deterministic,
standard library only, no network, no randomness, no clock.

How the line is built:

* Humor first, originality next, 140 characters. The
  usual Friday jokes say "never deploy on Friday"; this
  one accepts the deploy and indicts the timing logic:
  you are scheduling the incident, not risking it.
* "Unreachable in interesting places" is the fresh
  image -- the on-call is not just away, they are away
  somewhere with a story: a cabin, a wedding, a boat.
  Every engineer has paged that person.
* Scheduling is the honest verb. A Friday deployer is
  not unlucky; they are a project manager for pain,
  with the incident already on the calendar.
* Revised once before this rewrite: "interesting
  places" replaced "the weekend", because the weekend
  is where everyone is and interesting is where the
  one person who can fix it always is.
* Gate is 140 characters; 125 is one post, no thread,
  which is how Friday pain should be announced.
"""
import hashlib
import json
import os
import sys

LINE = (
    "Deploying on Friday is just scheduling your incident for the "
    "exact moment everyone becomes unreachable in interesting places."
)
LIMIT = 140
EXPECTED_ANCHORS = ("Deploying on Friday", "scheduling", "incident", "interesting places")


def entry_line() -> str:
    """Return the entry, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    assert "\r" not in line, "entry must not contain a carriage return"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def word_stats(line: str) -> dict:
    """Word-level shape: counts a human can sanity-check."""
    words = line.split()
    stripped = [w.strip(".,;:!?\"'") for w in words]
    lengths = [len(w) for w in stripped]
    return {
        "words": len(words),
        "longest_word": max(lengths),
        "shortest_word": min(lengths),
        "average_word_len": round(sum(lengths) / len(lengths), 2),
        "unique_words": len({w.lower() for w in stripped}),
    }


def punctuation_profile(line: str) -> dict:
    """No commas: one breath, like the deploy itself."""
    return {
        "commas": line.count(","),
        "periods": line.count("."),
        "exclamations": line.count("!"),
        "questions": line.count("?"),
        "ends_with_period": line.endswith("."),
    }


def anchor_check(line: str) -> dict:
    """Friday, scheduling, incident, places must survive."""
    return {anchor: (anchor in line) for anchor in EXPECTED_ANCHORS}


def audit(line: str) -> dict:
    """Full deterministic audit of the entry's shape and anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "is_ascii": line.isascii(),
    }
    report.update(word_stats(line))
    report.update(punctuation_profile(line))
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"].values()), "a joke anchor went missing"
    assert report_a["commas"] == 0, "one breath, no pauses"
    # Revision pass: "interesting places" must be the final
    # image, so the line ends where the on-call is.
    assert first.rstrip(".").endswith("interesting places")
    assert report_a["ends_with_period"]
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR and return its path."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
