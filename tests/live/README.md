# Live OSIDB integration checks

These tests make read-only requests to a real OSIDB instance. They are kept
outside `tests/`, so normal `make test` and `pytest` remain offline.

Configure the same connection variables used by the server:

```sh
export OSIDB_BASE_URL=https://your-osidb.example.com
export OSIDB_AUTH=kerberos
# Or use OSIDB_AUTH=basic with OSIDB_USERNAME and OSIDB_PASSWORD.
make livetest
```

The live suite checks API status, the authenticated identity, retrieval of
`CVE-2014-0160`, and flaw list/count behavior. It only performs GET requests.
Running `make livetest` is the opt-in; normal `make test` does not include
these tests.

Optionally require a minimum total flaw count for the target instance:

```sh
export OSIDB_LIVE_MIN_FLAWS=1000
```

Use a local ignored env file such as `.env.live` if desired, and load it in
your shell before running `make livetest`. Never commit credentials. The
repository ignores common live credential file patterns.
