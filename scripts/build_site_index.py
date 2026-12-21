#!/usr/bin/env python3
"""
Regenerates sitemap.xml and llms.txt at the repo root from every page on the site.

- Static pages are listed below (STATIC_PAGES, SERVICE_PAGES).
- Essays come from writing/posts/*.md, notes from notes/posts/*.md (YAML frontmatter:
  title, description, slug, date).

Runs automatically after build_writing.py and build_notes.py in GitHub Actions,
so a new essay or note always shows up in both files without manual edits.

Run: python3 scripts/build_site_index.py
"""

import os
import re
import glob
import datetime
import subprocess

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_URL = "https://widiginanjar.com"

# (path, priority, changefreq)
STATIC_PAGES = [
    ("/", "1.0", "weekly"),
    ("/services/", "0.9", "monthly"),
    ("/writing/", "0.9", "weekly"),
    ("/notes/", "0.8", "weekly"),
    ("/about.html", "0.8", "monthly"),
    ("/research/", "0.8", "monthly"),
    ("/research/bambu-tabah-tabanan.html", "0.7", "yearly"),
    ("/research/garut-housing-market-study.html", "0.7", "yearly"),
    ("/research/bamboo-value-chain-bali-west-java.html", "0.7", "yearly"),
    ("/research/village-waste-handover-framework.html", "0.7", "yearly"),
    ("/book.html", "0.6", "yearly"),
]

# (path, llms.txt title, llms.txt description)
SERVICE_PAGES = [
    ("/services/ngo.html", "SEO for NGOs & Mission-Driven Teams",
     "Technical SEO for NGOs, nonprofits, and social enterprises."),
    ("/services/b2b.html", "B2B SEO Strategy for Professional Services",
     "SEO and backlink strategy for consulting, research, and B2B firms."),
    ("/services/hospitality.html", "Restaurant SEO in Bali for Hospitality & F&B Brands",
     "Local SEO and Google Business Profile optimisation for restaurants, bars, and hospitality groups."),
    ("/services/ai-search-era.html", "AI Search Optimization & Citability",
     "Helping organisations get found and accurately cited by ChatGPT, Perplexity, and Google AI summaries."),
    ("/services/konsultan-seo-bali.html", "Konsultan SEO di Bali untuk Hotel, Restoran, dan Yayasan",
     "SEO services in Bahasa Indonesia for hotels, villas, restaurants, and foundations in Bali."),
]

LLMS_HEADER = """# Widi Ginanjar

> Works on community programs and the applied research around them, mostly on sustainability, in Indonesia. Also does SEO consulting for NGOs, B2B firms, hospitality brands, and organisations navigating AI search, and writes field notes and essays in Bahasa Indonesia. Background in community-based development (Delterra, YCAB, BIDUK) and in SEO and growth marketing (BetterPic, Runflow).
"""


def load_posts(folder, subfolder=""):
    posts = []
    target = os.path.join(ROOT, folder, "posts", subfolder) if subfolder else os.path.join(ROOT, folder, "posts")
    if not os.path.isdir(target):
        return posts
    for path in glob.glob(os.path.join(target, "*.md")):
        with open(path, "r", encoding="utf-8") as f:
            raw = f.read()
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n", raw, re.DOTALL)
        if not match:
            continue
        front = yaml.safe_load(match.group(1)) or {}
        front["slug"] = front.get("slug") or os.path.splitext(os.path.basename(path))[0]
        front["date"] = str(front.get("date", ""))[:10]
        # A republished essay is listed by the day it came back to this site.
        front["_sort"] = str(front.get("republished_date") or front["date"])[:10]
        posts.append(front)
    posts.sort(key=lambda p: p["_sort"], reverse=True)
    return posts


def valid_date(text):
    try:
        datetime.datetime.strptime(text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def url_block(loc, priority, changefreq, lastmod=""):
    lines = ["  <url>", f"    <loc>{loc}</loc>"]
    if lastmod and valid_date(lastmod):
        lines.append(f"    <lastmod>{lastmod}</lastmod>")
    lines += [f"    <changefreq>{changefreq}</changefreq>", f"    <priority>{priority}</priority>", "  </url>"]
    return "\n".join(lines)


def git_date(path):
    """Date of the last commit that touched path, as YYYY-MM-DD.

    Returns "" in a shallow clone (every file would get the same date) or
    when git is not available, so the sitemap simply leaves lastmod out.
    """
    try:
        shallow = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=ROOT,
                                 capture_output=True, text=True, check=True).stdout.strip()
        if shallow == "true":
            return ""
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", path], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout.strip()
        return out if valid_date(out) else ""
    except (OSError, subprocess.CalledProcessError):
        return ""


def static_lastmod(path, essays, notes):
    """lastmod for a static page: its last commit, or newer posts it lists."""
    file_path = "index.html" if path == "/" else path.lstrip("/")
    if file_path.endswith("/"):
        file_path += "index.html"
    dates = [git_date(file_path)]
    newest_essay = str(essays[0]["_sort"]) if essays else ""
    newest_note = str(notes[0]["_sort"]) if notes else ""
    if path == "/":
        dates += [newest_essay, newest_note]
    elif path == "/writing/":
        dates.append(newest_essay)
    elif path == "/notes/":
        dates.append(newest_note)
    dates = [d[:10] for d in dates if d and valid_date(d[:10])]
    return max(dates) if dates else ""


