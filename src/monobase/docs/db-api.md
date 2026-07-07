# DB API 文档

`monobase.db` 提供数据库访问通用模块，覆盖 MySQL、PostgreSQL 和 Neo4j 的基础交互能力。关系型数据库基于 SQLAlchemy，图数据库基于 Neo4j driver；两类数据库都同时提供同步和异步入口，并通过 `async_mode` 参数选择。数据库依赖被声明为可选依赖，使用前安装：

```bash
uv sync --extra db --extra test
```

或：

```bash
python -m pip install -e '.[db,test]'
```

## 公开对象

- `SQLDatabaseConfig`：SQLAlchemy engine/session 配置，`async_mode=True` 时创建异步连接，`async_mode=False` 时创建同步连接。
- `create_engine_from_config(config)`：按 `config.async_mode` 创建 `Engine` 或 `AsyncEngine`。
- `create_async_engine_from_config(config)`：创建 `AsyncEngine`。
- `create_sync_engine_from_config(config)`：创建同步 `Engine`。
- `create_async_session_factory(engine, **session_options)`：创建 `async_sessionmaker`。
- `create_sync_session_factory(engine, **session_options)`：创建同步 `sessionmaker`。
- `create_session_factory_from_config(config)`：从配置直接创建同步或异步 session factory。
- `session_scope(session_factory, async_mode=True)`：按参数返回同步或异步事务型 session 上下文。
- `async_session_scope(session_factory)`：事务型 async session 上下文。
- `sync_session_scope(session_factory)`：事务型 sync session 上下文。
- `BaseAsyncSQLRepo[ModelType]` / `BaseSyncSQLRepo[ModelType]`：通用 SQLAlchemy CRUD repo。
- `AsyncMySQLRepo[ModelType]` / `SyncMySQLRepo[ModelType]`：MySQL repo，增加 upsert。
- `AsyncPostgresRepo[ModelType]` / `SyncPostgresRepo[ModelType]`：PostgreSQL repo，增加 upsert。
- `create_sql_repo(model, dialect="base", async_mode=True)`：按参数创建同步或异步 SQL repo。
- `Neo4jConfig`：Neo4j driver 配置。
- `create_neo4j_driver(config)`：按 `config.async_mode` 创建 Neo4j 同步或异步 driver。
- `create_neo4j_repo(driver, async_mode=True)`：按参数创建 `AsyncNeo4jRepo` 或 `SyncNeo4jRepo`。
- `AsyncNeo4jRepo` / `SyncNeo4jRepo`：通用 Neo4j 查询、节点和关系操作 repo。
- `DatabaseDependencyError`：未安装可选数据库依赖时抛出的异常。

## SQLDatabaseConfig

```python
from monobase.db import SQLDatabaseConfig

config = SQLDatabaseConfig(
    url="postgresql+asyncpg://user:password@127.0.0.1:5432/app",
    async_mode=True,
    echo=False,
    pool_pre_ping=True,
)
```

字段：

- `url: str`：SQLAlchemy URL。异步 MySQL 推荐 `mysql+asyncmy://...`，异步 PostgreSQL 推荐 `postgresql+asyncpg://...`；同步 MySQL 推荐 `mysql+pymysql://...`，同步 PostgreSQL 推荐 `postgresql+psycopg://...`。
- `async_mode: bool = True`：是否使用异步 engine/session。
- `echo: bool = False`：是否输出 SQL 日志。
- `pool_pre_ping: bool = True`：连接池取连接前是否做预检查。
- `engine_options: dict[str, Any]`：透传给 SQLAlchemy engine 创建函数的额外参数。
- `session_options: dict[str, Any]`：透传给 session factory 的额外参数，默认 `expire_on_commit=False`。

## SQL Repo

```python
from monobase.db import create_sql_repo

async_repo = create_sql_repo(User, dialect="mysql", async_mode=True)
sync_repo = create_sql_repo(User, dialect="mysql", async_mode=False)
```

基础方法：

- `get(session, id)`：通过主键获取单条记录。
- `get_by(session, **kwargs)`：通过字段精准匹配单条记录。
- `get_multi(session, offset=0, limit=100)`：分页获取多条记录。
- `get_multi_by(session, offset=0, limit=100, **kwargs)`：字段精准匹配并分页。
- `get_multi_by_in(session, field_name, values, offset=0, limit=100)`：按 `IN` 条件批量查询。
- `count(session, **kwargs)`：统计记录数。
- `exists(session, **kwargs)`：判断匹配记录是否存在。
- `create(session, schema_obj)`：创建一条记录。
- `create_multi(session, schemas_list)`：批量创建记录。
- `update(session, db_obj, schema_obj)`：更新已查询出的 ORM 对象。
- `delete(session, id)`：通过主键删除，并返回被删除对象。

