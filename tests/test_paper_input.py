import asyncio
import csv
from fractions import Fraction
from io import StringIO
from pathlib import Path

from test_worker import FixtureArtifacts


def test_paper_input():
    sink = FixtureArtifacts()
    path = Path(__file__).resolve().parents[1] / "profiles/paper/anscombe-x.csv"
    ref = asyncio.run(sink.store("paper-demo", "anscombe-x", path.read_bytes()))
    assert ref.digest == "0e8ff8c0d4def20a4a0d71e6138f4af5ba21c8e164133d1bd5aacc52db157421"
    data = asyncio.run(sink.read(ref, limit=4096))
    rows = list(csv.DictReader(StringIO(data.decode())))
    assert len(rows) == 11
    for column in ["x123", "x123", "x123", "x4"]:
        assert Fraction(sum(int(row[column]) for row in rows), len(rows)) == 9
