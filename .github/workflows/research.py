
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from pathlib import Path
import re
import html

# Paradoxes research engine
NEPAL_TIME = timezone(timedelta(hours=5, minutes=45))

SEARCHES = [
    "paradoxes philosophy",
    "psychology human behavior cognitive biases",
    "science strange discoveries mysteries",
    "consciousness self awareness human mind",
    "physics scientific paradoxes",
    "social psychology surprising research",
]

KEYWORDS = [
    "paradox", "psychology", "consciousness", "brain",
    "human behavior", "human behaviour", "mystery",
    "science", "philosophy", "universe", "reality",
    "perception", "memory", "cognitive", "illusion",
    "experiment", "scientific", "curiosity", "identity",
    "self-awareness", "decision", "quantum"
]

def clean_text(value):
    value = html.unescape(value or "")
    value = re.sub(r"<[^>]+>", "", value)
    return re.sub(r"\s+", " ", value).strip()

def fetch_feed(query):
    params = urllib.parse.urlencode({
        "q": query,
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en"
    })
    url = "https://news.google.com/rss/search?" + params
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 ParadoxesResearch/1.0"}
    )
    with urllib.request.urlopen(request, timeout=25) as response:
        return ET.fromstring(response.read())

def score_item(title, description):
    text = (title + " " + description).lower()
    return sum(2 if word in title.lower() else 1
               for word in KEYWORDS if word in text)

def main():
    results = {}

    for query in SEARCHES:
        print(f"Searching: {query}")
        try:
            root = fetch_feed(query)
            for item in root.findall(".//item"):
                title = clean_text(item.findtext("title"))
                link = item.findtext("link", "")
                description = clean_text(item.findtext("description"))
                pub_date = clean_text(item.findtext("pubDate"))

                if not title or not link:
                    continue

                score = score_item(title, description)
                if score == 0:
                    continue

                results[link] = {
                    "title": title,
                    "link": link,
                    "description": description[:500],
                    "date": pub_date,
                    "score": score
                }
        except Exception as error:
            print(f"Could not complete search '{query}': {error}")

    ranked = sorted(
        results.values(),
        key=lambda item: item["score"],
        reverse=True
    )[:30]

    output_dir = Path("research")
    output_dir.mkdir(exist_ok=True)

    today = datetime.now(NEPAL_TIME).strftime("%Y-%m-%d")
    report = output_dir / f"topics_{today}.md"

    lines = [
        f"# Paradoxes Research Report — {today}",
        "",
        f"Collected {len(results)} unique results.",
        "",
        "> These are research leads, not verified viral trends. "
        "Check original sources before scripting.",
        ""
    ]

    for number, item in enumerate(ranked, start=1):
        lines.extend([
            f"## {number}. {item['title']}",
            f"- Relevance score: {item['score']}",
            f"- Published: {item['date'] or 'Date not provided'}",
            f"- Source: {item['link']}",
            f"- Summary: {item['description'] or 'No summary available'}",
            ""
        ])

    if not ranked:
        lines.append("No matching results were collected today.")

    report.write_text("\n".join(lines), encoding="utf-8")
    print(f"Research report saved to: {report}")
    print(f"Number of ranked topics: {len(ranked)}")

if __name__ == "__main__":
    main()
