# tests/test_reporter.py
import pytest
from datetime import datetime
from reporter import generate_report


def test_generate_report_returns_string():
    """测试报告生成函数返回字符串"""
    filter_result = {
        "selected_projects": [
            {
                "name": "test/project",
                "language": "Python",
                "stars": "1000",
                "today_stars": "100",
                "analysis": {
                    "core_logic": {
                        "positioning": "测试项目",
                        "explanation": "这是一个测试",
                        "how_it_works": "第一步：测试"
                    },
                    "practicality": {
                        "use_cases": "测试场景",
                        "steps": "1. 运行测试"
                    },
                    "risks": {
                        "potential_risks": "无",
                        "requirements": "Python 3.9+",
                        "maintenance": "活跃"
                    }
                }
            }
        ],
        "summary": "今日测试项目"
    }

    all_projects = [
        {
            "name": "test/project",
            "language": "Python",
            "stars": "1000",
            "description": "A test project"
        }
    ]

    report = generate_report(filter_result, all_projects)
    assert isinstance(report, str)


def test_generate_report_contains_date():
    """测试报告包含日期"""
    filter_result = {"selected_projects": [], "summary": "无"}
    all_projects = []

    report = generate_report(filter_result, all_projects)
    today = datetime.now().strftime("%Y-%m-%d")
    assert today in report


def test_generate_report_contains_headers():
    """测试报告包含必要标题"""
    filter_result = {"selected_projects": [], "summary": "无"}
    all_projects = []

    report = generate_report(filter_result, all_projects)
    assert "# GitHub Trending 每日简报" in report
    assert "## 今日精选项目" in report
    assert "## 完整列表（未筛选）" in report


def test_generate_report_missing_name_field():
    """回归测试：缺失 name 字段时不会抛出 KeyError"""
    filter_result = {
        "selected_projects": [
            {
                "language": "Python",
                "stars": "1000",
                "today_stars": "100",
                "analysis": {}
            }
        ],
        "summary": "测试"
    }
    all_projects = [
        {
            "language": "Python",
            "stars": "500",
            "description": "No name field"
        }
    ]

    # 不应抛出 KeyError
    report = generate_report(filter_result, all_projects)
    assert isinstance(report, str)
    assert "Unknown" in report


def test_generate_report_newline_in_description():
    """回归测试：description 中的换行符不会破坏表格格式"""
    filter_result = {"selected_projects": [], "summary": "无"}
    all_projects = [
        {
            "name": "test/project",
            "language": "Python",
            "stars": "100",
            "description": "Line one\nLine two\nLine three"
        }
    ]

    report = generate_report(filter_result, all_projects)
    # 表格行不应包含原始换行符（会被替换为空格）
    table_lines = [line for line in report.split("\n") if line.startswith("| test/project")]
    assert len(table_lines) == 1
    assert "Line one Line two Line three" in table_lines[0]
