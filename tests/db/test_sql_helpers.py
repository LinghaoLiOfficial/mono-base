from dataclasses import dataclass

from monobase.db.sql import (
    AsyncMySQLRepo,
    AsyncPostgresRepo,
    BaseAsyncSQLRepo,
    BaseSyncSQLRepo,
    SyncMySQLRepo,
    SyncPostgresRepo,
    create_sql_repo,
    schema_to_dict,
)


@dataclass
class Payload:
    name: str
    count: int


class PydanticLikePayload:
    def model_dump(self, *, exclude_unset: bool):
        return {"name": "alice", "exclude_unset": exclude_unset}


def test_schema_to_dict_accepts_mapping():
    assert schema_to_dict({"name": "alice", "count": 1}) == {"name": "alice", "count": 1}


def test_schema_to_dict_accepts_dataclass_mapping_shape():
    payload = Payload(name="alice", count=1)

    assert schema_to_dict(payload.__dict__) == {"name": "alice", "count": 1}


def test_schema_to_dict_accepts_pydantic_like_object():
    assert schema_to_dict(PydanticLikePayload()) == {
        "name": "alice",
        "exclude_unset": True,
    }


def test_create_sql_repo_returns_async_repo_by_default():
    repo = create_sql_repo(Payload)

    assert isinstance(repo, BaseAsyncSQLRepo)


def test_create_sql_repo_returns_sync_repo_when_requested():
    repo = create_sql_repo(Payload, async_mode=False)

    assert isinstance(repo, BaseSyncSQLRepo)


def test_create_sql_repo_selects_dialect_and_mode():
    assert isinstance(create_sql_repo(Payload, dialect="mysql"), AsyncMySQLRepo)
    assert isinstance(create_sql_repo(Payload, dialect="mysql", async_mode=False), SyncMySQLRepo)
    assert isinstance(create_sql_repo(Payload, dialect="postgresql"), AsyncPostgresRepo)
    assert isinstance(
        create_sql_repo(Payload, dialect="postgres", async_mode=False),
        SyncPostgresRepo,
    )
