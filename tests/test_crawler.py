# tests/test_crawler.py
import pytest
import requests
from unittest.mock import patch, MagicMock
from crawler import fetch_trending_projects, _parse_project_article
from bs4 import BeautifulSoup


# ── Mock-based unit tests (no network dependency) ──

SAMPLE_TRENDING_HTML = """
<html><body>
<article class="Box-row">
  <h2><a href="/user-a/repo-a">user-a / repo-a</a></h2>
  <p>A sample project description</p>
  <span itemprop="programmingLanguage">Python</span>
  <a href="/user-a/repo-a/stargazers">1,234</a>
  <span class="d-inline-block float-sm-right">56 stars today</span>
</article>
<article class="Box-row">
  <h2><a href="/user-b/repo-b">user-b / repo-b</a></h2>
  <p>Another project</p>
  <span itemprop="programmingLanguage">Go</span>
  <a href="/user-b/repo-b/stargazers">5,678</a>
  <span class="d-inline-block float-sm-right">9 stars today</span>
</article>
</body></html>
"""

EMPTY_TRENDING_HTML = "<html><body></body></html>"


@patch("crawler.requests.get")
def test_fetch_returns_list(mock_get):
    """mock 正常页面 -> 返回列表"""
    mock_response = MagicMock()
    mock_response.text = SAMPLE_TRENDING_HTML
    mock_response.raise_for_status = MagicMock()
    mock_get.return_value = mock_response

    projects = fetch_trending_projects()
    assert isinstance(projects, list)
    assert len(projects) == 2


@patch("crawler.requests.get")
def test_fetch_fields_present(mock_get):
    """mock 页面 -> 每个项目包含必要字段"""
    mock_response = MagicMock()
    mock_response.text = SAMPLE_TRENDING_HTML
    mock_response.raise_for_status = MagicMock()
    mock_get.return_value = mock_response

    projects = fetch_trending_projects()
    for project in projects:
        assert "name" in project
        assert "url" in project
        assert "description" in project
        assert "language" in project
        assert "stars" in project
        assert "today_stars" in project


@patch("crawler.requests.get")
def test_fetch_values_parsed_correctly(mock_get):
    """mock 页面 -> 解析值正确"""
    mock_response = MagicMock()
    mock_response.text = SAMPLE_TRENDING_HTML
    mock_response.raise_for_status = MagicMock()
    mock_get.return_value = mock_response

    projects = fetch_trending_projects()
    p = projects[0]
    assert p["name"] == "user-a/repo-a"
    assert p["url"] == "https://github.com/user-a/repo-a"
    assert p["description"] == "A sample project description"
    assert p["language"] == "Python"
    assert p["stars"] == 1234
    assert p["today_stars"] == 56


@patch("crawler.requests.get")
def test_fetch_url_format(mock_get):
    """mock 页面 -> URL 以 https://github.com/ 开头"""
    mock_response = MagicMock()
    mock_response.text = SAMPLE_TRENDING_HTML
    mock_response.raise_for_status = MagicMock()
    mock_get.return_value = mock_response

    projects = fetch_trending_projects()
    for project in projects:
        assert project["url"].startswith("https://github.com/")


@patch("crawler.requests.get")
def test_fetch_empty_page_returns_empty_list(mock_get):
    """mock 空页面 -> 返回空列表"""
    mock_response = MagicMock()
    mock_response.text = EMPTY_TRENDING_HTML
    mock_response.raise_for_status = MagicMock()
    mock_get.return_value = mock_response

    projects = fetch_trending_projects()
    assert projects == []


@patch("crawler.requests.get")
def test_fetch_network_error_returns_empty_list(mock_get):
    """网络异常 -> 返回空列表"""
    mock_get.side_effect = requests.RequestException("Connection timeout")

    projects = fetch_trending_projects()
    assert projects == []


def test_parse_project_article_missing_h2_returns_none():
    """article 无 h2 -> 返回 None"""
    article = BeautifulSoup("<article></article>", "html.parser").find("article")
    result = _parse_project_article(article)
    assert result is None


def test_parse_project_article_missing_link_returns_none():
    """article 有 h2 但无 a -> 返回 None"""
    html = "<article><h2>no link</h2></article>"
    article = BeautifulSoup(html, "html.parser").find("article")
    result = _parse_project_article(article)
    assert result is None
