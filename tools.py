import os
import time
import requests
from typing import Optional

NEWSDATA_API_URL = "https://newsdata.io/api/1/latest"


def _get_with_retries(url, params, timeout=15, max_retries=3):
    for attempt in range(1, max_retries + 1):
        try:
            return requests.get(url, params=params, timeout=timeout)
        except requests.exceptions.ReadTimeout as exc:
            if attempt == max_retries:
                raise RuntimeError(
                    "NewsData.io request timed out after multiple attempts. "
                    "Please check your network or try again later."
                ) from exc
            time.sleep(attempt * 2)
        except requests.exceptions.RequestException as exc:
            raise RuntimeError(
                f"NewsData.io request failed: {exc}"
            ) from exc


def fetch_latest_news(
    query: str = "AI",
    language: str = "en",
    country: Optional[str] = None,
    api_key: Optional[str] = None,
) -> str:
    """Fetch the latest news headlines from NewsData.io.

    This tool function calls the NewsData.io `latest` endpoint and returns a
    readable summary of the top headlines, sources, publication dates, and
    direct article links.

    Args:
        query: Search keyword to filter news articles. Example: "AI".
        language: Two-letter language code for results, default is "en".
        country: Optional two-letter country code to narrow results.
        api_key: NewsData.io API key. If omitted, this function uses the
            `NEWSDATA_IO_API_KEY` environment variable or a fallback key.

    Returns:
        A string containing extracted headlines and links, or a message if no
        articles are found.

    Raises:
        RuntimeError: If the HTTP request fails or the API returns an error.
    """
    if api_key is None:
        api_key = os.getenv("NEWSDATA_IO_API_KEY", "pub_2199ec537639471fa4121444df9f4e56")

    if not api_key:
        raise RuntimeError(
            "NewsData.io API key is required. Set NEWSDATA_IO_API_KEY or pass api_key."
        )

    params = {
        "apikey": api_key,
        "q": query,
        "language": language,
    }
    if country:
        params["country"] = country

    response = _get_with_retries(NEWSDATA_API_URL, params=params, timeout=15)
    if response.status_code != 200:
        raise RuntimeError(
            f"NewsData.io returned status {response.status_code}: {response.text}"
        )

    data = response.json()
    if not data.get("results"):
        return "No news articles were found for that query."

    headlines = []
    for article in data["results"][:10]:
        title = article.get("title", "No title")
        source_id = article.get("source_id", "unknown source")
        pub_date = article.get("pubDate", "unknown date")
        link = article.get("link", "")
        headlines.append(
            f"- {title} ({source_id}, {pub_date})\n  {link}"
        )

    return "\n".join(headlines)
