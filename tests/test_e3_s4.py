import duckdb
import pytest

pytest.importorskip("pyiceberg")

from cardplat.ingest.iceberg import publish_bronze_presentments, time_travel  # noqa: E402


@pytest.fixture(scope="module")
def snaps(pipeline_home):
    return publish_bronze_presentments(pipeline_home, ["2026-12-01", "2026-12-02", "2026-12-03"])


def test_e3_s4_ac1_un_snapshot_por_dia(snaps, pipeline_home):
    n = duckdb.sql(
        f"select count(*) from read_parquet('{pipeline_home.bronze}/presentments/date=2026-12-0[123]/"
        "data.parquet')"
    ).fetchall()[0][0]
    assert len(snaps) >= 2 and snaps[-1]["rows_total"] == n


def test_e3_s4_ac2_time_travel(snaps, pipeline_home):
    r = time_travel(pipeline_home, snaps[0]["snapshot_id"])
    assert r["rows_then"] == snaps[0]["rows_total"] < r["rows_now"]
    assert r["max_day_then"] == snaps[0]["day"] and r["snapshots"] == len(snaps)