`schema_obj` 支持普通 `dict`，也支持带 `model_dump(exclude_unset=True)` 的 Pydantic v2 风格对象。

`BaseSQLRepo`、`MySQLRepo`、`PostgresRepo` 是兼容旧用法的异步别名，分别指向 `BaseAsyncSQLRepo`、`AsyncMySQLRepo`、`AsyncPostgresRepo`。

## MySQL Repo

```python
from monobase.db import AsyncMySQLRepo, SyncMySQLRepo

async_repo = AsyncMySQLRepo(User)
await async_repo.upsert(session, {"id": 1, "email": "alice@example.com", "name": "Alice"})

sync_repo = SyncMySQLRepo(User)
sync_repo.upsert(session, {"id": 1, "email": "alice@example.com", "name": "Alice"})
```

`MySQLRepo` 使用 SQLAlchemy MySQL dialect 的 `insert().on_duplicate_key_update()`。更新字段来自传入数据，默认不更新 `id`；如果 ORM 模型包含 `updated_at` 字段，则 upsert 更新时写入 `func.now()`。

## PostgreSQL Repo

```python
from monobase.db import AsyncPostgresRepo, SyncPostgresRepo

async_repo = AsyncPostgresRepo(User, conflict_fields=("email",))
await async_repo.upsert(session, {"email": "alice@example.com", "name": "Alice"})

sync_repo = SyncPostgresRepo(User, conflict_fields=("email",))
sync_repo.upsert(session, {"email": "alice@example.com", "name": "Alice"})
```

`PostgresRepo` 使用 PostgreSQL dialect 的 `insert().on_conflict_do_update()`。默认冲突字段为 `("id",)`，可通过 `conflict_fields` 指定唯一键或联合唯一键。默认不更新 `id`，可通过 `update_excluded_fields` 调整排除字段。

## SQL 使用示例

```python
from monobase.db import SQLDatabaseConfig, create_session_factory_from_config, create_sql_repo, session_scope

config = SQLDatabaseConfig(url="mysql+asyncmy://user:password@127.0.0.1:3306/app")
session_factory = create_session_factory_from_config(config)
repo = create_sql_repo(User, dialect="mysql", async_mode=config.async_mode)

async with session_scope(session_factory) as session:
    user = await repo.create(session, {"name": "Alice"})
    await repo.upsert(session, {"id": user.id, "name": "Alice Updated"})
```

同步 SQL：

```python
from monobase.db import SQLDatabaseConfig, create_session_factory_from_config, create_sql_repo, session_scope

config = SQLDatabaseConfig(
    url="mysql+pymysql://user:password@127.0.0.1:3306/app",
    async_mode=False,
)
session_factory = create_session_factory_from_config(config)
repo = create_sql_repo(User, dialect="mysql", async_mode=config.async_mode)

with session_scope(session_factory, async_mode=config.async_mode) as session:
    user = repo.create(session, {"name": "Alice"})
    repo.upsert(session, {"id": user.id, "name": "Alice Updated"})
```

## Neo4j Repo

```python
from monobase.db import Neo4jConfig, create_neo4j_driver, create_neo4j_repo

config = Neo4jConfig(
    uri="neo4j://127.0.0.1:7687",
    auth=("neo4j", "password"),
    async_mode=True,
)
driver = create_neo4j_driver(config)
repo = create_neo4j_repo(driver, async_mode=config.async_mode)
```

基础方法：

- `run(query, parameters=None)`：直接运行 Cypher 并返回 `result.data()`。
- `execute_read(query, parameters=None)`：在 managed read transaction 中运行。
- `execute_write(query, parameters=None)`：在 managed write transaction 中运行。
- `get_node_by_id(label, node_id, id_field="id")`：按标签和标识属性查询单个节点。
- `get_nodes(label, filters=None, offset=0, limit=100)`：按标签和属性精准匹配查询节点。
- `create_node(label, properties)`：创建节点。
- `merge_node(label, match_properties, set_properties=None)`：按属性 merge 节点，并追加更新属性。
- `update_node(label, node_id, properties, id_field="id")`：更新节点属性。
- `delete_node(label, node_id, id_field="id", detach=True)`：删除节点，默认 `DETACH DELETE`。
- `create_relationship(...)`：在两个已有节点之间创建关系。

Neo4j 的 label、relationship type 和 property key 不能作为参数绑定，因此模块会用严格正则校验后再加反引号引用；动态值仍通过参数传入。