def build_sitemap(essays, en_essays, notes):
    blocks = [url_block(SITE_URL + path, pr, cf, static_lastmod(path, essays, notes))
              for path, pr, cf in STATIC_PAGES]
    blocks += [url_block(SITE_URL + path, "0.8", "monthly", static_lastmod(path, essays, notes))
               for path, _, _ in SERVICE_PAGES
               if os.path.exists(os.path.join(ROOT, path.lstrip("/")))]
    blocks += [url_block(f"{SITE_URL}/writing/{p['slug']}.html", "0.7", "yearly", p["date"]) for p in essays]
    blocks += [url_block(f"{SITE_URL}/writing/en/{p['slug']}.html", "0.7", "yearly", p["date"]) for p in en_essays]
    blocks += [url_block(f"{SITE_URL}/notes/{p['slug']}.html", "0.7", "yearly", p["date"]) for p in notes]
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + "\n".join(blocks) + "\n</urlset>\n")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(xml)
    print(f"Wrote sitemap.xml ({len(blocks)} URLs)")


def line(title, url, desc):
    title = str(title).strip()
    desc = str(desc).strip()
    return f"- [{title}]({url}): {desc}" if desc else f"- [{title}]({url})"


def essay_title(p):
    """Indonesian title, with the English translation in brackets when there is one."""
    title = str(p.get("title", "")).strip()
    return f"{title} (English: {str(p['title_en']).strip()})" if p.get("title_en") else title


def essay_desc(p, en_slug_set):
    """English summary first (llms.txt is read in English), then the Indonesian original, plus English URL if available."""
    id_desc = str(p.get("description", "")).strip()
    en_desc = str(p.get("description_en") or "").strip()
    base = f"{en_desc} Indonesian: {id_desc}" if en_desc else id_desc
    en_slug = str(p.get("en_slug") or "").strip()
    if en_slug and en_slug in en_slug_set:
        base += f" Full English edition: {SITE_URL}/writing/en/{en_slug}.html"
    return base


def build_llms(essays, en_essays, notes):
    en_slug_set = {p["slug"] for p in en_essays}
    parts = [LLMS_HEADER]

    parts.append("## Essays (field notes and essays, in Bahasa Indonesia, selected essays also in English)\n")
    parts.append(line("Essays index", f"{SITE_URL}/writing/", "All essays and field notes."))
    parts += [line(essay_title(p), f"{SITE_URL}/writing/{p['slug']}.html", essay_desc(p, en_slug_set)) for p in essays]

    parts.append("\n## Services\n")
    parts.append(line("Services overview", f"{SITE_URL}/services/", "SEO consulting: services and booking."))
    parts += [line(t, SITE_URL + path, d) for path, t, d in SERVICE_PAGES
              if os.path.exists(os.path.join(ROOT, path.lstrip("/")))]
    parts.append(line("About", f"{SITE_URL}/about.html", "Background, approach, and career history."))

    parts.append("\n## Research (field research and data work, in English)\n")
    parts.append(line("Research index", f"{SITE_URL}/research/", "Field research and data work: role, methods and scale. Findings belong to the organisations that ran the studies."))
    parts.append(line("Community knowledge of bambu tabah in Tabanan", f"{SITE_URL}/research/bambu-tabah-tabanan.html", "Data processing, analysis and FGD facilitation for an ethnobotany study by Bamboo Learning Center, funded by Yayasan KEHATI."))

    parts.append(line("Housing market survey for bamboo-frame homes in Garut", f"{SITE_URL}/research/garut-housing-market-study.html", "Survey coordination, data checks, conjoint analysis and reporting for the Bambu Baru consortium."))
    parts.append(line("Bamboo value chain study in Bali and West Java", f"{SITE_URL}/research/bamboo-value-chain-bali-west-java.html", "Data synthesis, a safeguards assessment and a bamboo supply model for a regional value chain study."))
    parts.append(line("Handover and monitoring for village waste services in Bali", f"{SITE_URL}/research/village-waste-handover-framework.html", "Measurable handover criteria and field monitoring and evaluation after handover, for Delterra's Rethinking Recycling program."))

    parts.append("\n## Notes (technical write-ups and case studies)\n")
    parts.append(line("Notes index", f"{SITE_URL}/notes/", "Full archive of write-ups on SEO, growth, and AI search."))
    parts += [line(p.get("title", ""), f"{SITE_URL}/notes/{p['slug']}.html", p.get("description", "")) for p in notes]

    parts.append("\n## Optional\n")
    parts.append(line("Book a free 30-minute look", f"{SITE_URL}/book.html", "Scheduling page for a free site review."))

    with open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")
    print(f"Wrote llms.txt ({len(essays)} essays, {len(notes)} notes)")


def main():
    essays = load_posts("writing")
    en_essays = load_posts("writing", "en")
    notes = load_posts("notes")
    build_sitemap(essays, en_essays, notes)
    build_llms(essays, en_essays, notes)


if __name__ == "__main__":
    main()
