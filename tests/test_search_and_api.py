"""Tests for search() and GET /jobs. The three original tests are in test_feed.py, unchanged."""
import copy

import pytest

from jobfeed.feed import is_fresher, load, search

JOBS = load()


def ids(jobs):
    return [j["id"] for j in jobs]


def test_pune_analyst_returns_only_j156():
    # J156 says "0-2 yrs". The old min_years read that as 2 years and hid it.
    assert ids(search(JOBS, city="Pune", role_contains="analyst")) == ["J156"]


def test_city_and_role_ignore_case_and_aliases():
    bengaluru = search(JOBS, city="Bengaluru")
    assert bengaluru and all(j["city"] == "Bengaluru" for j in bengaluru)
    assert search(JOBS, city="bangalore") == bengaluru
    assert search(JOBS, city=" BANGALORE ") == bengaluru
    assert ids(search(JOBS, city="pune", role_contains="DATA ANALYST")) == ["J156"]


def test_results_are_newest_first():
    dates = [j["posted_on"] for j in search(JOBS, fresher_only=False)]
    assert dates == sorted(dates, reverse=True)


def test_fresher_only_switch():
    freshers = search(JOBS)
    everything = search(JOBS, fresher_only=False)
    assert len(freshers) == 206 and all(is_fresher(j) for j in freshers)
    assert len(everything) == 300 and any(not is_fresher(j) for j in everything)


def test_reposts_dropped_real_jobs_kept():
    found = set(ids(search(JOBS, fresher_only=False)))
    assert not found & {f"J{n}" for n in range(301, 326)}  # the 25 re-posts with ?utm_source=feed
    # J125 shares company, title and city with J058, but has its own link and experience level.
    assert {"J058", "J125"} <= found


def test_empty_filters_ignored_unknown_city_empty():
    assert search(JOBS, city="", role_contains="  ") == search(JOBS)
    assert search(JOBS, city="Atlantis") == []
    assert search([]) == []


def test_search_does_not_change_input():
    before = copy.deepcopy(JOBS)
    search(JOBS, city="bangalore", role_contains="analyst")
    assert JOBS == before


def test_handmade_jobs_and_positional_args():
    jobs = [
        {"title": "Data Analyst", "company": "A", "city": "pune", "experience": "Fresher", "posted_on": "2026-11-01"},
        {"title": "Data Analyst", "company": "B", "city": "PUNE", "experience": "0-2 yrs", "posted_on": "2026-11-05"},
        {"title": "Senior Analyst", "company": "C", "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-09"},
        {"title": "Designer", "company": "D", "city": "Mumbai", "experience": "Fresher", "posted_on": "2026-11-07"},
    ]
    assert [j["company"] for j in search(jobs, "Pune", "analyst")] == ["B", "A"]
    assert [j["company"] for j in search(jobs, "pune", "ANALYST", False)] == ["C", "B", "A"]


@pytest.fixture
def client():
    # Only the API needs Flask (pip install -r requirements.txt). Without it these tests
    # are skipped, so a pytest-only setup still runs everything else.
    pytest.importorskip("flask")
    from app import app
    return app.test_client()


def test_api_pune_analyst(client):
    r = client.get("/jobs?city=Pune&q=analyst")
    assert r.status_code == 200 and r.is_json
    assert r.get_json() == search(JOBS, city="Pune", role_contains="analyst")


def test_api_defaults_and_fresher_only(client):
    assert len(client.get("/jobs").get_json()) == 206
    assert len(client.get("/jobs?fresher_only=false").get_json()) == 300
    assert client.get("/jobs?city=Atlantis").get_json() == []


def test_api_only_allows_get(client):
    assert client.post("/jobs").status_code == 405
