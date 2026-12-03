"""Fetch the channel's public feed and rewrite videos.json. On any error, keep the old file."""
import json, sys, urllib.request, xml.etree.ElementTree as ET, datetime
CHANNEL = "UCOYQTRbjagdRvVay90UfeVw"
URL = "https://www.youtube.com/feeds/videos.xml?channel_id=" + CHANNEL
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}

def parse(xml_bytes):
    out = []
    for e in ET.fromstring(xml_bytes).findall("a:entry", NS):
        vid = e.findtext("yt:videoId", default="", namespaces=NS)
        title = (e.findtext("a:title", default="", namespaces=NS) or "").strip()
        date = (e.findtext("a:published", default="", namespaces=NS) or "")[:10]
        if len(vid) != 11 or not title or "AO VIVO" in title.upper():
            continue
        out.append({"id": vid, "titulo": title.split(" | ")[0], "data": date or None})
    return out[:8]

def main(path="videos.json", source=None):
    try:
        data = open(source, "rb").read() if source else urllib.request.urlopen(
            urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
        videos = parse(data)
    except Exception as err:
        print("feed error, keeping current file:", err); return
    if len(videos) < 3:
        print("too few videos in feed, keeping current file"); return
    old = json.load(open(path, encoding="utf-8"))
    if old.get("videos") == videos:
        print("no change"); return
    json.dump({"atualizado": datetime.date.today().isoformat(), "videos": videos},
              open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("updated:", len(videos))

if __name__ == "__main__":
    main(*sys.argv[1:])
