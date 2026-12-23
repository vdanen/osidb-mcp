"""Read-only integration checks against a configured OSIDB instance.

Run ``make livetest`` after setting the usual ``OSIDB_*`` connection variables.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from osidb_mcp.config import load_settings  # noqa: E402
from osidb_mcp.session_holder import configure  # noqa: E402
from osidb_mcp.tools_read import (  # noqa: E402
    flaw_get,
    flaws_count,
    flaws_list,
    osidb_status,
    osidb_whoami,
)


@pytest.fixture(scope="session", autouse=True)
def live_osidb():
    try:
        configure(load_settings())
    except (ValueError, ImportError) as exc:
        pytest.fail(f"Live OSIDB configuration is invalid: {exc}")


def _minimum(name: str) -> int | None:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return None
    try:
        value = int(raw)
    except ValueError:
        pytest.fail(f"{name} must be a non-negative integer")
    if value < 0:
        pytest.fail(f"{name} must be a non-negative integer")
    return value


@pytest.mark.live_osidb
def test_status_and_authenticated_identity():
    status = osidb_status()
    whoami = osidb_whoami()
    print(f"OSIDB status: {'ok' if status.get('ok') else status}", file=sys.stderr)
    print(f"OSIDB identity: {'ok' if whoami.get('ok') else whoami}", file=sys.stderr)
    assert status.get("ok"), status
    assert whoami.get("ok"), whoami
    assert isinstance(whoami.get("whoami"), dict)


@pytest.mark.live_osidb
def test_known_flaw_can_be_retrieved():
    flaw = flaw_get("CVE-2014-0160")
    assert flaw.get("ok"), flaw
    body = flaw.get("flaw")
    assert isinstance(body, dict), flaw
    assert body.get("cve_id") == "CVE-2014-0160", body
    assert body.get("uuid"), body


@pytest.mark.live_osidb
def test_flaw_list_and_count_are_consistent():
    listing = flaws_list(limit=1)
    count = flaws_count()
    assert listing.get("ok"), listing
    assert count.get("ok"), count
    rows = listing.get("results")
    assert isinstance(rows, list), listing
    assert isinstance(count.get("count"), int), count
    assert count["count"] >= len(rows)
    print(f"OSIDB flaws: {count['count']}", file=sys.stderr)
    floor = _minimum("OSIDB_LIVE_MIN_FLAWS")
    if floor is not None:
        assert count["count"] >= floor

