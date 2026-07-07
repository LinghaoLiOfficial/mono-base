from pathlib import Path

import pytest

from monobase.llm import PromptFactory, SchemaValidationError


PROMPT_ROOT = Path(__file__).resolve().parents[2] / "prompts"

PROMPT_CASES = {
    "summary": {
        "valid_input": {"user_input": "这是一段关于通用大模型 API 模块设计的说明文字。"},
        "invalid_input": {"user_input": ""},
        "valid_output": {
            "summary": "通用大模型 API 模块需要清晰的模板、配置和校验设计。",
            "keywords": ["大模型", "API", "模板"],
        },
        "invalid_output": {"summary": "缺少关键词"},
    },
    "extract_info": {
        "valid_input": {
            "user_input": "2026年6月21日，某公司宣布张三担任新项目负责人。",
            "context": "科技新闻",
        },
        "invalid_input": {"context": "缺少 user_input"},
        "valid_output": {
            "names": ["某公司", "张三"],
            "dates": ["2026年6月21日"],
            "facts": ["某公司宣布张三担任新项目负责人"],
        },
        "invalid_output": {"names": ["某公司"], "dates": []},
    },
    "classify": {
        "valid_input": {
            "user_input": "这是一条关于产品发布的新闻。",
            "labels": ["新闻", "评论", "广告"],
        },
        "invalid_input": {"user_input": "缺少 labels"},
        "valid_output": {"label": "新闻", "confidence": 0.9},
        "invalid_output": {"label": "新闻", "confidence": 2},
    },
}


@pytest.mark.parametrize("prompt_name", sorted(PROMPT_CASES))
def test_prompt_template_files_are_complete(prompt_name):
    prompt_dir = PROMPT_ROOT / prompt_name

    assert (prompt_dir / "prompt.j2").is_file()
    assert (prompt_dir / "input_schema.json").is_file()
    assert (prompt_dir / "output_schema.json").is_file()


@pytest.mark.parametrize("prompt_name", sorted(PROMPT_CASES))
def test_prompt_user_section_uses_required_block_order(prompt_name):
    content = (PROMPT_ROOT / prompt_name / "prompt.j2").read_text(encoding="utf-8")
    user_content = content.split("===USER===", maxsplit=1)[1]
    required_blocks = ["输入:", "说明:", "输出格式:", "示例:"]

    positions = [user_content.index(block) for block in required_blocks]
    assert positions == sorted(positions)


@pytest.mark.parametrize("prompt_name,case", sorted(PROMPT_CASES.items()))
def test_prompt_template_validates_input_renders_and_validates_output(prompt_name, case):
    template = PromptFactory(PROMPT_ROOT).load(prompt_name)

    template.validate_input(case["valid_input"])
    rendered = template.render(case["valid_input"])
    assert "===SYSTEM===" in rendered
    assert "===USER===" in rendered
    assert "输出格式:" in rendered

    template.validate(case["valid_output"])


@pytest.mark.parametrize("prompt_name,case", sorted(PROMPT_CASES.items()))
def test_prompt_template_rejects_invalid_input_and_output(prompt_name, case):
    template = PromptFactory(PROMPT_ROOT).load(prompt_name)

    with pytest.raises(SchemaValidationError):
        template.validate_input(case["invalid_input"])

    with pytest.raises(SchemaValidationError):
        template.validate(case["invalid_output"])

