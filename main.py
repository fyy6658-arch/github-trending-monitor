# main.py
import sys
import yaml
import logging
from datetime import datetime
from pathlib import Path
from crawler import fetch_trending_projects
from filter import filter_projects
from reporter import generate_report

def setup_logging(config: dict):
    """配置日志"""
    log_level = config.get("logging", {}).get("level", "INFO")
    log_file = config.get("logging", {}).get("file", "monitor.log")

    logging.basicConfig(
        level=getattr(logging, log_level),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        force=True,
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler()
        ]
    )

def load_config(config_path: str = None) -> dict:
    """加载配置文件"""
    if config_path is None:
        config_path = str(Path(__file__).parent / "config.yaml")
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        logging.error(f"Config file not found: {config_path}")
        raise
    except yaml.YAMLError as e:
        logging.error(f"Failed to parse config file: {e}")
        raise

def save_report(report: str, config: dict):
    """保存报告到文件"""
    output_path = config.get("output", {}).get("path", ".")

    # 文件名格式固定为 YYYY.MM.DDgithub简报.md，不从配置读取
    today = datetime.now()
    filename = today.strftime("%Y.%m.%d") + "github简报.md"

    # 确保输出目录存在
    Path(output_path).mkdir(parents=True, exist_ok=True)

    # 保存文件
    file_path = Path(output_path) / filename
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(report)

    logging.info(f"Report saved to: {file_path}")
    return file_path

def main():
    """主函数"""
    # 先配置基础日志，确保 load_config 异常时能输出到控制台
    logging.basicConfig(level=logging.INFO)

    # 加载配置
    config = load_config()
    setup_logging(config)

    logging.info("Starting GitHub Trending Monitor...")

    # 1. 抓取 GitHub Trending
    logging.info("Fetching GitHub Trending projects...")
    projects = fetch_trending_projects()

    if not projects:
        logging.warning("No projects fetched, exiting...")
        sys.exit(1)

    logging.info(f"Fetched {len(projects)} projects")

    # 2. 筛选项目
    logging.info("Filtering projects with AI API...")
    interests = config.get("filter", {}).get("interests", [])
    provider = config.get("ai", {}).get("provider", "deepseek")
    api_key = config.get("ai", {}).get("api_key", "")
    model = config.get("ai", {}).get("model", "")
    base_url = config.get("ai", {}).get("base_url", "")

    if not api_key or api_key == "your-api-key-here":
        logging.error("Please configure your AI API key in config.yaml")
        sys.exit(1)

    filter_result = filter_projects(projects, interests, provider, api_key, model, base_url)

    # 3. 生成报告
    logging.info("Generating report...")
    report = generate_report(filter_result, projects)

    # 4. 保存报告
    file_path = save_report(report, config)

    logging.info(f"Done! Report saved to: {file_path}")

if __name__ == "__main__":
    main()
