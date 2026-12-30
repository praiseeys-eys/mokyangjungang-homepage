#!/usr/bin/env python3
"""유튜브 채널의 최근 설교 영상을 홈페이지 data/content.json에 반영합니다.

- 주일설교: 제목에 '주일설교' 또는 '주일예배'가 들어간 가장 최근 영상
- 금요기도회 설교: 제목에 '금요기도회' 또는 '금요예배'가 들어간 가장 최근 영상
- 각 구분마다 최근 4개까지만 남깁니다. 특별설교는 건드리지 않습니다.
"""
import argparse
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from pathlib import Path

HANDLE = "@mokyangjungang"
KEEP = 4
PREACHER = "엄용숙 담임목사"
CATEGORIES = {
    "sunday": ("주일설교", ("주일설교", "주일예배")),
    "friday": ("금요기도회 설교", ("금요기도회", "금요예배")),
}
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "media": "http://search.yahoo.com/mrss/",
}
BIBLE_RE = re.compile(
    r"([가-힣]{1,6}\s?\d+\s*[:장]\s*\d+(?:\s*[-~]\s*\d+)?(?:\s*절)?)"
)
DATE_RE = re.compile(r"^\d{4}[.\-/년]\s*\d{1,2}[.\-/월]\s*\d{1,2}일?$")


def fetch(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; MokyangHomepageBot/1.0)"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def channel_id():
    cid = os.environ.get("YOUTUBE_CHANNEL_ID", "").strip()
    if cid:
        return cid
    html = fetch(f"https://www.youtube.com/{HANDLE}")
    for pat in (r'"channelId":"(UC[\w-]+)"', r'"externalId":"(UC[\w-]+)"',
                r'channel/(UC[\w-]+)'):
        m = re.search(pat, html)
        if m:
            return m.group(1)
    raise SystemExit("유튜브 채널 ID를 찾지 못했습니다.")


def parse_feed(xml_text):
    root = ET.fromstring(xml_text)
    videos = []
    for entry in root.findall("atom:entry", NS):
        vid = entry.findtext("yt:videoId", "", NS).strip()
        title = entry.findtext("atom:title", "", NS).strip()
        published = entry.findtext("atom:published", "", NS).strip()
        desc = entry.findtext("media:group/media:description", "", NS) or ""
        if vid and title:
            videos.append({"id": vid, "title": title,
                           "published": published, "description": desc})
    return videos


def clean_title(raw, keywords):
    # [목양중앙교회]20261220주일예배 / 빌립보서 3:12-16 /제목:우리는 달려가고 있습니다
    m = re.search(r"제목\s*[:：]\s*(.+)$", raw)
    if m:
        return re.sub(r"#\S+", "", m.group(1)).strip()
    parts = [p.strip() for p in re.split(r"[|｜/]", raw) if p.strip()]
    kept = []
    for p in parts:
        if any(k in p for k in keywords) and len(p) <= 12:
            continue
        if DATE_RE.match(p):
            continue
        kept.append(p)
    title = kept[0] if kept else raw.strip()
    for k in keywords:
        title = title.replace(k, "").strip(" -|｜")
    title = re.sub(r"#\S+", "", title).strip()
    return title or raw.strip()


def bible_text(raw_title, description):
    for src in (raw_title, description):
        m = BIBLE_RE.search(src or "")
        if m:
            return re.sub(r"\s+", " ", m.group(1)).strip()
    return ""


def title_date(raw):
    m = re.search(r"(20\d{2})(\d{2})(\d{2})", raw)
    if m:
        return f"{m.group(1)}.{m.group(2)}.{m.group(3)}"
    return ""


def kst_date(published):
    try:
        dt = datetime.fromisoformat(published.replace("Z", "+00:00"))
    except ValueError:
        return ""
    return dt.astimezone(timezone(timedelta(hours=9))).strftime("%Y.%m.%d")


def pick(videos, keywords):
    for v in videos:  # RSS는 최신순
        t = v["title"]
        if "#shorts" in t.lower() or "쇼츠" in t:
            continue
        if any(k in t for k in keywords):
            return v
    return None


def update(content, category_key, video):
    label, keywords = CATEGORIES[category_key]
    sermons = content.get("sermons") or []
    url = f"https://youtu.be/{video['id']}"
    entry = {
        "category": label,
        "title": clean_title(video["title"], keywords),
        "text": bible_text(video["title"], video["description"]),
        "date": title_date(video["title"]) or kst_date(video["published"]),
        "preacher": PREACHER,
        "youtube_url": url,
    }
    # 같은 영상이 이미 있으면 그 항목을 새 내용으로 교체합니다.
    sermons = [s for s in sermons
               if video["id"] not in (s.get("youtube_url") or "")]
    # 해당 구분의 맨 앞에 넣습니다(최신순).
    idx = next((i for i, s in enumerate(sermons)
                if (s.get("category") or "주일설교") == label), len(sermons))
    sermons.insert(idx, entry)
    # 해당 구분은 최근 4개까지만 남깁니다.
    seen = 0
    trimmed = []
    for s in sermons:
        if (s.get("category") or "주일설교") == label:
            seen += 1
            if seen > KEEP:
                continue
        trimmed.append(s)
    content["sermons"] = trimmed
    return entry


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("category", choices=list(CATEGORIES))
    ap.add_argument("--content", default="data/content.json")
    ap.add_argument("--rss-file", help="테스트용 RSS 파일")
    args = ap.parse_args()

    if args.rss_file:
        xml_text = Path(args.rss_file).read_text(encoding="utf-8")
    else:
        xml_text = fetch(
            "https://www.youtube.com/feeds/videos.xml?channel_id="
            + channel_id()
        )
    videos = parse_feed(xml_text)
    label, keywords = CATEGORIES[args.category]
    video = pick(videos, keywords)
    if not video:
        print(f"{label} 영상을 찾지 못해 변경하지 않았습니다.")
        return 0

    path = Path(args.content)
    content = json.loads(path.read_text(encoding="utf-8"))
    # 가장 최근 영상이 이미 목록에 있으면 중복이므로 이번 주는 건너뛰고 다음 주로 미룹니다.
    if any(video["id"] in (s.get("youtube_url") or "")
           for s in (content.get("sermons") or [])):
        print(f"이미 올라간 영상이라 이번 주는 건너뜁니다: {video['title']}")
        return 0
    before = json.dumps(content, ensure_ascii=False, sort_keys=True)
    entry = update(content, args.category, video)
    after = json.dumps(content, ensure_ascii=False, sort_keys=True)
    if before == after:
        print("이미 최신 상태입니다:", entry["title"])
        return 0
    path.write_text(
        json.dumps(content, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"{label} 반영: {entry['title']} ({entry['date']}) {entry['youtube_url']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
