#!/usr/bin/env python3
"""
Build script: converts markdown files in notes/posts/*.md into fully
static, styled HTML pages under notes/*.html, and regenerates
notes/index.html listing all posts.

Write your posts as plain markdown with YAML frontmatter, like:

---
title: My Post Title
description: One-line SEO description, under ~160 chars.
tag: ai search
date: 2026-07-16
slug: my-post-title
sources:
  - title: "Some Source"
    url: "https://example.com/source"
    publisher: "Example Publisher"
---

Then normal markdown body below the second `---`.

Run: python3 scripts/build_notes.py
(This also runs automatically via GitHub Actions on every push that
touches notes/posts/*.md -- see .github/workflows/build-notes.yml)
"""

import os
import re
import glob
import json
import html
import math
import datetime
import urllib.parse
import yaml
import markdown

from rss import write_feed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS_DIR = os.path.join(ROOT, "notes", "posts")
OUTPUT_DIR = os.path.join(ROOT, "notes")
SITE_URL = "https://widiginanjar.com"
GA_ID = "G-XMWESDJT49"

ARTICLE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id={ga_id}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{ga_id}');
</script>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#FDFCFB">
<meta name="robots" content="index, follow">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,400..700;1,6..72,400..600&display=swap" onload="this.onload=null;this.rel='stylesheet'">
<noscript><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,400..700;1,6..72,400..600&display=swap" rel="stylesheet"></noscript>

<title>{seo_title} | Widi Ginanjar</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" type="application/rss+xml" title="SEO Notes by Widi Ginanjar" href="/notes/feed.xml">

<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="Widi Ginanjar">
<meta property="og:locale" content="en_US">
{og_image}
<meta name="twitter:card" content="{twitter_card}">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">

<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": {title_json},
  "author": {{
    "@type": "Person",
    "@id": "https://widiginanjar.com/#person",
    "name": "Widi Ginanjar",
    "url": "https://widiginanjar.com/about.html",
    "sameAs": ["https://linkedin.com/in/widiginanjar"]
  }},
  "publisher": {{ "@type": "Person", "name": "Widi Ginanjar" }},
  "mainEntityOfPage": "{canonical}",
  "datePublished": "{date}",
  "inLanguage": "en",{image_json}
  "description": {description_json}
}}
</script>

