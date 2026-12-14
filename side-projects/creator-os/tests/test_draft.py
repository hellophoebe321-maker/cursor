import sys
import os
import pytest
from unittest.mock import patch

# 让测试能 import creator-os 下的模块
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import draft
from draft import VALID_FORMATS

# ── 测试：brand bible 加载 ─────────────────────────────

def test_load_brand_bible_returns_content(tmp_path):
    bible = tmp_path / "brand-bible.md"
    bible.write_text("# Brand Bible\n\n定位：crypto PM")
    result = draft.load_brand_bible(str(bible))
    assert "crypto PM" in result


def test_load_brand_bible_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        draft.load_brand_bible("/nonexistent/path.md")


# ── 测试：格式提示词加载 ───────────────────────────────

def test_load_format_prompt_flash(tmp_path):
    prompts_dir = tmp_path / "prompts"
    prompts_dir.mkdir()
    (prompts_dir / "flash.md").write_text("# 数据闪光\n格式要求...")
    result = draft.load_format_prompt("flash", str(prompts_dir))
    assert "数据闪光" in result


def test_load_format_prompt_unknown_raises(tmp_path):
    with pytest.raises(ValueError):
        draft.load_format_prompt("unknown_format", str(tmp_path))


def test_all_formats_accepted(tmp_path):
    prompts_dir = tmp_path / "prompts"
    prompts_dir.mkdir()
    for fmt in VALID_FORMATS:
        (prompts_dir / f"{fmt}.md").write_text(f"# {fmt}")
    for fmt in VALID_FORMATS:
        result = draft.load_format_prompt(fmt, str(prompts_dir))
        assert fmt in result


# ── 测试：系统提示词构建 ──────────────────────────────

def test_build_system_prompt_contains_bible_and_format():
    bible = "你是一个加密分析师"
    fmt_prompt = "写法：短句，有观点"
    result = draft.build_system_prompt(bible, fmt_prompt)
    assert "加密分析师" in result
    assert "短句，有观点" in result


# ── 测试：生成草稿（mock LLM）────────────────────────

def test_generate_draft_calls_llm_and_returns_text():
    with patch("draft.call_llm") as mock_llm:
        mock_llm.return_value = "这是一篇测试草稿"
        result = draft.generate_draft(
            signal="SUI热度涨了3倍",
            system_prompt="你是分析师",
        )
    assert result == "这是一篇测试草稿"
    mock_llm.assert_called_once()
    call_args = mock_llm.call_args
    assert "SUI热度涨了3倍" in call_args[0][0]
    assert call_args[1]["system"] == "你是分析师"


def test_generate_draft_raises_on_empty_llm_response():
    with patch("draft.call_llm") as mock_llm:
        mock_llm.return_value = ""
        with pytest.raises(RuntimeError):
            draft.generate_draft(signal="test", system_prompt="test")
