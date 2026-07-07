import pytest

from monobase.db.neo4j import AsyncNeo4jRepo, SyncNeo4jRepo, create_neo4j_repo, quote_identifier


def test_quote_identifier_accepts_safe_identifier():
    assert quote_identifier("User_1") == "`User_1`"


def test_quote_identifier_rejects_unsafe_identifier():
    with pytest.raises(ValueError):
        quote_identifier("User`) DELETE n //")


def test_create_neo4j_repo_returns_async_repo_by_default():
    repo = create_neo4j_repo(object())

    assert isinstance(repo, AsyncNeo4jRepo)


def test_create_neo4j_repo_returns_sync_repo_when_requested():
    repo = create_neo4j_repo(object(), async_mode=False)

    assert isinstance(repo, SyncNeo4jRepo)

