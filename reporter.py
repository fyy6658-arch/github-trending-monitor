# reporter.py
from datetime import datetime
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


def generate_report(filter_result: Dict, all_projects: List[Dict]) -> str:
    """
    生成 Markdown 格式的简报

    Args:
        filter_result: 筛选结果，包含 selected_projects 和 summary
        all_projects: 所有项目的完整列表

    Returns:
        Markdown 格式的简报内容
    """
    date = datetime.now().strftime("%Y-%m-%d")
    selected_projects = filter_result.get("selected_projects", [])
    summary = filter_result.get("summary", "")

    # 生成精选项目部分
    selected_section = _generate_selected_section(selected_projects)

    # 生成完整列表部分
    all_projects_section = _generate_all_projects_table(all_projects)

    # 组装完整报告
    report = f"""# GitHub Trending 每日简报
**日期**：{date}
**筛选标准**：量化交易、加密货币、Python工具、AI应用、Claude Code能力提升、好玩项目

---

## 今日精选项目

{selected_section}

---

## 完整列表（未筛选）

{all_projects_section}

---

## 总结

{summary}
"""

    logger.info(f"Generated report with {len(selected_projects)} selected projects")
    return report


def _generate_selected_section(projects: List[Dict]) -> str:
    """
    生成精选项目部分

    Args:
        projects: 筛选后的项目列表

    Returns:
        Markdown 格式的精选项目内容
    """
    if not projects:
        return "*今日无符合条件的项目*"

    sections = []
    for i, project in enumerate(projects, 1):
        analysis = project.get("analysis", {})
        core_logic = analysis.get("core_logic", {})
        practicality = analysis.get("practicality", {})
        risks = analysis.get("risks", {})

        section = f"""### {i}. {project.get('name', 'Unknown')}
- **语言**：{project.get('language', 'Unknown')}
- **星数**：{project.get('stars', '0')} ⭐
- **今日增长**：+{project.get('today_stars', '0')}

#### 1. 核心逻辑
- **核心定位**：{core_logic.get('positioning', '暂无')}
- **大白话翻译**：
  - **它是干嘛的**：{core_logic.get('explanation', '暂无')}
  - **它是怎么做到的**：{core_logic.get('how_it_works', '暂无')}

#### 2. 现实的可操作性
- **应用场景**：{practicality.get('use_cases', '暂无')}
- **实操复现步骤**：{practicality.get('steps', '暂无')}

#### 3. 批判点与注意点
- **潜在风险与盲区**：{risks.get('potential_risks', '暂无')}
- **环境与前提条件**：{risks.get('requirements', '暂无')}
- **维护状态与缺陷**：{risks.get('maintenance', '暂无')}"""

        sections.append(section)

    return "\n\n---\n\n".join(sections)


def _generate_all_projects_table(projects: List[Dict]) -> str:
    """
    生成完整项目列表表格

    Args:
        projects: 所有项目列表

    Returns:
        Markdown 格式的表格
    """
    if not projects:
        return "*今日无项目*"

    # 表头
    table = "| 项目 | 语言 | 星数 | 描述 |\n"
    table += "|------|------|------|------|\n"

    # 表格内容
    for project in projects:
        name = project.get("name", "Unknown")
        language = project.get("language", "Unknown")
        stars = project.get("stars", "0")
        description = project.get("description", "").replace("|", "\\|").replace("\n", " ")  # 转义管道符和换行符

        table += f"| {name} | {language} | {stars} | {description} |\n"

    return table
