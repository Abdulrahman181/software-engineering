import pytest

from ml_pipeline_cli.core import profile_csv


def test_profile_counts_empty_and_whitespace_values(tmp_path):
    csv_path = tmp_path / "x.csv"
    csv_path.write_text("a,b\n1,\n2,   \n", encoding="utf-8")

    report = profile_csv(csv_path)

    assert report == {
        "rows": 2,
        "columns": ["a", "b"],
        "missing_values": {"a": 0, "b": 2},
    }


def test_profile_empty_csv_has_no_columns(tmp_path):
    csv_path = tmp_path / "empty.csv"
    csv_path.write_text("", encoding="utf-8")

    assert profile_csv(csv_path) == {
        "rows": 0,
        "columns": [],
        "missing_values": {},
    }


def test_profile_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        profile_csv(tmp_path / "missing.csv")


def test_profile_rejects_duplicate_columns(tmp_path):
    csv_path = tmp_path / "duplicate.csv"
    csv_path.write_text("a,a\n1,2\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Duplicate CSV columns"):
        profile_csv(csv_path)


def test_profile_rejects_extra_fields(tmp_path):
    csv_path = tmp_path / "extra.csv"
    csv_path.write_text("a,b\n1,2,unexpected\n", encoding="utf-8")

    with pytest.raises(ValueError, match="more fields than its header"):
        profile_csv(csv_path)
