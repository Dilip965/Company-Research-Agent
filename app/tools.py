"""External tools used by the research agent."""

import ssl
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree

import truststore


class SearchError(Exception):
    """A web search could not be completed."""


def search_web(query: str) -> list[dict[str, str]]:
    url = "https://www.bing.com/search?" + urlencode({"q": query, "format": "rss"})
    request = Request(url, headers={"User-Agent": "CompanyResearchAgent/1.0"})
    try:
        with urlopen(
            request, timeout=15, context=truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ) as response:
            root = ElementTree.fromstring(response.read())
    except (URLError, TimeoutError, OSError, ElementTree.ParseError) as error:
        raise SearchError("Could not retrieve or parse search results.") from error

    items = root.findall("./channel/item")
    return [
        {
            "title": item.findtext("title", default=""),
            "url": item.findtext("link", default=""),
            "snippet": item.findtext("description", default=""),
        }
        for item in items
        if item.findtext("link")
    ][:5]
