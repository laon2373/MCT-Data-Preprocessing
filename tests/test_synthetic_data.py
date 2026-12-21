import pandas as pd
import pytest

from backend.simulation.export import generate
from backend.preprocessing.parse_mct_log import parse_raw_log


@pytest.fixture
def synthetic_data(tmp_path):
    path = tmp_path / "dataset"

    manifest = generate(
        path, seed=42, counts=(1, 1, 1), qa=True
    )

    return path, manifest


def test_same_seed_reproducibility(synthetic_data, tmp_path):
    first, manifest = synthetic_data
    second = tmp_path / "dataset_copy"

    generate(second, seed=42, counts=(1, 1, 1), qa=True)

    first_files = {
        p.relative_to(first)
        for p in first.rglob("*")
        if p.is_file()
    }

    second_files = {
        p.relative_to(second)
        for p in second.rglob("*")
        if p.is_file()
    }

    assert first_files == second_files

    for filename in first_files:
        assert (first / filename).read_bytes() == (
            second / filename
        ).read_bytes()


def test_different_seed(synthetic_data, tmp_path):
    first, manifest = synthetic_data
    second = tmp_path / "different_dataset"

    other = generate(
        second, seed=43, counts=(1, 1, 1), qa=True
    )

    assert manifest["dataset_id"] != other["dataset_id"]

    filename = manifest["sessions"][0]["path"]

    matching = next(
        session["path"] for session in other["sessions"]
        if session["session_id"] == manifest["sessions"][0]["session_id"]
    )

    assert (first / filename).read_bytes() != (
        second / matching
    ).read_bytes()


def test_log_label_alignment(synthetic_data):
    path, manifest = synthetic_data
    labels = pd.read_csv(path / "labels.csv")

    assert len(labels) == sum(
        s["rows"] for s in manifest["sessions"]
    )

    for session in manifest["sessions"]:
        df, written, skipped = parse_raw_log(
            path / session["path"]
        )

        expected = labels[
            labels["session_id"] == session["session_id"]
        ]

        assert written == session["rows"]
        assert skipped == 0

        assert df["timestamp"].tolist() == (
            expected["timestamp"].tolist()
        )

        assert df["machine"].tolist() == (
            expected["machine"].tolist()
        )

        assert expected["label"].sum() == session["anomaly_rows"]


def test_split_isolation(synthetic_data):
    path, manifest = synthetic_data
    labels = pd.read_csv(path / "labels.csv")

    train = labels[labels["split"] == "train"]
    validation = labels[labels["split"] == "validation"]
    test = labels[labels["split"] == "test"]

    groups = [
        set(train["session_id"]),
        set(validation["session_id"]),
        set(test["session_id"]),
    ]

    assert groups[0].isdisjoint(groups[1])
    assert groups[0].isdisjoint(groups[2])
    assert groups[1].isdisjoint(groups[2])

    assert train["timestamp"].max() < validation["timestamp"].min()
    assert validation["timestamp"].max() < test["timestamp"].min()


def test_qa_data_isolation(synthetic_data):
    path, manifest = synthetic_data
    labels = pd.read_csv(path / "labels.csv")

    assert len(manifest["qa"]) == 10

    assert set(labels["split"]) == {
        "train", "validation", "test"
    }

    qa_files = list((path / "qa").glob("*.log"))

    assert len(qa_files) == 10

    assert set(p.stem for p in qa_files).isdisjoint(
        set(labels["session_id"])
    )

    assert all(
        not session["path"].startswith("qa/")
        for session in manifest["sessions"]
    )


def test_existing_directory_protection(synthetic_data):
    path, manifest = synthetic_data

    before = (path / "labels.csv").read_bytes()

    with pytest.raises(FileExistsError):
        generate(path, seed=43, counts=(1, 1, 1))

    assert (path / "labels.csv").read_bytes() == before


@pytest.mark.parametrize(
    "counts",
    [
        (0, 1, 1),
        (17, 1, 1),
        (1, 1),
    ],
)
def test_invalid_generation_counts(tmp_path, counts):
    with pytest.raises(ValueError):
        generate(
            tmp_path / "invalid",
            seed=42,
            counts=counts,
        )


def test_duplicate_qa_fixture(synthetic_data):
    path, manifest = synthetic_data

    df, written, skipped = parse_raw_log(
        path / "qa" / "duplicate.log"
    )

    duplicate_count = df.duplicated(
        subset=["machine", "timestamp"]
    ).sum()

    assert duplicate_count == 1