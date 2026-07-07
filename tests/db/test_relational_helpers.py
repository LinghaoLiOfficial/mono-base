from monobase.db.relational import SQLDatabaseConfig, session_scope


def test_sql_database_config_defaults_to_async_mode():
    config = SQLDatabaseConfig(url="sqlite+aiosqlite:///:memory:")

    assert config.async_mode is True


def test_sql_database_config_can_select_sync_mode():
    config = SQLDatabaseConfig(url="sqlite:///:memory:", async_mode=False)

    assert config.async_mode is False


def test_session_scope_returns_context_manager_by_mode():
    class FakeSessionFactory:
        pass

    assert session_scope(FakeSessionFactory(), async_mode=True).__class__.__name__ == "_AsyncGeneratorContextManager"
    assert session_scope(FakeSessionFactory(), async_mode=False).__class__.__name__ == "_GeneratorContextManager"
