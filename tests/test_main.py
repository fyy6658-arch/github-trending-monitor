# tests/test_main.py
import pytest
import yaml
from main import load_config


SAMPLE_CONFIG = """
deepseek:
  api_key: "test-key"
  model: "deepseek-chat"
  base_url: "https://api.deepseek.com"
filter:
  interests:
    - "Python"
output:
  path: "."
logging:
  level: "INFO"
  file: "monitor.log"
"""


def test_load_config_success(tmp_path):
    """正常加载配置文件 -> 返回字典"""
    config_file = tmp_path / "config.yaml"
    config_file.write_text(SAMPLE_CONFIG, encoding="utf-8")

    result = load_config(str(config_file))

    assert isinstance(result, dict)
    assert result["deepseek"]["api_key"] == "test-key"
    assert result["filter"]["interests"] == ["Python"]
    assert result["logging"]["level"] == "INFO"


def test_load_config_file_not_found():
    """配置文件不存在 -> 抛出 FileNotFoundError"""
    with pytest.raises(FileNotFoundError):
        load_config("nonexistent_config.yaml")


def test_load_config_invalid_yaml(tmp_path):
    """配置文件 YAML 格式错误 -> 抛出 YAMLError"""
    config_file = tmp_path / "bad_config.yaml"
    config_file.write_text("{{{{invalid yaml: [", encoding="utf-8")

    with pytest.raises(yaml.YAMLError):
        load_config(str(config_file))
