import os

from monobase.common import load_env_file, load_project_env


def test_load_env_file_sets_variables(tmp_path, monkeypatch):
    monkeypatch.delenv("MONOBASE_TEST_VALUE", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text("MONOBASE_TEST_VALUE=from-file\n", encoding="utf-8")

    assert load_env_file(env_file) is True
    assert os.environ["MONOBASE_TEST_VALUE"] == "from-file"


def test_load_project_env_searches_upward(tmp_path, monkeypatch):
    monkeypatch.delenv("MONOBASE_PROJECT_VALUE", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text("MONOBASE_PROJECT_VALUE=from-project\n", encoding="utf-8")
    nested = tmp_path / "a" / "b"
    nested.mkdir(parents=True)

    assert load_project_env(nested) is True
    assert os.environ["MONOBASE_PROJECT_VALUE"] == "from-project"


def test_load_project_env_returns_false_when_missing(tmp_path):
    assert load_project_env(tmp_path) is False

