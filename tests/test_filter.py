# tests/test_filter.py
import pytest
from unittest.mock import patch, MagicMock
from filter import filter_projects


SAMPLE_PROJECTS = [
    {
        "name": "test/project",
        "url": "https://github.com/test/project",
        "description": "A test project",
        "language": "Python",
        "stars": 1000,
        "today_stars": 100
    }
]

VALID_RESPONSE = {
    "selected_projects": [
        {
            "name": "test/project",
            "language": "Python",
            "stars": 1000,
            "today_stars": 100,
            "analysis": {
                "core_logic": {
                    "positioning": "测试项目",
                    "explanation": "这是一个测试",
                    "how_it_works": "第一步、第二步"
                },
                "practicality": {
                    "use_cases": "测试场景",
                    "steps": "步骤1"
                },
                "risks": {
                    "potential_risks": "无",
                    "requirements": "Python",
                    "maintenance": "活跃"
                }
            }
        }
    ],
    "summary": "今日发现1个有价值的项目"
}


def _make_mock_client(content: str) -> MagicMock:
    """构造 mock OpenAI 客户端，返回指定 content"""
    mock_client = MagicMock()
    mock_message = MagicMock()
    mock_message.content = content
    mock_choice = MagicMock()
    mock_choice.message = mock_message
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    mock_client.chat.completions.create.return_value = mock_response
    return mock_client


def test_filter_projects_returns_dict():
    """测试筛选函数返回字典"""
    import json
    mock_client = _make_mock_client(json.dumps(VALID_RESPONSE))

    with patch("filter.OpenAI", return_value=mock_client):
        result = filter_projects(SAMPLE_PROJECTS, ["Python"], "test-key")
    assert isinstance(result, dict)


def test_filter_projects_has_required_keys():
    """测试返回结果包含必要键"""
    import json
    mock_client = _make_mock_client(json.dumps(VALID_RESPONSE))

    with patch("filter.OpenAI", return_value=mock_client):
        result = filter_projects(SAMPLE_PROJECTS, ["Python"], "test-key")
    assert "selected_projects" in result
    assert "summary" in result


def test_filter_projects_empty_list_returns_immediately():
    """测试空项目列表直接返回，不调用 API"""
    result = filter_projects([], ["Python"], "test-key")
    assert result == {"selected_projects": [], "summary": "今日无项目"}


def test_filter_projects_parses_json_response():
    """测试成功解析 API 返回的纯 JSON"""
    import json
    mock_client = _make_mock_client(json.dumps(VALID_RESPONSE))

    with patch("filter.OpenAI", return_value=mock_client):
        result = filter_projects(SAMPLE_PROJECTS, ["Python"], "test-key")

    assert len(result["selected_projects"]) == 1
    assert result["selected_projects"][0]["name"] == "test/project"
    assert result["summary"] == "今日发现1个有价值的项目"


def test_filter_projects_extracts_json_from_code_block():
    """测试从 ```json 代码块中提取 JSON"""
    import json
    raw = json.dumps(VALID_RESPONSE)
    wrapped = f"```json\n{raw}\n```"
    mock_client = _make_mock_client(wrapped)

    with patch("filter.OpenAI", return_value=mock_client):
        result = filter_projects(SAMPLE_PROJECTS, ["Python"], "test-key")

    assert len(result["selected_projects"]) == 1
    assert result["selected_projects"][0]["name"] == "test/project"


def test_filter_projects_handles_json_decode_error():
    """测试 API 返回非 JSON 内容时的错误处理"""
    mock_client = _make_mock_client("this is not json")

    with patch("filter.OpenAI", return_value=mock_client):
        result = filter_projects(SAMPLE_PROJECTS, ["Python"], "test-key")

    assert result == {"selected_projects": [], "summary": "API 响应解析失败"}


def test_filter_projects_handles_api_exception():
    """测试 API 调用异常时的错误处理"""
    mock_client = MagicMock()
    mock_client.chat.completions.create.side_effect = RuntimeError("connection failed")

    with patch("filter.OpenAI", return_value=mock_client):
        result = filter_projects(SAMPLE_PROJECTS, ["Python"], "test-key")

    assert result["selected_projects"] == []
    assert "API 调用失败" in result["summary"]
