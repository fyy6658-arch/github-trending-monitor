# filter.py
import json
import re
from typing import List, Dict
from openai import OpenAI
import logging

logger = logging.getLogger(__name__)

# 各平台默认配置
PROVIDER_DEFAULTS = {
    "deepseek": {"base_url": "https://api.deepseek.com", "model": "deepseek-chat"},
    "openai": {"base_url": "https://api.openai.com/v1", "model": "gpt-4o"},
    "通义千问": {"base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1", "model": "qwen-plus"},
    "moonshot": {"base_url": "https://api.moonshot.cn/v1", "model": "moonshot-v1-8k"},
    "ollama": {"base_url": "http://localhost:11434/v1", "model": "llama3"},
}

SYSTEM_PROMPT = """你是一个技术项目筛选助手。用户的技术背景：
- 量化交易（Pine Script + Freqtrade）
- 加密货币交易（ETHUSDT）
- Python 自动化
- Claude Code 生态

请从以下项目中筛选出符合用户兴趣的项目，并按以下格式分析每个项目：

### 1. 核心逻辑
- **核心定位**：用一句话说明这个项目解决了什么痛点
- **大白话翻译**：
  - **它是干嘛的**：用生活场景或比喻解释
  - **它是怎么做到的**：第一步、第二步、第三步

### 2. 现实的可操作性
- **应用场景**：如何移植到用户的量化交易/自动化工具中
- **实操复现步骤**：1-3 个核心步骤

### 3. 批判点与注意点
- **潜在风险与盲区**：内存泄漏、性能问题等
- **环境与前提条件**：特殊依赖、硬件要求等
- **维护状态与缺陷**：Issue 中的未解决问题

请返回筛选后的项目分析，格式为 JSON：
{
  "selected_projects": [
    {
      "name": "项目名称",
      "language": "编程语言",
      "stars": "星数",
      "today_stars": "今日增长",
      "analysis": {
        "core_logic": {
          "positioning": "核心定位",
          "explanation": "大白话翻译",
          "how_it_works": "工作流程"
        },
        "practicality": {
          "use_cases": "应用场景",
          "steps": "实操步骤"
        },
        "risks": {
          "potential_risks": "潜在风险",
          "requirements": "环境要求",
          "maintenance": "维护状态"
        }
      }
    }
  ],
  "summary": "今日简报总结"
}"""


def filter_projects(projects: List[Dict], interests: List[str], provider: str, api_key: str, model: str = "", base_url: str = "") -> Dict:
    """
    调用 AI API 筛选项目

    Args:
        projects: 项目列表
        interests: 兴趣关键词列表
        provider: API 提供商 (deepseek, openai, 通义千问, moonshot, ollama 等)
        api_key: API Key
        model: 模型名称（为空时使用默认值）
        base_url: API 基础 URL（为空时使用默认值）

    Returns:
        筛选结果，包含 selected_projects 和 summary
    """
    if not projects:
        return {"selected_projects": [], "summary": "今日无项目"}

    # 获取 provider 默认配置
    defaults = PROVIDER_DEFAULTS.get(provider.lower(), {})
    if not model:
        model = defaults.get("model", "deepseek-chat")
    if not base_url:
        base_url = defaults.get("base_url", "https://api.deepseek.com")

    logger.info(f"Using provider: {provider}, model: {model}, base_url: {base_url}")

    # 构造用户消息
    projects_text = "\n".join([
        f"- {p['name']} ({p['language']}, ⭐{p['stars']}, +{p['today_stars']} today): {p['description']}"
        for p in projects
    ])

    user_message = f"""用户兴趣关键词：{', '.join(interests)}

项目列表：
{projects_text}

请筛选出符合用户兴趣的项目，并按要求的 JSON 格式返回分析结果。"""

    try:
        client = OpenAI(api_key=api_key, base_url=base_url)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            temperature=0.7,
            max_tokens=4096
        )

        # 解析 JSON 响应
        content = response.choices[0].message.content
        # 提取 JSON 部分（可能包含在 ```json ... ``` 中）
        json_match = re.search(r"```json\s*(.*?)\s*```", content, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            json_str = content

        result = json.loads(json_str)
        logger.info(f"Filtered {len(result.get('selected_projects', []))} projects")
        return result

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse API response as JSON: {e}")
        return {"selected_projects": [], "summary": "API 响应解析失败"}
    except Exception as e:
        logger.error(f"Failed to call AI API: {e}")
        return {"selected_projects": [], "summary": f"API 调用失败: {str(e)}"}
