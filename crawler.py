# crawler.py
import re
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

def fetch_trending_projects() -> List[Dict]:
    """
    抓取 GitHub Trending 页面的热门项目

    Returns:
        项目列表，每个项目包含 name, url, description, language, stars, today_stars
    """
    url = "https://github.com/trending"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        logger.error(f"Failed to fetch GitHub Trending: {e}")
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    projects = []

    # 查找所有项目 article 标签
    articles = soup.find_all("article", class_="Box-row")

    for article in articles:
        try:
            project = _parse_project_article(article)
            if project:
                projects.append(project)
        except Exception as e:
            logger.warning(f"Failed to parse project: {e}")
            continue

    logger.info(f"Fetched {len(projects)} projects from GitHub Trending")
    return projects

def _parse_project_article(article) -> Optional[Dict]:
    """
    解析单个项目 article 标签

    Args:
        article: BeautifulSoup Tag 对象

    Returns:
        项目字典，解析失败返回 None
    """
    # 项目名称和链接
    h2 = article.find("h2")
    if not h2:
        return None

    link = h2.find("a")
    if not link:
        return None

    name = link.get_text(strip=True).replace("\n", "").replace(" ", "")
    url = "https://github.com" + link["href"]

    # 项目描述
    p = article.find("p")
    description = p.get_text(strip=True) if p else ""

    # 编程语言
    language_span = article.find("span", itemprop="programmingLanguage")
    language = language_span.get_text(strip=True) if language_span else "Unknown"

    # 总星数
    stars_link = article.find("a", href=lambda x: x and "/stargazers" in x)
    try:
        stars = int(stars_link.get_text(strip=True).replace(",", "")) if stars_link else 0
    except ValueError:
        stars = 0

    # 今日新增星数
    today_stars_span = article.find("span", class_="d-inline-block float-sm-right")
    today_stars = 0
    if today_stars_span:
        today_text = today_stars_span.get_text(strip=True)
        # 提取数字，例如 "1,234 stars today" -> 1234
        match = re.search(r"([\d,]+)\s+stars?\s+today", today_text)
        if match:
            try:
                today_stars = int(match.group(1).replace(",", ""))
            except ValueError:
                today_stars = 0

    return {
        "name": name,
        "url": url,
        "description": description,
        "language": language,
        "stars": stars,
        "today_stars": today_stars
    }