<style>
  :root {{
    --bg: #FFFFFF;
    --paper: #FFFFFF;
    --ink: #111111;
    --ink-soft: #6B6B6B;
    --accent: #111111;
    --accent-soft: #F2F2F2;
    --rule: #E4E4E4;
    --mono: 'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    --serif: 'Newsreader', Georgia, 'Times New Roman', serif;
    --sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: var(--sans);
    line-height: 1.65;
    -webkit-font-smoothing: antialiased;
  }}
  a {{ color: var(--accent); }}
  /* Links in the note body: thin grey underline, black on hover; links that leave the site get a small arrow. */
  article a {{ color: var(--ink); text-decoration: underline; text-decoration-color: #B8B8B8; text-decoration-thickness: 1px; text-underline-offset: 4px; transition: text-decoration-color 0.15s ease; }}
  article a:hover {{ text-decoration-color: var(--ink); text-decoration-thickness: 2px; }}
  article a[href^="http"]:not([href*="widiginanjar.com"])::after {{ content: "↗"; display: inline-block; margin-left: 0.15em; font-size: 0.72em; line-height: 1; vertical-align: 0.2em; color: var(--ink-soft); text-decoration: none; }}
  article a[href^="http"]:not([href*="widiginanjar.com"]):hover::after {{ color: var(--ink); }}
  a:hover {{ text-decoration: underline; }}
  .wrap {{ max-width: 1200px; margin: 0 auto; padding: 0 clamp(20px, 4.5vw, 48px); }}
  .art-hero {{ display: grid; grid-template-columns: 1fr minmax(0, 0.8fr); gap: 56px; align-items: center; padding-bottom: 48px; border-bottom: 1px solid var(--rule); }}
  .art-hero.no-cover {{ grid-template-columns: 1fr; }}
  .art-hero .cover {{ display: block; width: 100%; height: auto; aspect-ratio: 1200 / 630; object-fit: cover; border-radius: 12px; margin: 0; }}
  .art-body {{ max-width: 46em; padding: 48px 0 72px; }}
  .back-link {{
    font-family: var(--mono); font-size: 12.5px; color: var(--ink-soft);
    text-decoration: none; display: block; width: fit-content; margin: 32px 0 24px;
  }}
  .back-link:hover {{ color: var(--accent); }}
  .eyebrow {{
    font-family: var(--mono); font-size: 12px; letter-spacing: 0.06em;
    text-transform: lowercase; color: var(--accent); background: var(--accent-soft);
    display: inline-block; padding: 4px 10px; border-radius: 4px; margin-bottom: 20px;
  }}
  h1 {{
    font-family: var(--serif); font-weight: 600; font-size: clamp(28px, 3.6vw, 42px);
    line-height: 1.22; letter-spacing: -0.01em; margin: 0 0 16px;
  }}
  .meta {{ font-size: 13px; color: var(--ink-soft); margin: 0; }}
  article p {{ font-size: 16.5px; margin: 0 0 20px; }}
  article h2 {{ font-family: var(--serif); font-size: 22px; font-weight: 600; margin: 40px 0 14px; }}
  article h3 {{ font-family: var(--serif); font-size: 19px; font-weight: 600; line-height: 1.3; margin: 32px 0 12px; }}
  article strong {{ color: var(--ink); }}
  article ul, article ol {{ font-size: 16.5px; padding-left: 22px; margin: 0 0 20px; }}
  article li {{ margin-bottom: 8px; }}
  article table {{
    width: 100%; border-collapse: collapse; margin: 28px 0; font-size: 12.5px;
  }}
  article th {{
    text-align: left; font-family: var(--mono); font-size: 11px; text-transform: lowercase;
    letter-spacing: 0.02em; color: var(--ink-soft); background: var(--accent-soft);
    padding: 10px 14px; border-bottom: 1px solid var(--rule);
  }}
  article td {{
    padding: 9px 14px; border-bottom: 1px solid var(--rule); color: var(--ink);
  }}
  article tr:last-child td {{ border-bottom: none; }}
  article td:not(:first-child), article th:not(:first-child) {{ font-family: var(--mono); font-size: 13px; }}
  figure {{ margin: 32px 0; padding: 20px; background: var(--paper); border: 1px solid var(--rule); border-radius: 10px; }}
  figure svg, figure img {{ display: block; width: 100%; height: auto; }}
  figcaption {{ font-family: var(--mono); font-size: 11px; color: var(--ink-soft); text-align: center; margin-top: 10px; }}
  blockquote {{
    margin: 28px 0; padding-left: 18px; border-left: 2px solid var(--accent);
    font-size: 16px; color: var(--ink-soft); font-style: italic;
  }}
  blockquote p {{ margin: 0; font-size: inherit; color: inherit; font-style: inherit; }}
  .rule {{ border: none; border-top: 1px solid var(--rule); margin: 40px 0; }}
  .cta-box {{ background: var(--accent-soft); border-radius: 10px; padding: 24px 22px; margin-top: 8px; }}
  .cta-box p {{ margin: 0; font-size: 15px; }}
  .cta-box .cta-detail {{ color: var(--ink-soft); font-size: 13.5px; margin-top: 8px; }}
  .sources {{ margin-top: 48px; padding-top: 20px; border-top: 1px solid var(--rule); }}
  .sources h2 {{ font-size: 14px; margin: 0 0 12px; }}
  .sources ol {{ font-size: 13px; color: var(--ink-soft); padding-left: 20px; margin: 0; }}
  .sources li {{ margin-bottom: 6px; }}
  .author-box {{
    margin-top: 48px; padding: 22px 24px; background: var(--paper);
    border: 1px solid var(--rule); border-radius: 10px;
    display: flex; gap: 16px; align-items: flex-start;
  }}
  .author-box .avatar {{ width: 56px; height: 56px; flex-shrink: 0; display: inline-flex; align-items: center; justify-content: center; background: #111111; color: #FFFFFF; border-radius: 10px; font-family: var(--serif); font-weight: 600; font-size: 30px; line-height: 1; padding-bottom: 4px; box-sizing: border-box; }}
  .author-box .author-link + .author-link {{ margin-left: 6px; }}
  .cover {{ display: block; width: 100%; height: auto; aspect-ratio: 1200 / 630; object-fit: cover; border-radius: 10px; margin: 0 0 36px; }}
  .author-box .author-label {{
    font-family: var(--mono); font-size: 10.5px; text-transform: lowercase;
    color: var(--ink-soft); letter-spacing: 0.04em; margin: 0 0 4px;
  }}
  .author-box p {{ font-size: 13.5px; color: var(--ink-soft); margin: 0 0 12px; }}
  .author-box strong {{ color: var(--ink); }}
  .author-box .author-link {{
    display: inline-block;
    font-family: var(--mono);
    font-size: 12.5px;
    color: var(--accent);
    background: var(--accent-soft);
    padding: 5px 12px;
    border-radius: 6px;
    text-decoration: none;
  }}
  .author-box .author-link:hover {{ text-decoration: none; opacity: 0.85; }}

  @media (max-width: 760px) {{
    .art-hero {{ grid-template-columns: 1fr; gap: 24px; padding-bottom: 32px; }}
    .art-hero .cover {{ order: -1; }}
    .art-body {{ padding: 32px 0 48px; }}
  }}
  @media (max-width: 640px) {{
    h1 {{ font-size: clamp(22px, 7vw, 30px); line-height: 1.25; }}
    .meta {{ font-size: 12px; margin-bottom: 28px; }}
    article p {{ font-size: 15px; margin: 0 0 18px; }}
    article h2 {{ font-size: 19px; margin: 32px 0 12px; }}
    article h3 {{ font-size: 17px; margin: 28px 0 10px; }}
    article ul, article ol {{ font-size: 15px; }}
    blockquote {{ font-size: 14px; margin: 22px 0; }}
    .cta-box p {{ font-size: 14px; }}
    .cta-box .cta-detail {{ font-size: 12.5px; }}
    figcaption {{ font-size: 10px; }}
    article table {{ font-size: 11px; }}
    article th, article td {{ padding: 7px 8px; }}
    article td:not(:first-child), article th:not(:first-child) {{ font-size: 10px; }}
  }}
  .navwrap {{ max-width: 1200px; margin: 0 auto; padding: 0 clamp(20px, 4.5vw, 48px); }}
  nav.top {{ display: flex; justify-content: space-between; align-items: center; gap: 16px; padding: 20px 0; border-bottom: 1px solid var(--rule); flex-wrap: wrap; }}
  .nav-home {{ font-family: var(--mono); font-size: 13px; color: var(--ink); letter-spacing: 0.02em; text-decoration: none; }}
  .nav-links {{ display: flex; gap: 28px; flex-wrap: wrap; }}
  .nav-links a {{ font-size: 15px; font-weight: 600; color: var(--ink); border-bottom: 2px solid transparent; padding-bottom: 3px; text-decoration: none; }}
  .nav-links a:hover, .nav-home:hover {{ color: var(--accent); text-decoration: none; }}
  .nav-links a:hover {{ border-bottom-color: var(--accent); }}
  .site-foot {{ background: #111111; color: rgba(255,255,255,0.75); }}
  .site-foot-in {{ max-width: 1200px; margin: 0 auto; padding: 28px clamp(20px, 4.5vw, 48px) 32px; display: flex; justify-content: space-between; align-items: center; gap: 12px 32px; flex-wrap: wrap; font-size: 13.5px; }}
  .site-foot-in p {{ margin: 0; color: rgba(255,255,255,0.75); font-size: 13.5px; }}
  .site-foot .links {{ display: flex; gap: 22px; }}
  .site-foot .links a {{ display: inline-flex; align-items: center; justify-content: center; min-width: 32px; min-height: 32px; color: #E4E4E4; }}
  .site-foot .links a:hover {{ color: #FFFFFF; text-decoration: none; }}
  @media (max-width: 760px) {{ .nav-home {{ display: none; }} nav.top {{ justify-content: flex-end; }} }}
  @media (max-width: 420px) {{ .nav-links {{ gap: 14px; }} .nav-links a {{ font-size: 13px; }} }}
  /* shared nav: name on the left on every screen, lighter links */
  .nav-home {{ font-family: var(--serif) !important; font-weight: 700; font-size: 19px !important; letter-spacing: -0.01em !important; color: var(--ink); display: inline !important; text-decoration: none; }}
  nav.top .nav-links {{ gap: 24px; }}
  nav.top .nav-links a {{ font-size: 16px; font-weight: 600; color: var(--ink); }}
  nav.top .nav-links a[aria-current] {{ color: var(--accent); border-bottom-color: var(--accent); }}
  @media (max-width: 820px) {{ nav.top {{ justify-content: space-between !important; flex-wrap: nowrap !important; }} }}
  @media (max-width: 420px) {{ .nav-home {{ font-size: 15px !important; }} nav.top .nav-links {{ gap: 12px !important; }} nav.top .nav-links a {{ font-size: 13.5px !important; }} }}
  .subnav {{ display: flex; flex-wrap: wrap; gap: 6px 24px; padding: 12px 0; border-bottom: 1px solid var(--rule); font-size: 14.5px; }}
  .subnav a {{ color: var(--ink-soft); font-weight: 500; text-decoration: none; }}
  .subnav a:hover, .subnav a[aria-current] {{ color: var(--accent); text-decoration: none; }}
  .subnav a[aria-current] {{ font-weight: 600; }}
  @media (max-width: 420px) {{ .subnav {{ gap: 6px 16px; font-size: 13.5px; }} .subnav .long {{ display: none; }} }}
  .end-actions {{ display: flex; flex-wrap: wrap; gap: 12px; margin-top: 40px; padding-top: 28px; border-top: 1px solid var(--rule); }}
  .btn {{ display: inline-flex; align-items: center; gap: 8px; padding: 12px 18px; border-radius: 10px; border: 1px solid var(--rule); background: var(--paper); color: var(--ink); font-size: 15px; font-weight: 600; text-decoration: none; }}
  .btn:hover {{ border-color: var(--accent); color: var(--accent); text-decoration: none; }}
  .btn-primary {{ background: var(--accent); border-color: var(--accent); color: #FFFFFF; }}
  .btn-primary:hover {{ background: #000000; color: #FFFFFF; }}
  @media (max-width: 420px) {{ .end-actions .btn {{ flex: 1 1 100%; justify-content: center; }} }}
  .to-top {{ position: fixed; right: 16px; bottom: 16px; padding: 9px 14px; border-radius: 999px; background: var(--accent); color: #FFFFFF; font-size: 13.5px; font-weight: 600; text-decoration: none; opacity: 0; pointer-events: none; transition: opacity 0.2s ease; z-index: 10; }}
  .to-top.show {{ opacity: 0.92; pointer-events: auto; }}
  .to-top:hover {{ opacity: 1; text-decoration: none; color: #FFFFFF; }}
  .art-hero {{ margin-top: 40px; }}

  /* Type scale: body 17/16, lede 17/15.5, card title 20/18, card text 15.5/15, small 14, labels 12 */
  article p, article li {{ font-size: 17px; }}
  .meta, .cta-box .cta-detail, .author-box p, .sources ol {{ font-size: 14px; }}
  figcaption {{ font-size: 13px; }}
  @media (max-width: 600px) {{
    article p, article li {{ font-size: 16px; }}
    .meta, .cta-box .cta-detail, .author-box p, .sources ol {{ font-size: 13.5px; }}
    figcaption {{ font-size: 12.5px; }}
  }}
  /* Research in nav (Dec 2026): short SEO label on small phones so four links fit on one line */
  .nav-long {{ display: inline; }}
  @media (max-width: 480px) {{ .nav-long {{ display: none; }} }}
  /* Site-wide consistency (Dec 2026): labels in small caps without a box, card titles at
     one size, the same as the essay, research and notes lists. */
  .eyebrow {{ text-transform: uppercase; letter-spacing: 0.12em; background: none; padding: 0; border-radius: 0; font-size: 12px; }}
  .article-card .tag, .case-card .tag, .w-card .tag {{ font-size: 12px; }}
  .article-card h2, .case-card h2, .w-card:not(:first-child) .w-body h3 {{ font-size: 21px; line-height: 1.2; }}
  @media (max-width: 600px) {{ .article-card h2, .case-card h2, .w-card:not(:first-child) .w-body h3 {{ font-size: 21px; }} }}
  /* Articles: the nav stays at the top while reading, like Aeon, and the label gets a small tag icon. */
  .navwrap {{ position: sticky; top: 0; z-index: 50; background: var(--bg); box-shadow: 0 0 0 100vmax var(--bg); clip-path: inset(0 -100vmax); }}
  html {{ scroll-padding-top: 88px; }}
  .art-hero .eyebrow::before {{ content: ""; display: inline-block; width: 1em; height: 1em; margin-right: 0.5em; vertical-align: -0.15em; background: currentColor; -webkit-mask: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%220%200%2024%2024%22%20fill%3D%22none%22%20stroke%3D%22black%22%20stroke-width%3D%222%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%3E%3Cpath%20d%3D%22M12.586%202.586A2%202%200%200%200%2011.172%202H4a2%202%200%200%200-2%202v7.172a2%202%200%200%200%20.586%201.414l8.704%208.704a2.426%202.426%200%200%200%203.42%200l6.58-6.58a2.426%202.426%200%200%200%200-3.42z%22/%3E%3Ccircle%20cx%3D%227.5%22%20cy%3D%227.5%22%20r%3D%221.5%22/%3E%3C/svg%3E") center / contain no-repeat; mask: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%220%200%2024%2024%22%20fill%3D%22none%22%20stroke%3D%22black%22%20stroke-width%3D%222%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%3E%3Cpath%20d%3D%22M12.586%202.586A2%202%200%200%200%2011.172%202H4a2%202%200%200%200-2%202v7.172a2%202%200%200%200%20.586%201.414l8.704%208.704a2.426%202.426%200%200%200%203.42%200l6.58-6.58a2.426%202.426%200%200%200%200-3.42z%22/%3E%3Ccircle%20cx%3D%227.5%22%20cy%3D%227.5%22%20r%3D%221.5%22/%3E%3C/svg%3E") center / contain no-repeat; }}
  /* Wide screens (Dec 2026): the text column lines up with the title, and the author box sits
     beside it under the cover photo and stays in view while reading, so the right side of the
     page is no longer empty. Below 1100px nothing changes. */
  @media (min-width: 1100px) {{
    .art-hero:not(.no-cover), .art-body {{ grid-template-columns: minmax(0, 46em) minmax(260px, 1fr); column-gap: 64px; }}
    .art-body {{ display: grid; max-width: none; align-items: start; }}
    .art-body > * {{ grid-column: 1; }}
    .art-body > .author-box {{ grid-column: 2; grid-row: 1 / span 3; position: sticky; top: 150px; margin: 0; }}
  }}
  /* Nav, editorial finish (Dec 2026): menu labels in spaced capitals, like the small labels
     elsewhere on the site, and no rule under the nav. */
  nav.top {{ border-bottom: 0; }}
  nav.top .nav-links a {{ font-family: var(--mono); font-size: 13px; font-weight: 500; letter-spacing: 0.12em; text-transform: uppercase; }}
  @media (max-width: 420px) {{ nav.top .nav-links {{ gap: 12px !important; }} nav.top .nav-links a {{ font-size: 11px !important; letter-spacing: 0.06em; }} }}

  /* rebrand Dec 2026: wg mark, black and white nav, social icons (see BRAND_GUIDE.md section 2) */
  nav.top {{ display: flex !important; align-items: center !important; justify-content: space-between; flex-wrap: nowrap !important; gap: 16px; }}
  nav.top .nav-home, nav.top .nav-h1 a {{ display: inline-flex !important; align-items: center; gap: 10px; font-family: var(--serif) !important; font-weight: 600 !important; font-size: 19px !important; line-height: 1 !important; color: var(--ink); text-decoration: none; white-space: nowrap; }}
  nav.top .nav-h1 {{ margin: 0; font-size: inherit; line-height: 1; }}
  nav.top .wg {{ display: inline-flex; align-items: center; justify-content: center; width: 28px; height: 28px; flex-shrink: 0; background: #111111; color: #FFFFFF; border-radius: 5px; font-family: var(--serif); font-weight: 600; font-size: 16px; line-height: 1; letter-spacing: -0.01em; padding-bottom: 2px; box-sizing: border-box; }}
  nav.top .nav-links {{ display: flex; align-items: center; margin-left: auto; }}
  nav.top .nav-links a {{ line-height: 1; padding-bottom: 0 !important; }}
  nav.top .nav-social {{ display: flex; align-items: center; gap: 16px; padding-left: 24px; margin-left: 4px; border-left: 1px solid #E4E4E4; height: 18px; }}
  nav.top .nav-social a {{ display: flex; color: #111111; }}
  nav.top .nav-social a:hover {{ opacity: 0.6; }}
  @media (max-width: 1000px) {{ nav.top .nav-social {{ display: none; }} }}
  @media (max-width: 420px) {{ nav.top .nav-home, nav.top .nav-h1 a {{ font-size: 15px !important; gap: 8px; }} nav.top .wg {{ width: 24px; height: 24px; font-size: 14px; }} }}
  @media (max-width: 420px) {{ nav.top .nav-links {{ flex-wrap: nowrap !important; gap: 10px !important; }} nav.top .nav-links a {{ letter-spacing: 0.03em !important; white-space: nowrap; }} }}
  @media (max-width: 374px) {{ nav.top .nav-home .wg + *, nav.top .nav-name {{ display: none; }} }}
  /* bigger nav on computers (Dec 2026): the nav no longer looks lost over full-width photos */
  @media (min-width: 1001px) {{
    nav.top {{ padding-top: 18px !important; padding-bottom: 18px !important; }}
    nav.top .nav-home, nav.top .nav-h1 a {{ font-size: 19px !important; gap: 10px !important; }}
    nav.top .wg {{ width: 28px; height: 28px; font-size: 16px; border-radius: 5px; }}
    nav.top .nav-links {{ gap: 24px !important; }}
    nav.top .nav-links a {{ font-size: 12.5px !important; letter-spacing: 0.11em !important; }}
    nav.top .nav-social {{ gap: 16px; padding-left: 22px; height: 18px; }}
    nav.top .nav-social svg {{ width: 17px; height: 17px; }}
  }}
  /* type system (Dec 2026, BRAND_GUIDE.md section 3): article text in Newsreader like Aeon, side notes and short text in Inter */
  article > p:not(.pull), article > ul > li, article > ol > li, article > blockquote p, main.content > p, main.content > ul > li, main.content > ol > li, main.content > .intro > p {{ font-family: var(--serif); font-weight: 400; font-size: 17.5px; line-height: 1.72; color: #111111; }}
  article > h2, main.content > h2 {{ font-family: var(--serif); font-weight: 600; font-size: 24px; line-height: 1.25; letter-spacing: -0.005em; }}
  article > h3, main.content > h3 {{ font-family: var(--serif); font-weight: 600; font-size: 20px; line-height: 1.3; }}
  article strong, main.content strong {{ font-weight: 600; }}
  article p:has(> img) em {{ font-family: var(--sans); }}
  /* SEO pages (Dec 2026): the same look as essays and research. Photo header with the title on it,
     plain mono sub-menu, borderless cards, and the call to action as one line under a black rule. */
  nav.subnav {{ border-bottom: 1px solid var(--rule); }}
  nav.subnav a {{ font-family: var(--mono) !important; font-size: 12px !important; font-weight: 400 !important; letter-spacing: 0.12em; text-transform: uppercase; color: var(--ink-soft) !important; }}
  nav.subnav a[aria-current] {{ color: var(--ink) !important; text-decoration: underline; text-underline-offset: 5px; }}
  .cta-box {{ background: none !important; border: 0 !important; border-top: 1px solid #111111 !important; border-radius: 0 !important; box-shadow: none !important; padding: 24px 0 8px !important; }}
  .cta-box > p:first-child {{ font-family: var(--serif); font-weight: 600; font-size: 20px; line-height: 1.3; letter-spacing: -0.01em; color: var(--ink); margin: 0 0 10px; }}
  .cta-box > p:first-child strong {{ font-weight: 600; }}
  .cta-box a {{ color: var(--ink); text-decoration: underline; text-underline-offset: 4px; }}
  .cta-box .cta-detail {{ font-family: var(--sans); font-size: 15px; color: var(--ink-soft); }}
  .band-cta {{ background: #FFFFFF !important; }}
  .diagnostic {{ background: none !important; border: 0 !important; border-top: 1px solid #111111 !important; border-radius: 0 !important; box-shadow: none !important; padding: 20px 0 0 !important; }}
  .svc-hero img {{ border-radius: 0; }}
  @media (min-width: 761px) {{
    .svc-hero {{ position: relative; display: grid; grid-template-columns: 1fr; width: 100vw; margin: 24px 0 0 calc(50% - 50vw); padding: 0; border: 0; min-height: min(70vh, 640px); align-items: end; overflow: hidden; background: #111111; gap: 0; }}
    .svc-hero > * {{ grid-area: 1 / 1; }}
    .svc-hero img {{ width: 100%; height: 100%; aspect-ratio: auto; object-fit: cover; filter: brightness(0.5) saturate(0.9); }}
    .svc-hero > div {{ position: relative; z-index: 2; color: #FFFFFF; text-align: center; max-width: 900px; margin: 0 auto; padding: 0 24px 56px; text-shadow: 0 1px 12px rgba(0, 0, 0, 0.45); }}
    .svc-hero h1 {{ color: #FFFFFF; font-size: clamp(36px, 4.4vw, 56px); line-height: 1.08; }}
    .svc-hero .lede {{ color: rgba(255, 255, 255, 0.92); max-width: 36em; margin: 14px auto 0; }}
    .svc-hero .eyebrow {{ color: #FFFFFF; opacity: 0.9; }}
  }}
  /* SEO Consulting overview page */
  .band-hero {{ background: #FFFFFF !important; }}
  header.hero {{ display: block !important; padding: 40px 0 36px !important; border-bottom: 0 !important; }}
  header.hero .hero-left h1 {{ font-size: clamp(34px, 4vw, 52px) !important; line-height: 1.1 !important; max-width: 14em; }}
  header.hero .hero-left .eyebrow {{ display: none; }}
  header.hero .subhead {{ font-size: 18px !important; color: var(--ink) !important; max-width: 36em; }}
  header.hero .hero-right {{ border: 0 !important; padding: 0 !important; margin-top: 14px !important; max-width: 36em; }}
  header.hero .framing {{ font-size: 16px !important; color: var(--ink-soft) !important; }}
  .cards .card {{ border: 0 !important; background: none !important; box-shadow: none !important; border-radius: 0 !important; }}
  .cards .card .thumb {{ box-shadow: inset 0 0 0 1px rgba(0, 0, 0, 0.08); }}
  .cards .card .card-body {{ padding: 22px 0 0 !important; }}
  .cards .card h2 {{ font-size: 21px !important; line-height: 1.18 !important; }}
  .cards .card .go-arrow {{ display: none !important; }}
  .cards .card .desc {{ font-size: 15px !important; color: var(--ink) !important; }}
  .svc-more section {{ border-top: 1px solid var(--rule) !important; }}
  /* footer (Dec 2026): light grey with link columns, like Aeon */
  footer.sitefoot {{ display: block; padding: 0; margin: 0; border: 0; max-width: none; width: auto; background: #F4F4F4; color: #5C5C5C; font-family: var(--sans); font-size: 14px; line-height: 1.6; text-align: left; }}
  .sitefoot-in {{ max-width: 1200px; margin: 0 auto; padding: 48px clamp(20px, 4.5vw, 48px) 32px; display: grid; grid-template-columns: repeat(3, minmax(0, 200px)); gap: 28px 32px; }}
  .sitefoot .sf-col {{ display: flex; flex-direction: column; align-items: flex-start; }}
  .sitefoot .sf-h {{ font-family: var(--mono); font-size: 11.5px; letter-spacing: 0.14em; text-transform: uppercase; color: #111111; margin: 0 0 12px; }}
  .sitefoot .sf-col a {{ color: #5C5C5C; text-decoration: none; padding: 3px 0; }}
  .sitefoot .sf-col a:hover {{ color: #111111; text-decoration: underline; text-underline-offset: 3px; }}
  .sitefoot .sf-end {{ grid-column: 1 / -1; display: flex; justify-content: space-between; align-items: center; gap: 16px; border-top: 1px solid #E4E4E4; padding-top: 20px; margin-top: 8px; }}
  .sitefoot .sf-mark {{ display: inline-flex; align-items: center; gap: 10px; font-family: var(--serif); font-weight: 600; font-size: 17px; color: #111111; text-decoration: none; }}
  .sitefoot .wg {{ display: inline-flex; align-items: center; justify-content: center; width: 26px; height: 26px; background: #111111; color: #FFFFFF; border-radius: 5px; font-family: var(--serif); font-weight: 600; font-size: 15px; line-height: 1; padding-bottom: 2px; box-sizing: border-box; }}
  @media (max-width: 600px) {{ .sitefoot-in {{ grid-template-columns: 1fr 1fr; padding-top: 40px; }} }}
  /* newsletter sign-up in the footer (Buttondown, username widiginanjar), like Aeon */
  .sitefoot-in {{ grid-template-columns: repeat(3, minmax(0, 180px)) minmax(260px, 1fr) !important; }}
  .sitefoot .sf-news {{ max-width: 380px; justify-self: end; width: 100%; }}
  .sitefoot .sf-news-text {{ font-family: var(--serif); font-size: 18px; line-height: 1.35; color: #111111; margin: 0 0 14px; }}
  .sitefoot .sf-label {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }}
  .sitefoot .sf-form {{ display: flex; gap: 8px; }}
  .sitefoot .sf-form input[type="email"] {{ flex: 1; min-width: 0; font: inherit; font-size: 15px; padding: 11px 12px; border: 1px solid #BDBDBD; border-radius: 0; background: #FFFFFF; color: #111111; }}
  .sitefoot .sf-form input[type="email"]:focus {{ outline: 2px solid #111111; outline-offset: 1px; border-color: #111111; }}
  .sitefoot .sf-form button {{ font-family: var(--sans); font-size: 15px; font-weight: 500; padding: 11px 16px; border: 0; border-radius: 0; background: #111111; color: #FFFFFF; cursor: pointer; white-space: nowrap; }}
  .sitefoot .sf-form button:hover {{ background: #000000; }}
  .sitefoot .sf-news-note {{ font-size: 12.5px; color: #6B6B6B; margin: 10px 0 0; }}
  @media (max-width: 900px) {{ .sitefoot-in {{ grid-template-columns: repeat(3, minmax(0, 1fr)) !important; }} .sitefoot .sf-news {{ grid-column: 1 / -1; justify-self: start; max-width: 460px; }} }}
  @media (max-width: 600px) {{ .sitefoot-in {{ grid-template-columns: 1fr 1fr !important; }} }}
  /* Aeon touches (Dec 2026): covers turn black and white on hover, hero photos sharpen from a blur on load */
  @media (hover: hover) {{
    .w-card .thumb, .article-card .thumb, .case-card .thumb, .card .thumb, .r-card .thumb {{ transition: filter 0.35s ease; }}
    html .w-card:hover .thumb, html .article-card:hover .thumb, html .case-card:hover .thumb, html .card:hover .thumb, html .r-card:hover .thumb {{ filter: grayscale(1) contrast(1.08); }}
    html .w-card:hover h3, html .r-card:hover h3, html .article-card:hover h2, html .case-card:hover h2, html .card:hover h2 {{ color: #6B6B6B; text-decoration: none; }}
  }}
  .feat img, .art-hero .cover {{ transition: filter 0.9s ease, transform 0.9s ease; }}
  .js-blur .feat img:not(.is-loaded), .js-blur .art-hero .cover:not(.is-loaded) {{ filter: blur(24px); transform: scale(1.04); }}
  .js-blur .art-hero:not(.no-cover) .cover:not(.is-loaded) {{ filter: blur(24px) brightness(0.5) saturate(0.9); }}
  @media (max-width: 600px) {{
    article > p:not(.pull), article > ul > li, article > ol > li, main.content > p, main.content > ul > li, main.content > ol > li, main.content > .intro > p {{ font-size: 17px; line-height: 1.65; }}
    article > h2, main.content > h2 {{ font-size: 21px; }}
    article > h3, main.content > h3 {{ font-size: 18px; }}
  }}
  /* SEO notes use the essay layout (Dec 2026): full-width cover with the title on it,
     a side column on the left (topic, date, length, author), the text on the right,
     and three more notes at the end. */
  .art-hero:not(.no-cover) {{ position: relative; display: grid; grid-template-columns: 1fr; width: 100vw; margin: 0 0 0 calc(50% - 50vw); padding: 0; border: 0; min-height: min(78vh, 720px); align-items: end; overflow: hidden; background: #111111; gap: 0; }}
  .art-hero:not(.no-cover) > * {{ grid-area: 1 / 1; }}
  .art-hero:not(.no-cover) .cover {{ width: 100%; height: 100%; aspect-ratio: auto; border-radius: 0; object-fit: cover; margin: 0; filter: brightness(0.5) saturate(0.9); }}
  .art-hero:not(.no-cover) > div {{ position: relative; z-index: 3; color: #FFFFFF; text-align: center; max-width: 880px; margin: 0 auto; padding: 0 24px 46px; text-shadow: 0 1px 12px rgba(0, 0, 0, 0.45); }}
  .art-hero:not(.no-cover) h1 {{ color: #FFFFFF; }}
  .art-hero:not(.no-cover) .meta {{ color: rgba(255, 255, 255, 0.85); }}
  .art-hero:not(.no-cover) .eyebrow {{ color: #FFFFFF; opacity: 0.9; }}
  .art-hero.no-cover {{ display: block; padding: 56px 0 32px; border-bottom: 1px solid var(--rule); }}
  .art-hero h1 {{ font-family: var(--serif); font-weight: 600; letter-spacing: -0.01em; font-size: clamp(32px, 4.4vw, 52px); line-height: 1.1; }}
  .art-hero .meta {{ font-family: var(--sans); font-size: 15px; }}
  .art-body {{ max-width: 680px; margin: 0 auto; padding: 56px 0 72px; display: grid; grid-template-columns: minmax(0, 1fr); column-gap: 0; }}
  .art-body > .art-side {{ order: 10; margin-top: 48px; padding-top: 28px; border-top: 1px solid var(--rule); }}
  .art-side dl {{ margin: 0; }}
  .art-side dt {{ font-family: var(--mono); font-size: 11.5px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--ink-soft); margin: 0 0 6px; }}
  .art-side dd {{ font-family: var(--sans); font-size: 15px; line-height: 1.55; color: var(--ink); margin: 0 0 22px; }}
  .art-side dd a {{ color: var(--ink); text-decoration: underline; text-decoration-color: #BDBDBD; text-underline-offset: 3px; }}
  .art-side .author-box {{ position: static; display: flex; flex-direction: column; gap: 12px; margin: 0; padding: 20px 0 0; border: 0; border-top: 1px solid var(--rule); border-radius: 0; background: none; box-shadow: none; }}
  .art-side .author-box .avatar {{ width: 40px; height: 40px; font-size: 22px; border-radius: 7px; padding-bottom: 3px; }}
  .art-side .author-box p {{ font-size: 14px; }}
  @media (min-width: 1100px) {{
    .art-hero:not(.no-cover), .art-body {{ column-gap: clamp(40px, 4.5vw, 64px); }}
    .art-body {{ width: min(1040px, 100%); max-width: none; grid-template-columns: minmax(210px, 240px) minmax(0, 660px); justify-content: space-between; }}
    .art-body > * {{ grid-column: 2; }}
    .art-body > .art-side {{ grid-column: 1; grid-row: 1 / span 10; align-self: start; position: sticky; top: 32px; order: 0; margin-top: 4px; padding-top: 0; border-top: 0; }}
    .art-hero.no-cover {{ width: min(1040px, 100%); margin: 0 auto; }}
    .art-hero.no-cover > div {{ width: min(660px, 100%); margin-left: auto; }}
  }}
  @media (max-width: 760px) {{
    .art-hero:not(.no-cover) {{ min-height: 0; align-items: start; background: none; }}
    .art-hero:not(.no-cover) > * {{ grid-area: auto; }}
    .art-hero:not(.no-cover) .cover {{ order: -1; height: auto; aspect-ratio: 16 / 9; filter: none; }}
    .art-hero:not(.no-cover) > div {{ color: var(--ink); text-align: left; text-shadow: none; max-width: none; margin: 0 clamp(20px, 4.5vw, 48px); padding: 28px 0 24px; }}
    .art-hero:not(.no-cover) h1 {{ color: var(--ink); font-size: 28px; line-height: 1.15; }}
    .art-hero:not(.no-cover) .meta {{ color: var(--ink-soft); }}
    .art-hero:not(.no-cover) .eyebrow {{ color: var(--ink); opacity: 1; }}
    .art-body {{ padding-top: 8px; }}
  }}
  /* nav over the cover photo, the same as essays (computer only) */
  .cover-caption {{ font-family: var(--sans); font-size: 12.5px; line-height: 1.45; color: var(--ink-soft); text-align: right; margin: 10px 0 0; }}
  @media (max-width: 760px) {{ .cover-caption {{ text-align: left; font-size: 12px; margin: -22px 0 24px; }} }}
  @media (min-width: 761px) {{
    body:has(.art-hero:not(.no-cover)) .navwrap {{ position: absolute !important; top: 0; left: 0; right: 0; background: transparent !important; box-shadow: none !important; clip-path: none !important; z-index: 60; }}
    body:has(.art-hero:not(.no-cover)) nav.top, body:has(.art-hero:not(.no-cover)) .subnav {{ background: transparent !important; box-shadow: none !important; border-bottom-color: rgba(255, 255, 255, 0.25) !important; }}
    body:has(.art-hero:not(.no-cover)) nav.top a, body:has(.art-hero:not(.no-cover)) .subnav a {{ color: #FFFFFF !important; }}
    body:has(.art-hero:not(.no-cover)) nav.top .wg {{ background: #FFFFFF; color: #111111; }}
    body:has(.art-hero:not(.no-cover)) nav.top .nav-social {{ border-left-color: rgba(255, 255, 255, 0.45); }}
    body:has(.art-hero:not(.no-cover)) nav.top .nav-links a[aria-current] {{ border-bottom-color: #FFFFFF !important; }}
    .art-hero:not(.no-cover)::before {{ content: ""; position: absolute; left: 0; right: 0; top: 0; height: 200px; background: linear-gradient(rgba(0, 0, 0, 0.55), rgba(0, 0, 0, 0)); z-index: 2; pointer-events: none; }}
    .art-hero:not(.no-cover) {{ min-height: min(66vh, 580px); }}
    .art-hero:not(.no-cover) h1 {{ font-size: clamp(34px, 3.5vw, 46px); line-height: 1.1; }}
  }}
  /* More notes: three more notes at the end, the same cards as Baca juga on essays */
  .related {{ width: min(1040px, 100%); margin: 0 auto; border-top: 1px solid #111111; padding: 24px 0 80px; }}
  .related-head {{ font-family: var(--mono); font-size: 13px; font-weight: 400; letter-spacing: 0.14em; text-transform: uppercase; color: var(--ink); margin: 0 0 28px; }}
  .related-cards {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 40px 32px; }}
  .r-card {{ display: flex; flex-direction: column; color: var(--ink); text-decoration: none; }}
  .r-card:hover {{ text-decoration: none; }}
  .r-card .thumb {{ display: block; width: 100%; aspect-ratio: 16 / 9; background: #F2F2F2 center / cover no-repeat; box-shadow: inset 0 0 0 1px rgba(0, 0, 0, 0.08); margin-bottom: 20px; border: 0; }}
  .r-card .r-tag {{ font-family: var(--mono); font-size: 13px; letter-spacing: 0.02em; color: var(--ink); }}
  .r-card h3 {{ font-family: var(--serif); font-weight: 600; font-size: 21px; line-height: 1.18; letter-spacing: -0.01em; margin: 8px 0 10px; color: var(--ink); transition: color 0.2s ease; }}
  .r-card p {{ font-family: var(--sans); font-size: 15px; line-height: 1.48; color: var(--ink); margin: 0; }}
  @media (max-width: 1000px) {{ .related-cards {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} .r-card:nth-child(3) {{ display: none; }} }}
  @media (max-width: 640px) {{ .related-cards {{ grid-template-columns: 1fr; gap: 36px; }} .r-card:nth-child(3) {{ display: flex; }} .r-card h3 {{ font-size: 22px; }} }}

  /* Editorial Field Notebook v2 Crisp Edition (Dec 2026, BRAND_GUIDE.md):
     Crisp Gallery Ivory #FDFCFB, Soft Warm Paper #F5F2EC, Deep Ink #111110,
     5% Editorial Terracotta #A63A22, open wg. colophon, full-width crystal-clear
     heroes, and Newsreader Display Optical Size (opsz 6..72). */
  :root {{
    --bg: #FDFCFB;
    --paper: #FDFCFB;
    --paper-soft: #F5F2EC;
    --ink: #111110;
    --ink-soft: #57534E;
    --accent: #A63A22;
    --accent-soft: #F7ECE8;
    --rule: #E6E2DA;
    --forest: #111110;
    --mint: #B8B2A8;
  }}
  html, body {{
    background: var(--bg);
    color: var(--ink);
    font-optical-sizing: auto;
    text-rendering: optimizeLegibility;
  }}
  a {{ color: var(--ink); }}
  .topbar, .navwrap {{ background: var(--bg); box-shadow: 0 0 0 100vmax var(--bg); }}
  .band-cta, .band-hero {{ background: var(--bg) !important; }}
  nav.top .nav-home, nav.top .nav-h1 a, .sitefoot .sf-mark {{
    align-items: baseline !important;
  }}
  nav.top .nav-links a:hover, nav.top .nav-home:hover, nav.top .nav-h1 a:hover {{ color: var(--ink); }}
  nav.top .nav-links a:hover, nav.top .nav-links a[aria-current] {{ color: var(--ink); border-bottom-color: var(--accent); }}
  nav.top .nav-social {{ border-left-color: var(--rule); }}
  nav.top .nav-social a {{ color: var(--ink); }}
  nav.top .wg, .sitefoot .wg {{
    display: inline-flex !important;
    align-items: baseline !important;
    justify-content: flex-start !important;
    width: auto !important;
    height: auto !important;
    background: transparent !important;
    color: var(--ink) !important;
    border-radius: 0 !important;
    padding: 0 !important;
    font-family: var(--serif) !important;
    font-optical-sizing: auto !important;
    font-weight: 700 !important;
    font-size: 21px !important;
    letter-spacing: -0.02em !important;
    line-height: 1 !important;
  }}
  nav.top .wg::after, .sitefoot .wg::after {{
    content: ".";
    color: var(--accent);
  }}
  .sitefoot .wg {{ font-size: 19px !important; }}
  @media (min-width: 1001px) {{
    nav.top .wg {{ font-size: 21px !important; width: auto !important; height: auto !important; border-radius: 0 !important; }}
  }}
  @media (max-width: 420px) {{
    nav.top .wg {{ font-size: 17px !important; width: auto !important; height: auto !important; }}
  }}

  /* Full-width crystal-clear heroes: 100% natural color clarity (zero grey fog),
     localized top/bottom scrims only behind white text */
  .feat img, .art-hero:not(.no-cover) .cover, .svc-hero img {{
    filter: contrast(1.04) saturate(1.04) !important;
  }}
  .js-blur .feat img:not(.is-loaded),
  .js-blur .art-hero .cover:not(.is-loaded),
  .js-blur .art-hero:not(.no-cover) .cover:not(.is-loaded) {{
    filter: blur(20px) contrast(1.04) saturate(1.04) !important;
    transform: scale(1.03);
  }}
  .feat::after {{
    background: radial-gradient(ellipse 80% 55% at 50% 78%, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 100%),
                linear-gradient(to top, rgba(0,0,0,0.68) 0%, rgba(0,0,0,0.26) 44%, rgba(0,0,0,0) 74%) !important;
  }}
  .feat-in {{
    z-index: 3 !important;
  }}
  .feat h2 {{
    font-family: var(--serif) !important;
    font-optical-sizing: auto !important;
    font-weight: 700 !important;
    font-size: clamp(30px, 3.3vw, 44px) !important;
    line-height: 1.08 !important;
    letter-spacing: -0.02em !important;
    text-shadow: 0 2px 18px rgba(0,0,0,0.42) !important;
  }}
  .feat-q {{
    color: #FFFFFF !important;
    opacity: 0.98 !important;
    text-shadow: 0 1px 12px rgba(0,0,0,0.45) !important;
  }}
  @media (min-width: 761px) {{
    body:has(.art-hero:not(.no-cover)) .navwrap, body:has(.feat) .wrap.topbar {{
      background: transparent !important;
      box-shadow: none !important;
    }}
    body:has(.art-hero:not(.no-cover)) nav.top .wg, body:has(.feat) nav.top .wg {{
      background: transparent !important;
      color: #FFFFFF !important;
    }}
    body:has(.art-hero:not(.no-cover)) nav.top .wg::after, body:has(.feat) nav.top .wg::after {{
      color: #E88468 !important;
    }}
    .art-hero:not(.no-cover)::before, .feat::before {{
      height: 140px !important;
      background: linear-gradient(to bottom, rgba(0,0,0,0.52) 0%, rgba(0,0,0,0.16) 58%, rgba(0,0,0,0) 100%) !important;
      z-index: 2 !important;
    }}
    .art-hero:not(.no-cover)::after {{
      content: "";
      position: absolute;
      inset: 0;
      background: radial-gradient(ellipse 80% 55% at 50% 78%, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 100%),
                  linear-gradient(to top, rgba(0,0,0,0.68) 0%, rgba(0,0,0,0.26) 45%, rgba(0,0,0,0) 76%) !important;
      z-index: 1;
      pointer-events: none;
    }}
    .art-hero:not(.no-cover) > div {{
      z-index: 3 !important;
      text-shadow: 0 2px 18px rgba(0,0,0,0.42) !important;
    }}
    .art-hero:not(.no-cover) h1 {{
      font-family: var(--serif) !important;
      font-optical-sizing: auto !important;
      font-weight: 700 !important;
      letter-spacing: -0.02em !important;
    }}
    .art-hero:not(.no-cover) .eyebrow {{
      color: #FFFFFF !important;
    }}
  }}
  @media (max-width: 760px) {{
    .art-hero:not(.no-cover)::before, .art-hero:not(.no-cover)::after {{
      content: none !important;
      display: none !important;
    }}
    .art-hero .eyebrow, .art-hero:not(.no-cover) .eyebrow {{
      color: var(--accent) !important;
    }}
    .art-hero h1, .art-hero:not(.no-cover) h1 {{
      font-weight: 700 !important;
      letter-spacing: -0.018em !important;
    }}
  }}

  /* Prose, drop caps, pull quotes & links: crisp #111110 ink + 5% terracotta rule/underline */
  article > p:not(.pull), article > ul > li, article > ol > li, article > blockquote p,
  main.content > p, main.content > ul > li, main.content > ol > li, main.content > .intro > p,
  article p, article li {{
    color: var(--ink);
    font-optical-sizing: auto;
  }}
  article > h2, main.content > h2, article > h3, main.content > h3, h1 {{
    font-optical-sizing: auto;
  }}
  article a, main.content a, .about-text a, .side-bio a, .author-line a {{
    color: var(--ink);
    text-decoration: underline;
    text-decoration-color: var(--accent);
    text-decoration-thickness: 1.5px;
    text-underline-offset: 3px;
    background: none;
  }}
  article a:hover, main.content a:hover, .about-text a:hover, .side-bio a:hover, .author-line a:hover {{
    color: var(--accent);
    background: var(--accent-soft);
    text-decoration-thickness: 2px;
  }}
  article > p:first-child:not(.no-cap)::first-letter {{
    font-family: var(--serif);
    float: left;
    font-size: 3.4em;
    line-height: 0.82;
    margin: 0.08em 0.1em 0 0;
    color: var(--ink) !important;
    font-weight: 700 !important;
  }}
  article p.pull {{
    color: var(--ink) !important;
    border-left: 2.5px solid var(--accent);
    padding-left: 20px !important;
  }}
  article blockquote, blockquote {{
    border-left: 2px solid var(--accent) !important;
    color: var(--ink-soft);
  }}

  /* Essay colophon, appreciate button & tag filters */
  .essay-colophon {{ border-top-color: var(--rule); border-bottom-color: var(--rule); }}
  .essay-colophon .reply-line {{ color: var(--ink); }}
  .essay-colophon .reply-line a {{
    color: var(--ink);
    text-decoration-color: var(--accent);
  }}
  .essay-colophon .reply-line a:hover {{
    color: var(--accent);
    background: var(--accent-soft);
    text-decoration-color: var(--accent);
  }}
  .like-btn {{
    background: transparent !important;
    border: 1px solid #CFC9BE !important;
    color: var(--ink) !important;
  }}
  .like-btn:hover {{
    background: var(--paper-soft) !important;
    border-color: var(--ink) !important;
  }}
  .like-btn.is-liked {{
    background: var(--ink) !important;
    border-color: var(--ink) !important;
    color: #FDFCFB !important;
  }}
  .like-btn.is-liked .heart-solid {{
    color: #E88468 !important;
  }}
  appreciate-button {{
    --appreciate-default: #57534E;
    --appreciate-hover: #A63A22;
    --appreciate-clicked: #A63A22;
    --appreciate-full: #A63A22;
  }}
  .colophon-share .share-link {{
    color: var(--ink);
    text-decoration-color: #CFC9BE;
  }}
  .colophon-share .share-link:hover {{
    color: var(--accent);
    text-decoration-color: var(--accent);
  }}
  .colophon-share .share-dot {{ color: #CFC9BE; }}
  .tag-filter {{ border-bottom-color: var(--rule); }}
  .tag-filter button[aria-pressed="true"] {{
    color: var(--ink);
    border-bottom-color: var(--accent);
  }}
  .feed-url input {{
    background: var(--paper-soft) !important;
    border-color: #CFC9BE !important;
    color: var(--ink) !important;
  }}

  /* Crisp Aeon Cards: razor-clean photos, sentence-case bookmark tags, 700 Bold serif titles */
  .w-card .thumb, .article-card .thumb, .case-card .thumb, .r-card .thumb, .card .thumb {{
    background-color: var(--paper-soft);
    box-shadow: inset 0 0 0 1px rgba(17, 17, 16, 0.04) !important;
  }}
  .w-card .tag, .article-card .tag, .case-card .tag, .r-card .tag, .r-tag, .card .tag {{
    display: inline-flex !important;
    align-items: center !important;
    gap: 6px !important;
    font-family: var(--mono) !important;
    font-size: 12px !important;
    font-weight: 400 !important;
    text-transform: none !important;
    letter-spacing: 0.01em !important;
    color: var(--accent) !important;
  }}
  .w-card .tag::before, .article-card .tag::before, .case-card .tag::before,
  .r-card .tag::before, .r-tag::before, .card .tag::before {{
    content: "";
    display: inline-block;
    width: 10px;
    height: 12px;
    flex-shrink: 0;
    background: currentColor;
    -webkit-mask: url("data:image/svg+xml,%3Csvg%20xmlns=%27http://www.w3.org/2000/svg%27%20viewBox=%270%200%2016%2020%27%20fill=%27none%27%20stroke=%27black%27%20stroke-width=%271.8%27%3E%3Cpath%20d=%27M2%201.75h12v16.5L8%2014l-6%204.25V1.75z%27/%3E%3C/svg%3E") center / contain no-repeat;
    mask: url("data:image/svg+xml,%3Csvg%20xmlns=%27http://www.w3.org/2000/svg%27%20viewBox=%270%200%2016%2020%27%20fill=%27none%27%20stroke=%27black%27%20stroke-width=%271.8%27%3E%3Cpath%20d=%27M2%201.75h12v16.5L8%2014l-6%204.25V1.75z%27/%3E%3C/svg%3E") center / contain no-repeat;
  }}
  .eyebrow {{
    color: var(--accent);
  }}
  .w-card h3, .article-card h2, .case-card h2, .r-card h3, .card h2 {{
    font-family: var(--serif) !important;
    font-optical-sizing: auto !important;
    font-weight: 700 !important;
    font-size: 22px !important;
    line-height: 1.18 !important;
    letter-spacing: -0.018em !important;
    color: var(--ink) !important;
  }}
  @media (max-width: 760px) {{
    .w-card h3 {{ font-size: 24px !important; }}
  }}
  .w-card p, .article-card .card-q, .article-card .card-desc, .case-card p, .card p {{
    color: #242320 !important;
    line-height: 1.48 !important;
  }}
  @media (hover: hover) {{
    html .w-card:hover h3, html .r-card:hover h3, html .article-card:hover h2,
    html .case-card:hover h2, html .card:hover h2 {{
      color: var(--ink-soft) !important;
    }}
  }}
  .related, .closing-line, .home-seo, .seo-band {{
    border-top-color: var(--ink) !important;
  }}
  .seo-strip:hover .seo-go, .all-essays:hover, .home-notes li a:hover span:first-child {{
    color: var(--accent);
    text-decoration-color: var(--accent);
  }}
  .btn-primary, .to-top, .feed-url button {{
    background: var(--ink) !important;
    border-color: var(--ink) !important;
    color: #FDFCFB !important;
  }}
  .btn-primary:hover, .feed-url button:hover {{
    background: #000000 !important;
    color: #FFFFFF !important;
  }}
  .cta-box {{
    background: var(--paper-soft) !important;
    border: 1px solid var(--rule) !important;
    padding: 24px 22px !important;
  }}
  .widget-frame {{
    background: var(--paper);
    border: 1px solid var(--rule);
    border-radius: 4px;
  }}
  .author-box .avatar {{
    background: #FAF8F5 !important;
    color: var(--ink) !important;
    border: 1px solid #CFC9BE !important;
    border-radius: 2px !important;
    letter-spacing: -0.02em;
  }}
  .author-box .avatar::after {{
    content: ".";
    color: var(--accent);
  }}
  .author-box .author-link {{
    color: var(--ink) !important;
    background: var(--paper-soft) !important;
  }}
  .author-box .author-link:hover {{
    color: var(--accent) !important;
  }}
  footer.sitefoot {{
    background: var(--paper-soft) !important;
    color: var(--ink-soft) !important;
    border-top: 1px solid var(--rule) !important;
  }}
  .sitefoot .sf-h, .sitefoot .sf-mark, .sitefoot .sf-news-text {{
    color: var(--ink) !important;
  }}
  .sitefoot .sf-col a {{ color: var(--ink-soft) !important; }}
  .sitefoot .sf-col a:hover {{ color: var(--ink) !important; text-decoration-color: var(--accent) !important; }}
  .sitefoot .sf-end {{ border-top-color: var(--rule) !important; }}
  .sitefoot .sf-form input[type="email"] {{
    background: var(--paper) !important;
    border-color: #CFC9BE !important;
    color: var(--ink) !important;
  }}
  .sitefoot .sf-form input[type="email"]:focus {{
    outline-color: var(--accent) !important;
    border-color: var(--accent) !important;
  }}
  .sitefoot .sf-form button {{
    background: var(--ink) !important;
    color: #FDFCFB !important;
  }}
  .sitefoot .sf-form button:hover {{ background: #000000 !important; }}
  .sitefoot .sf-news-note {{ color: var(--ink-soft) !important; }}
</style>
</head>
<body>

<div class="navwrap">
  <nav class="top" aria-label="Main">
    <a class="nav-home" href="/"><span class="wg" aria-hidden="true">wg</span><span class="nav-name">Widi Ginanjar</span></a>
    <div class="nav-links">
      <a href="/research/">Research</a>
      <a href="/writing/">Essays</a>
      <a href="/about.html">About</a>
      <a aria-current="page" href="/services/">SEO<span class="nav-long"> Consulting</span></a>
    </div>
    <div class="nav-social"><a href="mailto:hello@widiginanjar.com" onclick="gtag('event','contact_click',{{'method':'email','location':'nav'}});" aria-label="Email" title="Email"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><path d="m22 6-10 7L2 6"/></svg></a><a href="https://linkedin.com/in/widiginanjar" target="_blank" rel="noopener noreferrer" onclick="gtag('event','contact_click',{{'method':'linkedin','location':'nav'}});" aria-label="LinkedIn" title="LinkedIn"><svg width="17" height="17" aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M20.45 20.45h-3.55v-5.57c0-1.33-.02-3.04-1.85-3.04-1.86 0-2.14 1.45-2.14 2.94v5.67H9.36V9h3.41v1.56h.05c.48-.9 1.63-1.85 3.36-1.85 3.6 0 4.27 2.37 4.27 5.45v6.29zM5.34 7.43a2.06 2.06 0 1 1 0-4.12 2.06 2.06 0 0 1 0 4.12zM7.12 20.45H3.56V9h3.56v11.45z"/></svg></a><a href="https://www.instagram.com/wdwynson/" target="_blank" rel="noopener noreferrer" onclick="gtag('event','contact_click',{{'method':'instagram','location':'nav'}});" aria-label="Instagram" title="Instagram"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="0.6" fill="currentColor"/></svg></a></div>
  </nav>
  <nav class="subnav" aria-label="SEO Consulting">
    <a href="/services/">Overview</a>
    <a href="/notes/" aria-current="page">SEO Notes</a>
  </nav>
</div>

<div class="wrap">


  <header class="art-hero{hero_class}">
    <div>
      <span class="eyebrow">notes / {tag}</span>
      <h1>{title}</h1>
      <p class="meta">Widi Ginanjar &middot; {date_display}</p>
    </div>
{cover_block}  </header>
{cover_caption_block}

  <div class="art-body">
  <aside class="art-side" aria-label="About this note">
{side_block}    <div class="author-box">
    <span class="avatar wg-mark" aria-hidden="true">wg</span>
    <div>
      <p class="author-label">written by</p>
      <p><strong>Widi Ginanjar</strong> works on community programs and applied research in Indonesia. He spent a year doing part-time SEO and growth work for AI software companies, and has helped a few nonprofits with their websites. These notes come from that work.</p>
      <a class="author-link" href="/about.html">About &rarr;</a>
      <a class="author-link" href="https://linkedin.com/in/widiginanjar" target="_blank" rel="noopener noreferrer" onclick="gtag('event','contact_click',{{'method':'linkedin','location':'notes_author_box'}});">LinkedIn &rarr;</a>
    </div>
  </div>

  </aside>
  <article>
{content}
  </article>

{sources_block}
  <div class="end-actions">
    <a class="btn btn-primary" href="/notes/" onclick="gtag('event','note_end_click',{{'action':'more_notes'}});">More SEO notes <span aria-hidden="true">&rarr;</span></a>
    <a class="btn" href="{linkedin_share}" target="_blank" rel="noopener noreferrer" onclick="gtag('event','note_end_click',{{'action':'share_linkedin'}});">Share on LinkedIn</a>
  </div>
  </div>
{related}</div>

<a class="to-top" href="#" aria-label="Back to top">&uarr; Top</a>
<script>
  (function () {{
    var b = document.querySelector('.to-top');
    function check() {{
      var nearEnd = window.innerHeight + window.scrollY > document.documentElement.scrollHeight - 220;
      b.classList.toggle('show', window.scrollY > 900 && !nearEnd);
    }}
    window.addEventListener('scroll', check, {{ passive: true }});
    b.addEventListener('click', function (e) {{ e.preventDefault(); window.scrollTo({{ top: 0, behavior: 'smooth' }}); }});
  }})();
</script>

<footer class="sitefoot">
  <div class="sitefoot-in">
    <nav class="sf-col" aria-label="Writing"><p class="sf-h">Writing</p><a href="/writing/">Essays</a><a href="/research/">Research</a><a href="/notes/">SEO Notes</a></nav>
    <nav class="sf-col" aria-label="About"><p class="sf-h">About</p><a href="/about.html">About</a><a href="/services/">SEO Consulting</a><a href="/book.html">Book a call</a></nav>
    <nav class="sf-col" aria-label="Contact"><p class="sf-h">Contact</p><a href="mailto:hello@widiginanjar.com" onclick="gtag('event','contact_click',{{'method':'email','location':'site_footer'}});">Email</a><a href="https://linkedin.com/in/widiginanjar" target="_blank" rel="noopener noreferrer" onclick="gtag('event','contact_click',{{'method':'linkedin','location':'site_footer'}});">LinkedIn</a><a href="https://www.instagram.com/wdwynson/" target="_blank" rel="noopener noreferrer" onclick="gtag('event','contact_click',{{'method':'instagram','location':'site_footer'}});">Instagram</a></nav>
    <div class="sf-news">
      <p class="sf-h">Newsletter</p>
      <p class="sf-news-text">New essays and field notes by email.</p>
      <form class="sf-form" action="https://buttondown.com/api/emails/embed-subscribe/widiginanjar" method="post" target="_blank" onsubmit="gtag('event','newsletter_signup',{{'location':'site_footer'}});">
        <label class="sf-label" for="bd-email">Email address</label>
        <input type="email" name="email" id="bd-email" placeholder="Your email address" autocomplete="email" required>
        <input type="hidden" name="embed" value="1">
        <button type="submit">Subscribe <span aria-hidden="true">&rarr;</span></button>
      </form>
      <p class="sf-news-note">No spam. Unsubscribe anytime.</p>
    </div>
    <div class="sf-end"><a class="sf-mark" href="/"><span class="wg" aria-hidden="true">wg</span>Widi Ginanjar</a><span>&copy; 2026</span></div>
  </div>
</footer>


<script>
  (function() {{
    var tracked = {{}};
    var thresholds = [25, 50, 75, 100];
    function checkScroll() {{
      var scrollTop = window.scrollY || document.documentElement.scrollTop;
      var docHeight = document.documentElement.scrollHeight - window.innerHeight;
      if (docHeight <= 0) return;
      var pct = Math.round((scrollTop / docHeight) * 100);
      thresholds.forEach(function(t) {{
        if (pct >= t && !tracked[t]) {{
          tracked[t] = true;
          gtag('event', 'scroll_depth', {{ 'percent': t, 'page_path': window.location.pathname }});
        }}
      }});
    }}
    var ticking = false;
    window.addEventListener('scroll', function() {{
      if (!ticking) {{
        requestAnimationFrame(function() {{ checkScroll(); ticking = false; }});
        ticking = true;
      }}
    }}, {{ passive: true }});
  }})();
</script>
<script>
  /* hero photo: start blurred, sharpen once loaded (skipped for reduced motion) */
  (function () {{
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var imgs = document.querySelectorAll('.feat img, .art-hero .cover');
    if (!imgs.length) return;
    document.documentElement.classList.add('js-blur');
    imgs.forEach(function (i) {{
      function done() {{ i.classList.add('is-loaded'); }}
      if (i.complete && i.naturalWidth) done(); else {{ i.addEventListener('load', done); i.addEventListener('error', done); }}
    }});
  }})();
</script>
</body>
</html>
"""

INDEX_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id={ga_id}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{ga_id}');
</script>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#FDFCFB">
<meta name="robots" content="index, follow">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,400..700;1,6..72,400..600&display=swap" onload="this.onload=null;this.rel='stylesheet'">
<noscript><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,400..700;1,6..72,400..600&display=swap" rel="stylesheet"></noscript>

<title>SEO Notes | Widi Ginanjar</title>
<meta name="description" content="Short notes on SEO, technical audits, and what real audits actually find, from Widi Ginanjar.">
<link rel="canonical" href="{site_url}/notes/">
<link rel="alternate" type="application/rss+xml" title="SEO Notes by Widi Ginanjar" href="/notes/feed.xml">

<meta property="og:type" content="website">
<meta property="og:title" content="SEO Notes | Widi Ginanjar">
<meta property="og:description" content="Short notes on SEO, technical audits, and what real audits actually find.">
<meta property="og:url" content="{site_url}/notes/">
<meta property="og:site_name" content="Widi Ginanjar">
<meta property="og:locale" content="en_US">
<meta property="og:image" content="{site_url}/og-home.jpg?v=3">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">

<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "CollectionPage",
  "name": "SEO Notes | Widi Ginanjar",
  "url": "{site_url}/notes/",
  "description": "Short notes on SEO, technical audits, and what real audits actually find, from Widi Ginanjar.",
  "inLanguage": "en",
  "author": {{
    "@type": "Person",
    "@id": "{site_url}/#person",
    "name": "Widi Ginanjar",
    "url": "{site_url}/"
  }}
}}
</script>

<style>
  :root {{
    --bg: #FFFFFF; --paper: #FFFFFF; --ink: #111111; --ink-soft: #6B6B6B;
    --accent: #111111; --accent-soft: #F2F2F2; --rule: #E4E4E4;
    --mono: 'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    --serif: 'Newsreader', Georgia, 'Times New Roman', serif;
    --sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--bg); color: var(--ink); font-family: var(--sans); line-height: 1.6; -webkit-font-smoothing: antialiased; }}
  a {{ color: var(--accent); text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  .wrap {{ max-width: 1200px; margin: 0 auto; padding: 40px clamp(20px, 4.5vw, 48px) 72px; }}
  .back-link {{ font-family: var(--mono); font-size: 12.5px; color: var(--ink-soft); text-decoration: none; display: block; width: fit-content; margin-bottom: 32px; }}
  .back-link:hover {{ color: var(--accent); }}
  .eyebrow {{ font-family: var(--mono); font-size: 12px; letter-spacing: 0.06em; text-transform: lowercase; color: var(--accent); background: var(--accent-soft); display: inline-block; padding: 4px 10px; border-radius: 4px; margin-bottom: 20px; }}
  h1 {{ font-family: var(--serif); font-weight: 600; font-size: clamp(28px, 5vw, 36px); line-height: 1.2; letter-spacing: -0.01em; margin: 0 0 12px; }}
  .subhead {{ font-size: 15px; color: var(--ink-soft); margin: 0 0 36px; max-width: 52ch; }}
  .article-list {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px; margin-bottom: 44px; }}
  @media (max-width: 1000px) {{ .article-list {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
  @media (max-width: 640px) {{ .article-list {{ grid-template-columns: 1fr; }} }}
  .section-heading {{
    font-family: var(--mono); font-size: 12px; letter-spacing: 0.04em;
    text-transform: uppercase; color: var(--ink-soft); font-weight: 600;
    margin: 0 0 14px; padding-top: 4px;
  }}
  .section-nav {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 32px; }}
  .section-nav .nav-pill {{
    font-family: var(--mono); font-size: 11.5px; color: var(--ink-soft);
    background: var(--paper); border: 1px solid var(--rule); border-radius: 20px;
    padding: 6px 14px; text-decoration: none; transition: border-color 0.15s ease, color 0.15s ease;
  }}
  .section-nav .nav-pill:hover {{ border-color: var(--accent); color: var(--accent); text-decoration: none; }}
  .article-card {{
    background: var(--paper); border: 1px solid var(--rule); border-radius: 10px;
    display: flex; flex-direction: column; overflow: hidden; color: inherit; text-decoration: none;
    transition: border-color 0.15s ease;
  }}
  .article-card:hover {{ border-color: var(--accent); text-decoration: none; }}
  .article-card .thumb {{ display: block; aspect-ratio: 1200 / 630; background-size: cover; background-position: center; border-bottom: 1px solid var(--rule); }}
  .article-card .card-body {{ display: flex; flex-direction: column; flex: 1; padding: 18px 20px 20px; min-width: 0; }}
  .article-card-top {{ display: flex; align-items: center; justify-content: space-between; }}
  .article-card .tag {{ font-family: var(--mono); font-size: 10.5px; color: var(--accent); text-transform: lowercase; letter-spacing: 0.02em; }}
  .article-card .go-arrow {{
    font-family: var(--mono); font-size: 15px; color: var(--ink-soft);
    transition: color 0.15s ease, transform 0.15s ease;
  }}
  .article-card:hover .go-arrow {{ color: var(--accent); transform: translateX(2px); }}
  .article-card h2 {{ font-family: var(--serif); font-size: 18px; font-weight: 600; margin: 8px 0 6px; color: var(--ink); }}
  .article-card p {{ font-size: 13.5px; color: var(--ink-soft); margin: 0; }}
  .article-card .card-meta {{
    font-family: var(--mono); font-size: 11px; color: var(--ink-soft);
    margin-top: auto; padding-top: 14px; opacity: 0.8;
  }}
  @media (prefers-reduced-motion: reduce) {{ .article-card {{ transition: none !important; }} }}

  @media (max-width: 640px) {{
    .wrap {{ padding: 40px 20px 60px; }}
    h1 {{ font-size: clamp(24px, 7vw, 30px); }}
    .subhead {{ font-size: 13px; margin-bottom: 28px; }}
    .article-card .card-body {{ padding: 16px 18px; }}
    .article-card h2 {{ font-size: 16px; }}
    .article-card p {{ font-size: 12.5px; }}
    .article-card .card-meta {{ font-size: 10px; }}
  }}
  .navwrap {{ max-width: 1200px; margin: 0 auto; padding: 0 clamp(20px, 4.5vw, 48px); }}
  nav.top {{ display: flex; justify-content: space-between; align-items: center; gap: 16px; padding: 20px 0; border-bottom: 1px solid var(--rule); flex-wrap: wrap; }}
  .nav-home {{ font-family: var(--mono); font-size: 13px; color: var(--ink); letter-spacing: 0.02em; text-decoration: none; }}
  .nav-links {{ display: flex; gap: 28px; flex-wrap: wrap; }}
  .nav-links a {{ font-size: 15px; font-weight: 600; color: var(--ink); border-bottom: 2px solid transparent; padding-bottom: 3px; text-decoration: none; }}
  .nav-links a:hover, .nav-home:hover {{ color: var(--accent); text-decoration: none; }}
  .nav-links a:hover {{ border-bottom-color: var(--accent); }}
  .site-foot {{ background: #111111; color: rgba(255,255,255,0.75); }}
  .site-foot-in {{ max-width: 1200px; margin: 0 auto; padding: 28px clamp(20px, 4.5vw, 48px) 32px; display: flex; justify-content: space-between; align-items: center; gap: 12px 32px; flex-wrap: wrap; font-size: 13.5px; }}
  .site-foot-in p {{ margin: 0; color: rgba(255,255,255,0.75); font-size: 13.5px; }}
  .site-foot .links {{ display: flex; gap: 22px; }}
  .site-foot .links a {{ display: inline-flex; align-items: center; justify-content: center; min-width: 32px; min-height: 32px; color: #E4E4E4; }}
  .site-foot .links a:hover {{ color: #FFFFFF; text-decoration: none; }}
  @media (max-width: 760px) {{ .nav-home {{ display: none; }} nav.top {{ justify-content: flex-end; }} }}
  @media (max-width: 420px) {{ .nav-links {{ gap: 14px; }} .nav-links a {{ font-size: 13px; }} }}
  /* shared nav: name on the left on every screen, lighter links */
  .nav-home {{ font-family: var(--serif) !important; font-weight: 700; font-size: 19px !important; letter-spacing: -0.01em !important; color: var(--ink); display: inline !important; text-decoration: none; }}
  nav.top .nav-links {{ gap: 24px; }}
  nav.top .nav-links a {{ font-size: 16px; font-weight: 600; color: var(--ink); }}
  nav.top .nav-links a[aria-current] {{ color: var(--accent); border-bottom-color: var(--accent); }}
  @media (max-width: 820px) {{ nav.top {{ justify-content: space-between !important; flex-wrap: nowrap !important; }} }}
  @media (max-width: 420px) {{ .nav-home {{ font-size: 15px !important; }} nav.top .nav-links {{ gap: 12px !important; }} nav.top .nav-links a {{ font-size: 13.5px !important; }} }}
  .subnav {{ display: flex; flex-wrap: wrap; gap: 6px 24px; padding: 12px 0; border-bottom: 1px solid var(--rule); font-size: 14.5px; }}
  .subnav a {{ color: var(--ink-soft); font-weight: 500; text-decoration: none; }}
  .subnav a:hover, .subnav a[aria-current] {{ color: var(--accent); text-decoration: none; }}
  .subnav a[aria-current] {{ font-weight: 600; }}
  @media (max-width: 420px) {{ .subnav {{ gap: 6px 16px; font-size: 13.5px; }} .subnav .long {{ display: none; }} }}

  /* Type scale: body 17/16, lede 17/15.5, card title 20/18, card text 15.5/15, small 14, labels 12 */
  h1 {{ font-size: 36px; }}
  .subhead {{ font-size: 17px; }}
  .feed-follow {{ margin: -8px 0 28px; font-size: 14.5px; color: var(--ink-soft); }}
  .feed-follow summary {{ display: inline-block; cursor: pointer; color: var(--accent); font-weight: 600; list-style: none; }}
  .feed-follow summary::-webkit-details-marker {{ display: none; }}
  .feed-follow summary:hover {{ text-decoration: underline; }}
  .feed-follow p {{ margin: 8px 0 6px; }}
  .feed-url {{ display: flex; gap: 8px; max-width: 520px; }}
  .feed-url input {{ flex: 1; min-width: 0; font-family: var(--mono); font-size: 13px; color: var(--ink); background: var(--paper, #FFFFFF); border: 1px solid var(--rule); border-radius: 6px; padding: 7px 10px; }}
  .feed-url button {{ font: inherit; font-size: 13.5px; font-weight: 600; color: #FFFFFF; background: var(--accent); border: 0; border-radius: 6px; padding: 0 14px; cursor: pointer; }}
  .article-card h2 {{ font-size: 20px; }}
  .article-card p:not(.card-meta) {{ font-size: 15.5px; }}
  .article-card .card-meta, .article-card .tag {{ font-size: 12px; }}
  @media (max-width: 600px) {{
    h1 {{ font-size: 28px; }}
    .subhead {{ font-size: 15.5px; }}
    .article-card h2 {{ font-size: 18px; }}
    .article-card p:not(.card-meta) {{ font-size: 15px; }}
    .article-card .card-meta, .article-card .tag {{ font-size: 11.5px; }}
  }}
  /* Research in nav (Dec 2026): short SEO label on small phones so four links fit on one line */
  .nav-long {{ display: inline; }}
  /* Notes list, editorial style (Dec 2026): same as the essay and research lists,
     no card boxes, small-caps tag labels, larger serif titles. */
  .article-list {{ gap: 48px 32px; }}
  .article-card {{ background: none; border: 0; border-radius: 0; }}
  .article-card:hover h2 {{ color: var(--accent); }}
  .article-card .thumb {{ border-bottom: 0; border-radius: 0; }}
  .article-card .card-body {{ padding: 16px 0 0; }}
  .article-card .tag {{ text-transform: uppercase; letter-spacing: 0.1em; color: var(--ink-soft); }}
  .article-card .go-arrow {{ display: none; }}
  .article-card h2 {{ font-size: 22px; line-height: 1.25; }}
  @media (max-width: 600px) {{ .article-card h2 {{ font-size: 20px; }} .article-card .card-body {{ padding: 14px 0 0; }} }}
  @media (max-width: 480px) {{ .nav-long {{ display: none; }} }}
  /* Site-wide consistency (Dec 2026): labels in small caps without a box, card titles at
     one size, the same as the essay, research and notes lists. */
  .eyebrow {{ text-transform: uppercase; letter-spacing: 0.12em; background: none; padding: 0; border-radius: 0; font-size: 12px; }}
  .article-card .tag, .case-card .tag, .w-card .tag {{ font-size: 12px; }}
  .article-card h2, .case-card h2, .w-card:not(:first-child) .w-body h3 {{ font-size: 21px; line-height: 1.2; }}
  @media (max-width: 600px) {{ .article-card h2, .case-card h2, .w-card:not(:first-child) .w-body h3 {{ font-size: 21px; }} }}
  /* Articles: the nav stays at the top while reading, like Aeon, and the label gets a small tag icon. */
  .navwrap {{ position: sticky; top: 0; z-index: 50; background: var(--bg); box-shadow: 0 0 0 100vmax var(--bg); clip-path: inset(0 -100vmax); }}
  html {{ scroll-padding-top: 88px; }}
  .art-hero .eyebrow::before {{ content: ""; display: inline-block; width: 1em; height: 1em; margin-right: 0.5em; vertical-align: -0.15em; background: currentColor; -webkit-mask: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%220%200%2024%2024%22%20fill%3D%22none%22%20stroke%3D%22black%22%20stroke-width%3D%222%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%3E%3Cpath%20d%3D%22M12.586%202.586A2%202%200%200%200%2011.172%202H4a2%202%200%200%200-2%202v7.172a2%202%200%200%200%20.586%201.414l8.704%208.704a2.426%202.426%200%200%200%203.42%200l6.58-6.58a2.426%202.426%200%200%200%200-3.42z%22/%3E%3Ccircle%20cx%3D%227.5%22%20cy%3D%227.5%22%20r%3D%221.5%22/%3E%3C/svg%3E") center / contain no-repeat; mask: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%220%200%2024%2024%22%20fill%3D%22none%22%20stroke%3D%22black%22%20stroke-width%3D%222%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%3E%3Cpath%20d%3D%22M12.586%202.586A2%202%200%200%200%2011.172%202H4a2%202%200%200%200-2%202v7.172a2%202%200%200%200%20.586%201.414l8.704%208.704a2.426%202.426%200%200%200%203.42%200l6.58-6.58a2.426%202.426%200%200%200%200-3.42z%22/%3E%3Ccircle%20cx%3D%227.5%22%20cy%3D%227.5%22%20r%3D%221.5%22/%3E%3C/svg%3E") center / contain no-repeat; }}
  /* Nav, editorial finish (Dec 2026): menu labels in spaced capitals, like the small labels
     elsewhere on the site, and no rule under the nav. */
  nav.top {{ border-bottom: 0; }}
  nav.top .nav-links a {{ font-family: var(--mono); font-size: 13px; font-weight: 500; letter-spacing: 0.12em; text-transform: uppercase; }}
  @media (max-width: 420px) {{ nav.top .nav-links {{ gap: 12px !important; }} nav.top .nav-links a {{ font-size: 11px !important; letter-spacing: 0.06em; }} }}

  /* rebrand Dec 2026: wg mark, black and white nav, social icons (see BRAND_GUIDE.md section 2) */
  nav.top {{ display: flex !important; align-items: center !important; justify-content: space-between; flex-wrap: nowrap !important; gap: 16px; }}
  nav.top .nav-home, nav.top .nav-h1 a {{ display: inline-flex !important; align-items: center; gap: 10px; font-family: var(--serif) !important; font-weight: 600 !important; font-size: 19px !important; line-height: 1 !important; color: var(--ink); text-decoration: none; white-space: nowrap; }}
  nav.top .nav-h1 {{ margin: 0; font-size: inherit; line-height: 1; }}
  nav.top .wg {{ display: inline-flex; align-items: center; justify-content: center; width: 28px; height: 28px; flex-shrink: 0; background: #111111; color: #FFFFFF; border-radius: 5px; font-family: var(--serif); font-weight: 600; font-size: 16px; line-height: 1; letter-spacing: -0.01em; padding-bottom: 2px; box-sizing: border-box; }}
  nav.top .nav-links {{ display: flex; align-items: center; margin-left: auto; }}
  nav.top .nav-links a {{ line-height: 1; padding-bottom: 0 !important; }}
  nav.top .nav-social {{ display: flex; align-items: center; gap: 16px; padding-left: 24px; margin-left: 4px; border-left: 1px solid #E4E4E4; height: 18px; }}
  nav.top .nav-social a {{ display: flex; color: #111111; }}
  nav.top .nav-social a:hover {{ opacity: 0.6; }}
  @media (max-width: 1000px) {{ nav.top .nav-social {{ display: none; }} }}
  @media (max-width: 420px) {{ nav.top .nav-home, nav.top .nav-h1 a {{ font-size: 15px !important; gap: 8px; }} nav.top .wg {{ width: 24px; height: 24px; font-size: 14px; }} }}
  @media (max-width: 420px) {{ nav.top .nav-links {{ flex-wrap: nowrap !important; gap: 10px !important; }} nav.top .nav-links a {{ letter-spacing: 0.03em !important; white-space: nowrap; }} }}
  @media (max-width: 374px) {{ nav.top .nav-home .wg + *, nav.top .nav-name {{ display: none; }} }}
  /* bigger nav on computers (Dec 2026): the nav no longer looks lost over full-width photos */
  @media (min-width: 1001px) {{
    nav.top {{ padding-top: 18px !important; padding-bottom: 18px !important; }}
    nav.top .nav-home, nav.top .nav-h1 a {{ font-size: 19px !important; gap: 10px !important; }}
    nav.top .wg {{ width: 28px; height: 28px; font-size: 16px; border-radius: 5px; }}
    nav.top .nav-links {{ gap: 24px !important; }}
    nav.top .nav-links a {{ font-size: 12.5px !important; letter-spacing: 0.11em !important; }}
    nav.top .nav-social {{ gap: 16px; padding-left: 22px; height: 18px; }}
    nav.top .nav-social svg {{ width: 17px; height: 17px; }}
  }}
  /* type system (Dec 2026, BRAND_GUIDE.md section 3): article text in Newsreader like Aeon, side notes and short text in Inter */
  article > p:not(.pull), article > ul > li, article > ol > li, article > blockquote p, main.content > p, main.content > ul > li, main.content > ol > li, main.content > .intro > p {{ font-family: var(--serif); font-weight: 400; font-size: 17.5px; line-height: 1.72; color: #111111; }}
  article > h2, main.content > h2 {{ font-family: var(--serif); font-weight: 600; font-size: 24px; line-height: 1.25; letter-spacing: -0.005em; }}
  article > h3, main.content > h3 {{ font-family: var(--serif); font-weight: 600; font-size: 20px; line-height: 1.3; }}
  article strong, main.content strong {{ font-weight: 600; }}
  article p:has(> img) em {{ font-family: var(--sans); }}
  /* SEO pages (Dec 2026): the same look as essays and research. Photo header with the title on it,
     plain mono sub-menu, borderless cards, and the call to action as one line under a black rule. */
  nav.subnav {{ border-bottom: 1px solid var(--rule); }}
  nav.subnav a {{ font-family: var(--mono) !important; font-size: 12px !important; font-weight: 400 !important; letter-spacing: 0.12em; text-transform: uppercase; color: var(--ink-soft) !important; }}
  nav.subnav a[aria-current] {{ color: var(--ink) !important; text-decoration: underline; text-underline-offset: 5px; }}
  .cta-box {{ background: none !important; border: 0 !important; border-top: 1px solid #111111 !important; border-radius: 0 !important; box-shadow: none !important; padding: 24px 0 8px !important; }}
  .cta-box > p:first-child {{ font-family: var(--serif); font-weight: 600; font-size: 20px; line-height: 1.3; letter-spacing: -0.01em; color: var(--ink); margin: 0 0 10px; }}
  .cta-box > p:first-child strong {{ font-weight: 600; }}
  .cta-box a {{ color: var(--ink); text-decoration: underline; text-underline-offset: 4px; }}
  .cta-box .cta-detail {{ font-family: var(--sans); font-size: 15px; color: var(--ink-soft); }}
  .band-cta {{ background: #FFFFFF !important; }}
  .diagnostic {{ background: none !important; border: 0 !important; border-top: 1px solid #111111 !important; border-radius: 0 !important; box-shadow: none !important; padding: 20px 0 0 !important; }}
  .svc-hero img {{ border-radius: 0; }}
  @media (min-width: 761px) {{
    .svc-hero {{ position: relative; display: grid; grid-template-columns: 1fr; width: 100vw; margin: 24px 0 0 calc(50% - 50vw); padding: 0; border: 0; min-height: min(70vh, 640px); align-items: end; overflow: hidden; background: #111111; gap: 0; }}
    .svc-hero > * {{ grid-area: 1 / 1; }}
    .svc-hero img {{ width: 100%; height: 100%; aspect-ratio: auto; object-fit: cover; filter: brightness(0.5) saturate(0.9); }}
    .svc-hero > div {{ position: relative; z-index: 2; color: #FFFFFF; text-align: center; max-width: 900px; margin: 0 auto; padding: 0 24px 56px; text-shadow: 0 1px 12px rgba(0, 0, 0, 0.45); }}
    .svc-hero h1 {{ color: #FFFFFF; font-size: clamp(36px, 4.4vw, 56px); line-height: 1.08; }}
    .svc-hero .lede {{ color: rgba(255, 255, 255, 0.92); max-width: 36em; margin: 14px auto 0; }}
    .svc-hero .eyebrow {{ color: #FFFFFF; opacity: 0.9; }}
  }}
  /* SEO Consulting overview page */
  .band-hero {{ background: #FFFFFF !important; }}
  header.hero {{ display: block !important; padding: 40px 0 36px !important; border-bottom: 0 !important; }}
  header.hero .hero-left h1 {{ font-size: clamp(34px, 4vw, 52px) !important; line-height: 1.1 !important; max-width: 14em; }}
  header.hero .hero-left .eyebrow {{ display: none; }}
  header.hero .subhead {{ font-size: 18px !important; color: var(--ink) !important; max-width: 36em; }}
  header.hero .hero-right {{ border: 0 !important; padding: 0 !important; margin-top: 14px !important; max-width: 36em; }}
  header.hero .framing {{ font-size: 16px !important; color: var(--ink-soft) !important; }}
  .cards .card {{ border: 0 !important; background: none !important; box-shadow: none !important; border-radius: 0 !important; }}
  .cards .card .thumb {{ box-shadow: inset 0 0 0 1px rgba(0, 0, 0, 0.08); }}
  .cards .card .card-body {{ padding: 22px 0 0 !important; }}
  .cards .card h2 {{ font-size: 21px !important; line-height: 1.18 !important; }}
  .cards .card .go-arrow {{ display: none !important; }}
  .cards .card .desc {{ font-size: 15px !important; color: var(--ink) !important; }}
  .svc-more section {{ border-top: 1px solid var(--rule) !important; }}
  /* footer (Dec 2026): light grey with link columns, like Aeon */
  footer.sitefoot {{ display: block; padding: 0; margin: 0; border: 0; max-width: none; width: auto; background: #F4F4F4; color: #5C5C5C; font-family: var(--sans); font-size: 14px; line-height: 1.6; text-align: left; }}
  .sitefoot-in {{ max-width: 1200px; margin: 0 auto; padding: 48px clamp(20px, 4.5vw, 48px) 32px; display: grid; grid-template-columns: repeat(3, minmax(0, 200px)); gap: 28px 32px; }}
  .sitefoot .sf-col {{ display: flex; flex-direction: column; align-items: flex-start; }}
  .sitefoot .sf-h {{ font-family: var(--mono); font-size: 11.5px; letter-spacing: 0.14em; text-transform: uppercase; color: #111111; margin: 0 0 12px; }}
  .sitefoot .sf-col a {{ color: #5C5C5C; text-decoration: none; padding: 3px 0; }}
  .sitefoot .sf-col a:hover {{ color: #111111; text-decoration: underline; text-underline-offset: 3px; }}
  .sitefoot .sf-end {{ grid-column: 1 / -1; display: flex; justify-content: space-between; align-items: center; gap: 16px; border-top: 1px solid #E4E4E4; padding-top: 20px; margin-top: 8px; }}
  .sitefoot .sf-mark {{ display: inline-flex; align-items: center; gap: 10px; font-family: var(--serif); font-weight: 600; font-size: 17px; color: #111111; text-decoration: none; }}
  .sitefoot .wg {{ display: inline-flex; align-items: center; justify-content: center; width: 26px; height: 26px; background: #111111; color: #FFFFFF; border-radius: 5px; font-family: var(--serif); font-weight: 600; font-size: 15px; line-height: 1; padding-bottom: 2px; box-sizing: border-box; }}
  @media (max-width: 600px) {{ .sitefoot-in {{ grid-template-columns: 1fr 1fr; padding-top: 40px; }} }}
  /* newsletter sign-up in the footer (Buttondown, username widiginanjar), like Aeon */
  .sitefoot-in {{ grid-template-columns: repeat(3, minmax(0, 180px)) minmax(260px, 1fr) !important; }}
  .sitefoot .sf-news {{ max-width: 380px; justify-self: end; width: 100%; }}
  .sitefoot .sf-news-text {{ font-family: var(--serif); font-size: 18px; line-height: 1.35; color: #111111; margin: 0 0 14px; }}
  .sitefoot .sf-label {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }}
  .sitefoot .sf-form {{ display: flex; gap: 8px; }}
  .sitefoot .sf-form input[type="email"] {{ flex: 1; min-width: 0; font: inherit; font-size: 15px; padding: 11px 12px; border: 1px solid #BDBDBD; border-radius: 0; background: #FFFFFF; color: #111111; }}
  .sitefoot .sf-form input[type="email"]:focus {{ outline: 2px solid #111111; outline-offset: 1px; border-color: #111111; }}
  .sitefoot .sf-form button {{ font-family: var(--sans); font-size: 15px; font-weight: 500; padding: 11px 16px; border: 0; border-radius: 0; background: #111111; color: #FFFFFF; cursor: pointer; white-space: nowrap; }}
  .sitefoot .sf-form button:hover {{ background: #000000; }}
  .sitefoot .sf-news-note {{ font-size: 12.5px; color: #6B6B6B; margin: 10px 0 0; }}
  @media (max-width: 900px) {{ .sitefoot-in {{ grid-template-columns: repeat(3, minmax(0, 1fr)) !important; }} .sitefoot .sf-news {{ grid-column: 1 / -1; justify-self: start; max-width: 460px; }} }}
  @media (max-width: 600px) {{ .sitefoot-in {{ grid-template-columns: 1fr 1fr !important; }} }}
  /* Aeon touches (Dec 2026): covers turn black and white on hover, hero photos sharpen from a blur on load */
  @media (hover: hover) {{
    .w-card .thumb, .article-card .thumb, .case-card .thumb, .card .thumb, .r-card .thumb {{ transition: filter 0.35s ease; }}
    html .w-card:hover .thumb, html .article-card:hover .thumb, html .case-card:hover .thumb, html .card:hover .thumb, html .r-card:hover .thumb {{ filter: grayscale(1) contrast(1.08); }}
    html .w-card:hover h3, html .r-card:hover h3, html .article-card:hover h2, html .case-card:hover h2, html .card:hover h2 {{ color: #6B6B6B; text-decoration: none; }}
  }}
  .feat img, .art-hero .cover {{ transition: filter 0.9s ease, transform 0.9s ease; }}
  .js-blur .feat img:not(.is-loaded), .js-blur .art-hero .cover:not(.is-loaded) {{ filter: blur(24px); transform: scale(1.04); }}
  .js-blur .art-hero:not(.no-cover) .cover:not(.is-loaded) {{ filter: blur(24px) brightness(0.5) saturate(0.9); }}
  @media (max-width: 600px) {{
    article > p:not(.pull), article > ul > li, article > ol > li, main.content > p, main.content > ul > li, main.content > ol > li, main.content > .intro > p {{ font-size: 17px; line-height: 1.65; }}
    article > h2, main.content > h2 {{ font-size: 21px; }}
    article > h3, main.content > h3 {{ font-size: 18px; }}
  }}

  /* Editorial Field Notebook v2 Crisp Edition (Dec 2026, BRAND_GUIDE.md):
     Crisp Gallery Ivory #FDFCFB, Soft Warm Paper #F5F2EC, Deep Ink #111110,
     5% Editorial Terracotta #A63A22, open wg. colophon, full-width crystal-clear
     heroes, and Newsreader Display Optical Size (opsz 6..72). */
  :root {{
    --bg: #FDFCFB;
    --paper: #FDFCFB;
    --paper-soft: #F5F2EC;
    --ink: #111110;
    --ink-soft: #57534E;
    --accent: #A63A22;
    --accent-soft: #F7ECE8;
    --rule: #E6E2DA;
    --forest: #111110;
    --mint: #B8B2A8;
  }}
  html, body {{
    background: var(--bg);
    color: var(--ink);
    font-optical-sizing: auto;
    text-rendering: optimizeLegibility;
  }}
  a {{ color: var(--ink); }}
  .topbar, .navwrap {{ background: var(--bg); box-shadow: 0 0 0 100vmax var(--bg); }}
  .band-cta, .band-hero {{ background: var(--bg) !important; }}
  nav.top .nav-home, nav.top .nav-h1 a, .sitefoot .sf-mark {{
    align-items: baseline !important;
  }}
  nav.top .nav-links a:hover, nav.top .nav-home:hover, nav.top .nav-h1 a:hover {{ color: var(--ink); }}
  nav.top .nav-links a:hover, nav.top .nav-links a[aria-current] {{ color: var(--ink); border-bottom-color: var(--accent); }}
  nav.top .nav-social {{ border-left-color: var(--rule); }}
  nav.top .nav-social a {{ color: var(--ink); }}
  nav.top .wg, .sitefoot .wg {{
    display: inline-flex !important;
    align-items: baseline !important;
    justify-content: flex-start !important;
    width: auto !important;
    height: auto !important;
    background: transparent !important;
    color: var(--ink) !important;
    border-radius: 0 !important;
    padding: 0 !important;
    font-family: var(--serif) !important;
    font-optical-sizing: auto !important;
    font-weight: 700 !important;
    font-size: 21px !important;
    letter-spacing: -0.02em !important;
    line-height: 1 !important;
  }}
  nav.top .wg::after, .sitefoot .wg::after {{
    content: ".";
    color: var(--accent);
  }}
  .sitefoot .wg {{ font-size: 19px !important; }}
  @media (min-width: 1001px) {{
    nav.top .wg {{ font-size: 21px !important; width: auto !important; height: auto !important; border-radius: 0 !important; }}
  }}
  @media (max-width: 420px) {{
    nav.top .wg {{ font-size: 17px !important; width: auto !important; height: auto !important; }}
  }}

  /* Full-width crystal-clear heroes: 100% natural color clarity (zero grey fog),
     localized top/bottom scrims only behind white text */
  .feat img, .art-hero:not(.no-cover) .cover, .svc-hero img {{
    filter: contrast(1.04) saturate(1.04) !important;
  }}
  .js-blur .feat img:not(.is-loaded),
  .js-blur .art-hero .cover:not(.is-loaded),
  .js-blur .art-hero:not(.no-cover) .cover:not(.is-loaded) {{
    filter: blur(20px) contrast(1.04) saturate(1.04) !important;
    transform: scale(1.03);
  }}
  .feat::after {{
    background: radial-gradient(ellipse 80% 55% at 50% 78%, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 100%),
                linear-gradient(to top, rgba(0,0,0,0.68) 0%, rgba(0,0,0,0.26) 44%, rgba(0,0,0,0) 74%) !important;
  }}
  .feat-in {{
    z-index: 3 !important;
  }}
  .feat h2 {{
    font-family: var(--serif) !important;
    font-optical-sizing: auto !important;
    font-weight: 700 !important;
    font-size: clamp(30px, 3.3vw, 44px) !important;
    line-height: 1.08 !important;
    letter-spacing: -0.02em !important;
    text-shadow: 0 2px 18px rgba(0,0,0,0.42) !important;
  }}
  .feat-q {{
    color: #FFFFFF !important;
    opacity: 0.98 !important;
    text-shadow: 0 1px 12px rgba(0,0,0,0.45) !important;
  }}
  @media (min-width: 761px) {{
    body:has(.art-hero:not(.no-cover)) .navwrap, body:has(.feat) .wrap.topbar {{
      background: transparent !important;
      box-shadow: none !important;
    }}
    body:has(.art-hero:not(.no-cover)) nav.top .wg, body:has(.feat) nav.top .wg {{
      background: transparent !important;
      color: #FFFFFF !important;
    }}
    body:has(.art-hero:not(.no-cover)) nav.top .wg::after, body:has(.feat) nav.top .wg::after {{
      color: #E88468 !important;
    }}
    .art-hero:not(.no-cover)::before, .feat::before {{
      height: 140px !important;
      background: linear-gradient(to bottom, rgba(0,0,0,0.52) 0%, rgba(0,0,0,0.16) 58%, rgba(0,0,0,0) 100%) !important;
      z-index: 2 !important;
    }}
    .art-hero:not(.no-cover)::after {{
      content: "";
      position: absolute;
      inset: 0;
      background: radial-gradient(ellipse 80% 55% at 50% 78%, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 100%),
                  linear-gradient(to top, rgba(0,0,0,0.68) 0%, rgba(0,0,0,0.26) 45%, rgba(0,0,0,0) 76%) !important;
      z-index: 1;
      pointer-events: none;
    }}
    .art-hero:not(.no-cover) > div {{
      z-index: 3 !important;
      text-shadow: 0 2px 18px rgba(0,0,0,0.42) !important;
    }}
    .art-hero:not(.no-cover) h1 {{
      font-family: var(--serif) !important;
      font-optical-sizing: auto !important;
      font-weight: 700 !important;
      letter-spacing: -0.02em !important;
    }}
    .art-hero:not(.no-cover) .eyebrow {{
      color: #FFFFFF !important;
    }}
  }}
  @media (max-width: 760px) {{
    .art-hero:not(.no-cover)::before, .art-hero:not(.no-cover)::after {{
      content: none !important;
      display: none !important;
    }}
    .art-hero .eyebrow, .art-hero:not(.no-cover) .eyebrow {{
      color: var(--accent) !important;
    }}
    .art-hero h1, .art-hero:not(.no-cover) h1 {{
      font-weight: 700 !important;
      letter-spacing: -0.018em !important;
    }}
  }}

  /* Prose, drop caps, pull quotes & links: crisp #111110 ink + 5% terracotta rule/underline */
  article > p:not(.pull), article > ul > li, article > ol > li, article > blockquote p,
  main.content > p, main.content > ul > li, main.content > ol > li, main.content > .intro > p,
  article p, article li {{
    color: var(--ink);
    font-optical-sizing: auto;
  }}
  article > h2, main.content > h2, article > h3, main.content > h3, h1 {{
    font-optical-sizing: auto;
  }}
  article a, main.content a, .about-text a, .side-bio a, .author-line a {{
    color: var(--ink);
    text-decoration: underline;
    text-decoration-color: var(--accent);
    text-decoration-thickness: 1.5px;
    text-underline-offset: 3px;
    background: none;
  }}
  article a:hover, main.content a:hover, .about-text a:hover, .side-bio a:hover, .author-line a:hover {{
    color: var(--accent);
    background: var(--accent-soft);
    text-decoration-thickness: 2px;
  }}
  article > p:first-child:not(:has(> strong:only-child))::first-letter {{
    color: var(--ink) !important;
    font-weight: 700 !important;
  }}
  article p.pull {{
    color: var(--ink) !important;
    border-left: 2.5px solid var(--accent);
    padding-left: 20px !important;
  }}
  article blockquote, blockquote {{
    border-left: 2px solid var(--accent) !important;
    color: var(--ink-soft);
  }}

  /* Essay colophon, appreciate button & tag filters */
  .essay-colophon {{ border-top-color: var(--rule); border-bottom-color: var(--rule); }}
  .essay-colophon .reply-line {{ color: var(--ink); }}
  .essay-colophon .reply-line a {{
    color: var(--ink);
    text-decoration-color: var(--accent);
  }}
  .essay-colophon .reply-line a:hover {{
    color: var(--accent);
    background: var(--accent-soft);
    text-decoration-color: var(--accent);
  }}
  .like-btn {{
    background: transparent !important;
    border: 1px solid #CFC9BE !important;
    color: var(--ink) !important;
  }}
  .like-btn:hover {{
    background: var(--paper-soft) !important;
    border-color: var(--ink) !important;
  }}
  .like-btn.is-liked {{
    background: var(--ink) !important;
    border-color: var(--ink) !important;
    color: #FDFCFB !important;
  }}
  .like-btn.is-liked .heart-solid {{
    color: #E88468 !important;
  }}
  appreciate-button {{
    --appreciate-default: #57534E;
    --appreciate-hover: #A63A22;
    --appreciate-clicked: #A63A22;
    --appreciate-full: #A63A22;
  }}
  .colophon-share .share-link {{
    color: var(--ink);
    text-decoration-color: #CFC9BE;
  }}
  .colophon-share .share-link:hover {{
    color: var(--accent);
    text-decoration-color: var(--accent);
  }}
  .colophon-share .share-dot {{ color: #CFC9BE; }}
  .tag-filter {{ border-bottom-color: var(--rule); }}
  .tag-filter button[aria-pressed="true"] {{
    color: var(--ink);
    border-bottom-color: var(--accent);
  }}
  .feed-url input {{
    background: var(--paper-soft) !important;
    border-color: #CFC9BE !important;
    color: var(--ink) !important;
  }}

  /* Crisp Aeon Cards: razor-clean photos, sentence-case bookmark tags, 700 Bold serif titles */
  .w-card .thumb, .article-card .thumb, .case-card .thumb, .r-card .thumb, .card .thumb {{
    background-color: var(--paper-soft);
    box-shadow: inset 0 0 0 1px rgba(17, 17, 16, 0.04) !important;
  }}
  .w-card .tag, .article-card .tag, .case-card .tag, .r-card .tag, .r-tag, .card .tag {{
    display: inline-flex !important;
    align-items: center !important;
    gap: 6px !important;
    font-family: var(--mono) !important;
    font-size: 12px !important;
    font-weight: 400 !important;
    text-transform: none !important;
    letter-spacing: 0.01em !important;
    color: var(--accent) !important;
  }}
  .w-card .tag::before, .article-card .tag::before, .case-card .tag::before,
  .r-card .tag::before, .r-tag::before, .card .tag::before {{
    content: "";
    display: inline-block;
    width: 10px;
    height: 12px;
    flex-shrink: 0;
    background: currentColor;
    -webkit-mask: url("data:image/svg+xml,%3Csvg%20xmlns=%27http://www.w3.org/2000/svg%27%20viewBox=%270%200%2016%2020%27%20fill=%27none%27%20stroke=%27black%27%20stroke-width=%271.8%27%3E%3Cpath%20d=%27M2%201.75h12v16.5L8%2014l-6%204.25V1.75z%27/%3E%3C/svg%3E") center / contain no-repeat;
    mask: url("data:image/svg+xml,%3Csvg%20xmlns=%27http://www.w3.org/2000/svg%27%20viewBox=%270%200%2016%2020%27%20fill=%27none%27%20stroke=%27black%27%20stroke-width=%271.8%27%3E%3Cpath%20d=%27M2%201.75h12v16.5L8%2014l-6%204.25V1.75z%27/%3E%3C/svg%3E") center / contain no-repeat;
  }}
  .eyebrow {{
    color: var(--accent);
  }}
  .w-card h3, .article-card h2, .case-card h2, .r-card h3, .card h2 {{
    font-family: var(--serif) !important;
    font-optical-sizing: auto !important;
    font-weight: 700 !important;
    font-size: 22px !important;
    line-height: 1.18 !important;
    letter-spacing: -0.018em !important;
    color: var(--ink) !important;
  }}
  @media (max-width: 760px) {{
    .w-card h3 {{ font-size: 24px !important; }}
  }}
  .w-card p, .article-card .card-q, .article-card .card-desc, .case-card p, .card p {{
    color: #242320 !important;
    line-height: 1.48 !important;
  }}
  @media (hover: hover) {{
    html .w-card:hover h3, html .r-card:hover h3, html .article-card:hover h2,
    html .case-card:hover h2, html .card:hover h2 {{
      color: var(--ink-soft) !important;
    }}
  }}
  .related, .closing-line, .home-seo, .seo-band {{
    border-top-color: var(--ink) !important;
  }}
  .seo-strip:hover .seo-go, .all-essays:hover, .home-notes li a:hover span:first-child {{
    color: var(--accent);
    text-decoration-color: var(--accent);
  }}
  .btn-primary, .to-top, .feed-url button {{
    background: var(--ink) !important;
    border-color: var(--ink) !important;
    color: #FDFCFB !important;
  }}
  .btn-primary:hover, .feed-url button:hover {{
    background: #000000 !important;
    color: #FFFFFF !important;
  }}
  .cta-box {{
    background: var(--paper-soft) !important;
    border: 1px solid var(--rule) !important;
    padding: 24px 22px !important;
  }}
  .widget-frame {{
    background: var(--paper);
    border: 1px solid var(--rule);
    border-radius: 4px;
  }}
  .author-box .avatar {{
    background: #FAF8F5 !important;
    color: var(--ink) !important;
    border: 1px solid #CFC9BE !important;
    border-radius: 2px !important;
    letter-spacing: -0.02em;
  }}
  .author-box .avatar::after {{
    content: ".";
    color: var(--accent);
  }}
  .author-box .author-link {{
    color: var(--ink) !important;
    background: var(--paper-soft) !important;
  }}
  .author-box .author-link:hover {{
    color: var(--accent) !important;
  }}
  footer.sitefoot {{
    background: var(--paper-soft) !important;
    color: var(--ink-soft) !important;
    border-top: 1px solid var(--rule) !important;
  }}
  .sitefoot .sf-h, .sitefoot .sf-mark, .sitefoot .sf-news-text {{
    color: var(--ink) !important;
  }}
  .sitefoot .sf-col a {{ color: var(--ink-soft) !important; }}
  .sitefoot .sf-col a:hover {{ color: var(--ink) !important; text-decoration-color: var(--accent) !important; }}
  .sitefoot .sf-end {{ border-top-color: var(--rule) !important; }}
  .sitefoot .sf-form input[type="email"] {{
    background: var(--paper) !important;
    border-color: #CFC9BE !important;
    color: var(--ink) !important;
  }}
  .sitefoot .sf-form input[type="email"]:focus {{
    outline-color: var(--accent) !important;
    border-color: var(--accent) !important;
  }}
  .sitefoot .sf-form button {{
    background: var(--ink) !important;
    color: #FDFCFB !important;
  }}
  .sitefoot .sf-form button:hover {{ background: #000000 !important; }}
  .sitefoot .sf-news-note {{ color: var(--ink-soft) !important; }}
</style>
</head>
<body>

<div class="navwrap">
  <nav class="top" aria-label="Main">
    <a class="nav-home" href="/"><span class="wg" aria-hidden="true">wg</span><span class="nav-name">Widi Ginanjar</span></a>
    <div class="nav-links">
      <a href="/research/">Research</a>
      <a href="/writing/">Essays</a>
      <a href="/about.html">About</a>
      <a aria-current="page" href="/services/">SEO<span class="nav-long"> Consulting</span></a>
    </div>
    <div class="nav-social"><a href="mailto:hello@widiginanjar.com" onclick="gtag('event','contact_click',{{'method':'email','location':'nav'}});" aria-label="Email" title="Email"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><path d="m22 6-10 7L2 6"/></svg></a><a href="https://linkedin.com/in/widiginanjar" target="_blank" rel="noopener noreferrer" onclick="gtag('event','contact_click',{{'method':'linkedin','location':'nav'}});" aria-label="LinkedIn" title="LinkedIn"><svg width="17" height="17" aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M20.45 20.45h-3.55v-5.57c0-1.33-.02-3.04-1.85-3.04-1.86 0-2.14 1.45-2.14 2.94v5.67H9.36V9h3.41v1.56h.05c.48-.9 1.63-1.85 3.36-1.85 3.6 0 4.27 2.37 4.27 5.45v6.29zM5.34 7.43a2.06 2.06 0 1 1 0-4.12 2.06 2.06 0 0 1 0 4.12zM7.12 20.45H3.56V9h3.56v11.45z"/></svg></a><a href="https://www.instagram.com/wdwynson/" target="_blank" rel="noopener noreferrer" onclick="gtag('event','contact_click',{{'method':'instagram','location':'nav'}});" aria-label="Instagram" title="Instagram"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="0.6" fill="currentColor"/></svg></a></div>
  </nav>
  <nav class="subnav" aria-label="SEO Consulting">
    <a href="/services/">Overview</a>
    <a href="/notes/" aria-current="page">SEO Notes</a>
  </nav>
</div>

<div class="wrap">
  <h1>SEO Notes</h1>
  <p class="subhead">Short, specific write-ups drawn from real audits, not generic listicles.</p>
  <details class="feed-follow">
    <summary>Follow via RSS</summary>
    <p>Paste this address into a feed reader such as Feedly, Inoreader, or NetNewsWire.</p>
    <div class="feed-url"><input type="text" readonly value="https://widiginanjar.com/notes/feed.xml" aria-label="RSS"><button type="button" onclick="var i=this.previousElementSibling;i.select();if(navigator.clipboard)navigator.clipboard.writeText(i.value);this.textContent='Copied';">Copy</button></div>
  </details>
{nav}
{cards}
</div>

<footer class="sitefoot">
  <div class="sitefoot-in">
    <nav class="sf-col" aria-label="Writing"><p class="sf-h">Writing</p><a href="/writing/">Essays</a><a href="/research/">Research</a><a href="/notes/">SEO Notes</a></nav>
    <nav class="sf-col" aria-label="About"><p class="sf-h">About</p><a href="/about.html">About</a><a href="/services/">SEO Consulting</a><a href="/book.html">Book a call</a></nav>
    <nav class="sf-col" aria-label="Contact"><p class="sf-h">Contact</p><a href="mailto:hello@widiginanjar.com" onclick="gtag('event','contact_click',{{'method':'email','location':'site_footer'}});">Email</a><a href="https://linkedin.com/in/widiginanjar" target="_blank" rel="noopener noreferrer" onclick="gtag('event','contact_click',{{'method':'linkedin','location':'site_footer'}});">LinkedIn</a><a href="https://www.instagram.com/wdwynson/" target="_blank" rel="noopener noreferrer" onclick="gtag('event','contact_click',{{'method':'instagram','location':'site_footer'}});">Instagram</a></nav>
    <div class="sf-news">
      <p class="sf-h">Newsletter</p>
      <p class="sf-news-text">New essays and field notes by email.</p>
      <form class="sf-form" action="https://buttondown.com/api/emails/embed-subscribe/widiginanjar" method="post" target="_blank" onsubmit="gtag('event','newsletter_signup',{{'location':'site_footer'}});">
        <label class="sf-label" for="bd-email">Email address</label>
        <input type="email" name="email" id="bd-email" placeholder="Your email address" autocomplete="email" required>
        <input type="hidden" name="embed" value="1">
        <button type="submit">Subscribe <span aria-hidden="true">&rarr;</span></button>
      </form>
      <p class="sf-news-note">No spam. Unsubscribe anytime.</p>
    </div>
    <div class="sf-end"><a class="sf-mark" href="/"><span class="wg" aria-hidden="true">wg</span>Widi Ginanjar</a><span>&copy; 2026</span></div>
  </div>
</footer>

<script>
  /* hero photo: start blurred, sharpen once loaded (skipped for reduced motion) */
  (function () {{
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var imgs = document.querySelectorAll('.feat img, .art-hero .cover');
    if (!imgs.length) return;
    document.documentElement.classList.add('js-blur');
    imgs.forEach(function (i) {{
      function done() {{ i.classList.add('is-loaded'); }}
      if (i.complete && i.naturalWidth) done(); else {{ i.addEventListener('load', done); i.addEventListener('error', done); }}
    }});
  }})();
</script>
</body>
</html>
"""

CARD_TEMPLATE = """    <a class="article-card" href="/notes/{slug}.html">
      {thumb}
      <div class="card-body">
        <div class="article-card-top">
          <span class="tag">{tag}</span>
          <span class="go-arrow">&rarr;</span>
        </div>
        <h2>{title}</h2>
        <p>{description}</p>
        <p class="card-meta">{date_display}</p>
      </div>
    </a>
"""


def load_posts():
    posts = []
    for path in sorted(glob.glob(os.path.join(POSTS_DIR, "*.md"))):
        with open(path, "r", encoding="utf-8") as f:
            raw = f.read()
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.DOTALL)
        if not match:
            print(f"WARNING: {path} has no valid frontmatter, skipping")
            continue
        front = yaml.safe_load(match.group(1)) or {}
        body_md = match.group(2)
        slug = front.get("slug") or os.path.splitext(os.path.basename(path))[0]
        front["slug"] = slug
        front["body_md"] = body_md
        posts.append(front)
    posts.sort(key=lambda p: str(p.get("date", "")), reverse=True)
    return posts


def format_date(date_str):
    """'2026-07-16' -> 'July 16, 2026'. Falls back to raw string if unparseable."""
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S"):
        try:
            d = datetime.datetime.strptime(date_str, fmt)
            return d.strftime("%B %-d, %Y") if os.name != "nt" else d.strftime("%B %d, %Y")
        except ValueError:
            continue
    return date_str


def reading_time(text):
    """Rough estimate: 200 words per minute, minimum 1 minute. Strips HTML tags first."""
    plain = re.sub(r"<[^>]+>", " ", text)
    words = re.findall(r"\w+", plain)
    minutes = max(1, math.ceil(len(words) / 200))
    return f"{minutes} min read"


def render_sources(sources):
    if not sources:
        return ""
    items = []
    for s in sources:
        title = s.get("title", "")
        url = s.get("url", "")
        publisher = s.get("publisher", "")
        items.append(f'<li><a href="{url}" target="_blank" rel="noopener noreferrer">{title}</a>, {publisher}</li>')
    return (
        '<div class="sources" id="sources">\n<h2>Sources</h2>\n<ol>\n'
        + "\n".join(items)
        + "\n</ol>\n</div>"
    )


def cover_path(slug):
    """Site path of the note's cover (made by make_note_covers.py), or '' if there is none."""
    if os.path.exists(os.path.join(OUTPUT_DIR, "img", f"{slug}.jpg")):
        return f"/notes/img/{slug}.jpg"
    return ""


def image_json_line(slug):
    """The cover for the note's structured data, or nothing when the note has no cover."""
    if not os.path.exists(os.path.join(ROOT, "notes", "img", f"{slug}.jpg")):
        return ""
    return f'\n  "image": "https://widiginanjar.com/notes/img/{slug}.jpg",'


def og_image_tags(slug):
    path = cover_path(slug)
    if not path:
        return ""
    url = SITE_URL + path
    return (f'<meta property="og:image" content="{url}">\n'
            '<meta property="og:image:width" content="1200">\n'
            '<meta property="og:image:height" content="630">\n'
            f'<meta name="twitter:image" content="{url}">\n')


def thumb_html(slug):
    path = cover_path(slug)
    if not path:
        return ""
    return f'<span class="thumb" style="background-image:url({path})" aria-hidden="true"></span>'


ALL_NOTES = []


def side_block(post, date_display_plain, read_time):
    """Left column of a note: topic, date, length and a link to the sources."""
    tag = html.escape(str(post.get("tag", "seo")))
    rows = [("Topic", f'<a href="/notes/">{tag}</a>'), ("Published", date_display_plain), ("Length", read_time)]
    if post.get("sources"):
        rows.append(("Sources", '<a href="#sources">' + str(len(post["sources"])) + (' source</a>' if len(post["sources"]) == 1 else ' sources</a>')))
    return "    <dl>\n" + "".join(f"      <dt>{k}</dt><dd>{v}</dd>\n" for k, v in rows) + "    </dl>\n"


def related_notes(post, count=3):
    """More notes at the end of a note: same tag first, then the newest others."""
    others = [p for p in ALL_NOTES if p["slug"] != post["slug"]]
    if not others:
        return ""
    tag = str(post.get("tag", ""))
    picked = [p for p in others if str(p.get("tag", "")) == tag][:count]
    picked += [p for p in others if p not in picked][:count - len(picked)]
    cards = []
    for p in picked:
        cards.append(
            f'      <a class="r-card" href="/notes/{p["slug"]}.html" onclick="gtag(\'event\',\'note_end_click\',{{\'action\':\'related\'}});">\n'
            f'        {thumb_html(p["slug"])}\n'
            f'        <span class="r-tag">{html.escape(str(p.get("tag", "")))}</span>\n'
            f'        <h3>{html.escape(str(p.get("title", "")), quote=True)}</h3>\n'
            f'        <p>{html.escape(str(p.get("description", "")), quote=True)}</p>\n'
            '      </a>')
    return ('  <section class="related" aria-labelledby="related-title">\n'
            '    <h2 class="related-head" id="related-title">More notes</h2>\n'
            '    <div class="related-cards">\n' + "\n".join(cards) + '\n    </div>\n  </section>\n')


def build_article(post):
    title_raw = post.get("title", "Untitled")
    description_raw = post.get("description", "")
    tag_raw = post.get("tag", "seo")
    title = html.escape(title_raw, quote=True)
    description = html.escape(description_raw, quote=True)
    tag = html.escape(tag_raw)
    date = str(post.get("date", ""))
    date_display = format_date(date)
    slug = post["slug"]
    canonical = f"{SITE_URL}/notes/{slug}.html"

    body_html = markdown.markdown(
        post["body_md"], extensions=["extra", "sane_lists"]
    )
    # No large first letter when a note opens with a bold label such as "The bottom line:".
    if body_html.startswith("<p><strong>"):
        body_html = body_html.replace("<p>", '<p class="no-cap">', 1)
    read_time = reading_time(post["body_md"])
    date_plain = date_display
    date_display = f"{date_display} &middot; {read_time}"
    post["_date_display"] = date_display
    cap_raw = str(post.get("image_caption") or "").strip()
    cover_alt = html.escape(cap_raw or title_raw, quote=True)
    cpath = cover_path(slug)
    cover_caption_block = f'  <p class="cover-caption">{html.escape(cap_raw)}</p>\n' if (cpath and cap_raw) else ""

    html_out = ARTICLE_TEMPLATE.format(
        ga_id=GA_ID,
        title=title,
        seo_title=html.escape(str(post.get("seo_title") or title_raw), quote=True),
        title_json=json.dumps(title_raw),
        description=description,
        description_json=json.dumps(description_raw),
        canonical=canonical,
        linkedin_share="https://www.linkedin.com/sharing/share-offsite/?url=" + urllib.parse.quote(
            f"{canonical}?utm_source=linkedin&utm_medium=social&utm_campaign=share_button", safe=""),
        date=date,
        date_display=date_display,
        tag=tag,
        content=body_html,
        sources_block=render_sources(post.get("sources")),
        og_image=og_image_tags(slug),
        image_json=image_json_line(slug),
        cover_block=(f'    <img class="cover" src="{cpath}" alt="{cover_alt}" width="1200" height="630">\n' if cpath else ""),
        cover_caption_block=cover_caption_block,
        hero_class="" if cover_path(slug) else " no-cover",
        twitter_card="summary_large_image" if cover_path(slug) else "summary",
        side_block=side_block(post, date_plain, read_time),
        related=related_notes(post),
    )

    out_path = os.path.join(OUTPUT_DIR, f"{slug}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_out)
    print(f"Built {out_path}")


SECTION_MAP = {
    "mission-driven": "Mission-Driven & NGO",
    "ngo": "Mission-Driven & NGO",
    "practice notes": "Practice Notes",
    "ai search": "AI & Search",
    "ai & tech": "AI & Search",
    "hospitality": "Hospitality & F&B",
    "b2b": "B2B & Professional Services",
}

# Section shown first on /notes/, whatever the dates are
PINNED_SECTION = "Mission-Driven & NGO"
# Note shown first inside its own section
PINNED_NOTE = "grantmakers-check-your-website-first"


def build_index(posts):
    groups = {}
    group_order = []
    for p in posts:
        tag = p.get("tag", "seo")
        section = SECTION_MAP.get(tag, tag.title())
        if section not in groups:
            groups[section] = []
            group_order.append(section)
        groups[section].append(p)

    # Order sections by the most recent post date within each group
    group_order.sort(key=lambda s: str(groups[s][0].get("date", "")), reverse=True)
    # The pinned section always comes first; sort() is stable, so the rest keep their date order
    group_order.sort(key=lambda s: s != PINNED_SECTION)
    for section_posts in groups.values():
        section_posts.sort(key=lambda p: p["slug"] != PINNED_NOTE)

    def slugify(text):
        return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")

    # Quick-nav pills, only meaningful once there's more than one section
    nav_html = ""
    if len(group_order) > 1:
        pills = "\n".join(
            f'    <a href="#{slugify(section)}" class="nav-pill">{html.escape(section)}</a>'
            for section in group_order
        )
        nav_html = f'  <div class="section-nav">\n{pills}\n  </div>\n'

    sections_html = []
    for section in group_order:
        cards = "\n".join(
            CARD_TEMPLATE.format(
                slug=p["slug"],
                thumb=thumb_html(p["slug"]),
                tag=html.escape(p.get("tag", "seo")),
                title=html.escape(p.get("title", ""), quote=True),
                description=html.escape(p.get("description", ""), quote=True),
                date_display=p.get("_date_display", ""),
            )
            for p in groups[section]
        )
        sections_html.append(
            f'  <h2 class="section-heading" id="{slugify(section)}">{html.escape(section)}</h2>\n'
            f'  <div class="article-list">\n{cards}\n  </div>\n'
        )

    html_out = INDEX_TEMPLATE.format(
        ga_id=GA_ID, site_url=SITE_URL, nav=nav_html, cards="\n".join(sections_html)
    )
    out_path = os.path.join(OUTPUT_DIR, "index.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_out)
    print(f"Built {out_path}")


def short_date(date_str):
    """'2026-07-16' -> '16 Jul 2026', the same style as the essay cards on the homepage."""
    try:
        d = datetime.datetime.strptime(date_str[:10], "%Y-%m-%d")
        return f"{d.day} {d.strftime('%b %Y')}"
    except ValueError:
        return date_str


HOME_NOTE_TEMPLATE = """      <li><a href="/notes/{slug}.html" onclick="gtag('event','notes_click',{{'location':'homepage_list'}});"><span>{title}</span><span class="n-date">{date}</span></a></li>"""


def update_homepage(posts, limit=3):
    """Fill the block between the NOTES markers in /index.html with the newest notes."""
    path = os.path.join(ROOT, "index.html")
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        page = f.read()
    pattern = re.compile(r"(<!-- NOTES:START[^>]*-->\n).*?(<!-- NOTES:END -->)", re.DOTALL)
    if not pattern.search(page):
        print("Homepage has no NOTES markers, skipping homepage update")
        return
    items = "\n".join(
        HOME_NOTE_TEMPLATE.format(
            slug=p["slug"],
            title=html.escape(str(p.get("seo_title") or p.get("title", "")), quote=True),
            date=html.escape(short_date(str(p.get("date", "")))),
        )
        for p in posts[:limit]
    )
    page = pattern.sub(lambda m: m.group(1) + items + "\n" + m.group(2), page)
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Updated {path}")


def main():
    posts = load_posts()
    if not posts:
        print("No posts found in notes/posts/*.md")
        return
    ALL_NOTES[:] = posts
    for p in posts:
        build_article(p)
    build_index(posts)
    build_feed(posts)
    update_homepage(posts)
    # llms.txt and sitemap.xml are now built by scripts/build_site_index.py


def build_feed(posts):
    """notes/feed.xml: newest SEO notes for feed readers."""
    items = [{
        "title": str(p.get("title", "")),
        "link": f"{SITE_URL}/notes/{p['slug']}.html",
        "description": str(p.get("description", "")),
        "date": p.get("date", ""),
        "content_html": markdown.markdown(p["body_md"], extensions=["extra", "sane_lists"]),
    } for p in posts]
    write_feed(os.path.join(OUTPUT_DIR, "feed.xml"),
               title="SEO Notes by Widi Ginanjar",
               link=f"{SITE_URL}/notes/",
               feed_url=f"{SITE_URL}/notes/feed.xml",
               description="Short, specific write-ups drawn from real audits, not generic listicles.",
               language="en",
               items=items)


if __name__ == "__main__":
    main()
