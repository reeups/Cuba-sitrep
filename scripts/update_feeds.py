
import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

FEEDS = [
    "https://news.google.com/rss/search?q=Cuba&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=Cuba+military+OR+security&hl=en-US&gl=US&ceid=US:en",
    "https://news.google.com/rss/search?q=Cuba+government+OR+Caribbean&hl=en-US&gl=US&ceid=US:en",
]

items = []
seen = set()

for feed_url in FEEDS:
    try:
        request = urllib.request.Request(
            feed_url,
            headers={"User-Agent": "CubaSitrep/1.0"}
        )

        with urllib.request.urlopen(request, timeout=25) as response:
            root = ET.fromstring(response.read())

        for entry in root.findall(".//item"):
            title = entry.findtext("title", "").strip()
            link = entry.findtext("link", "").strip()
            pub_date = entry.findtext("pubDate", "").strip()
            source_node = entry.find("source")
            source = source_node.text.strip() if source_node is not None and source_node.text else "Google News"

            if not title or not link or link in seen:
                continue

            seen.add(link)

            try:
                published = parsedate_to_datetime(pub_date).isoformat()
            except Exception:
                published = pub_date

            items.append({
                "title": title,
                "link": link,
                "source": source,
                "published": published
            })

    except Exception as error:
        print(f"Feed unavailable: {feed_url}: {error}")

items.sort(key=lambda x: x["published"], reverse=True)
items = items[:40]

output = {
    "updated": datetime.now(timezone.utc).isoformat(),
    "items": items
}

Path("data.json").write_text(
    json.dumps(output, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print(f"Published {len(items)} headlines.")
