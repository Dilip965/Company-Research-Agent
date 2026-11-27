
from ddgs import DDGS

try:
    with DDGS(timeout=15) as ddgs:
        results = ddgs.text(
            "Google company official website",
            backend="bing",
            max_results=5
        )

        for item in results:
            print(item["title"])
            print(item["href"])
            print(item["body"])
            print("-" * 40)

except Exception as e:
    print("SEARCH FAILED:", repr(e))
