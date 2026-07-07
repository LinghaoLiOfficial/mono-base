import re
import uuid

import pytest

from monobase.common import IDGenerator


def test_create_uuid4_returns_uuid_string():
    generator = IDGenerator()

    result = generator.create_uuid4()

    assert isinstance(result, str)
    assert uuid.UUID(result).version == 4


def test_create_snowflake_returns_next_value_as_string():
    generator = IDGenerator(iter([123456789, "987654321"]))

    assert generator.create_snowflake() == "123456789"
    assert generator.create_snowflake() == "987654321"


def test_create_snowflake_requires_generator():
    generator = IDGenerator()

    with pytest.raises(ValueError, match=re.escape("snowflake_generator is required")):
        generator.create_snowflake()
