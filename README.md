# GitHub Trending 每日监控助手

每天自动抓取 GitHub Trending 项目，通过 AI API 进行智能筛选，生成中文简报。

## 功能特性

- 自动抓取 GitHub Trending 页面
- 基于用户技术背景智能筛选项目
- 支持多种 AI API（DeepSeek、OpenAI、通义千问、Moonshot、Ollama 等）
- 生成三段式结构的中文简报
- 保存到指定目录，文件名包含日期

## 安装

1. 克隆或下载项目
2. 安装依赖：

```bash
pip install -r requirements.txt
```

## 配置

1. 复制配置模板：
```bash
cp config.yaml.example config.yaml
```

2. 编辑 `config.yaml` 文件，配置 AI API：

```yaml
ai:
  provider: "deepseek"  # 可选: deepseek, openai, 通义千问, moonshot, ollama
  api_key: "your-api-key-here"
  model: "deepseek-chat"
  base_url: "https://api.deepseek.com"

filter:
  interests:
    - "Python"
    - "AI/LLM"
    - "Web开发"
    - "自动化工具"
    - "开源项目"

output:
  path: "./github简报"  # 修改为你想保存的目录
```

### 支持的 AI API

| Provider | Base URL | 模型示例 |
| --- | --- | --- |
| **deepseek** | `https://api.deepseek.com` | deepseek-chat |
| **openai** | `https://api.openai.com/v1` | gpt-4o, gpt-4-turbo |
| **通义千问** | `https://dashscope.aliyuncs.com/compatible-mode/v1` | qwen-plus, qwen-turbo |
| **moonshot** | `https://api.moonshot.cn/v1` | moonshot-v1-8k, moonshot-v1-32k |
| **ollama** | `http://localhost:11434/v1` | llama3, qwen2, gemma2 |

> **注意：** 使用 Ollama 时，api_key 可以填任意值（如 "ollama"），因为本地模型不需要 API Key。

## 使用方法

### 手动运行

```bash
python main.py
```

### 定时执行（Windows 任务计划程序）

以管理员身份运行 PowerShell，执行：

```powershell
$action = New-ScheduledTaskAction -Execute "python" -Argument "C:\path\to\main.py"
$trigger = New-ScheduledTaskTrigger -Daily -At 9am
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable
Register-ScheduledTask -TaskName "GitHub Trending Monitor" -Action $action -Trigger $trigger -Settings $settings
```

这会创建一个每天 9:00 执行的任务，如果错过了会在开机后立即执行。

## 输出示例

简报会保存到 `github简报/` 目录，文件名格式：`2026.05.24github简报.md`

简报内容包含：
- 今日精选项目（三段式分析）
- 完整项目列表（表格形式）
- 总结

## 筛选标准

在 `config.yaml` 的 `filter.interests` 中配置你感兴趣的技术领域，例如：

- Python、Rust、Go 等编程语言
- AI/LLM、机器学习、深度学习
- Web 开发、前端、后端
- 自动化工具、DevOps
- 开源项目、创意工具

AI 会根据你的兴趣列表智能筛选 Trending 项目。

## 日志

运行日志会保存到 `monitor.log` 文件。

## 故障排除

### API Key 未配置

错误信息：`Please configure your AI API key in config.yaml`

解决方法：在 `config.yaml` 中设置你的 API Key。

### 网络连接失败

错误信息：`Failed to fetch GitHub Trending`

解决方法：
1. 检查网络连接
2. 如果需要代理，配置系统代理

### API 调用失败

错误信息：`Failed to call AI API`

解决方法：
1. 检查 API Key 是否正确
2. 检查账户余额
3. 查看 `monitor.log` 获取详细错误信息

## License

MIT
