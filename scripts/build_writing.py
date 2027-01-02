#!/usr/bin/env python3
"""
Build script for the Writing section (separate from build_notes.py).

Converts markdown files in writing/posts/*.md into static HTML pages under
writing/*.html, and regenerates writing/index.html listing all essays.

Write each essay as plain markdown with YAML frontmatter:

---
title: "My Essay Title"
description: "One-line description, under ~160 chars."
tag: esai pribadi
date: 2019-07-28
slug: my-essay-title
note: "Optional small footer line, for example where it was first published."
subtitle: "Optional line shown under the title."
image: img/cover.jpg   # optional, 1200x630, used for link previews
seo_title: "Optional title for Google results, with the words people search for"
republished: true   # optional, for essays first published elsewhere: shows "Pertama terbit <date>"
republished_date: 2026-12-11   # optional, with republished: when it came back here; used for ordering, the homepage and RSS
title_en: "Optional English translation of the title (llms.txt and search data only)"
description_en: "Optional English summary, shown on the English homepage card and in llms.txt"
question: "Optional guiding question in Indonesian, shown on the essay cards"
hero_text: below              # optional, puts the title under the cover when this essay leads the homepage and the cover is too light for white text
---

Photos: upload them to writing/img/ and use ![alt text](/writing/img/photo.jpg)
with the caption as *italic text* on the very next line.

Then normal markdown body below the second `---`.

Run: python3 scripts/build_writing.py
(Also runs automatically via GitHub Actions on every push that touches
writing/posts/*.md, see .github/workflows/build-writing.yml)

This script never touches /notes/ or llms.txt. It also refreshes the
"Tulisan terbaru" block on the homepage (index.html), between the
WRITING:START and WRITING:END markers, with the newest essay as the hero and the next six as cards.
"""

import os
import re
import glob
import json
import html
import math
import datetime
import hashlib
import urllib.parse

import yaml
import markdown

from rss import write_feed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS_DIR = os.path.join(ROOT, "writing", "posts")
EN_POSTS_DIR = os.path.join(POSTS_DIR, "en")
OUTPUT_DIR = os.path.join(ROOT, "writing")
EN_OUTPUT_DIR = os.path.join(OUTPUT_DIR, "en")
SITE_URL = "https://widiginanjar.com"
GA_ID = "G-XMWESDJT49"
# Optional public key from https://appreciate-button.com (e.g. "pk_...").
# Leave empty for instant monochrome Like toggle + GA4 tracking; paste your "pk_..." key
# anytime to show the live cross-reader appreciation count automatically.
APPRECIATE_KEY = os.environ.get("APPRECIATE_KEY", "").strip()


def render_appreciate_widget(slug, like_label, liked_label):
    if APPRECIATE_KEY:
        key_esc = html.escape(APPRECIATE_KEY, quote=True)
        lbl_esc = html.escape(like_label, quote=True)
        return (
            f'          <appreciate-button data-key="{key_esc}" data-label="{lbl_esc}"></appreciate-button>\n'
            '          <script src="https://appreciate-button.com/widget.js" async></script>\n'
        )
    slug_esc = html.escape(slug, quote=True)
    def_esc = html.escape(like_label, quote=True)
    lkd_esc = html.escape(liked_label, quote=True)
    return (
        f'          <button type="button" class="like-btn" data-slug="{slug_esc}" '
        f'data-default="{def_esc}" data-liked="{lkd_esc}" aria-pressed="false">\n'
        '            <svg class="heart-outline" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>\n'
        '            <svg class="heart-solid" width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg>\n'
        f'            <span class="like-text">{html.escape(like_label)}</span>\n'
        '          </button>\n'
    )

# Month names, so the script does not depend on the server locale.
MONTHS_ID = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]
MONTHS_EN = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

# Shared <head> start (analytics, fonts). Placeholders use %%NAME%% tokens
# so the CSS braces do not need escaping.
HEAD_COMMON = """<!DOCTYPE html>
<html lang="%%HTML_LANG%%">
<head>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=%%GA_ID%%"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', '%%GA_ID%%');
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
"""

CSS_COMMON = """  :root {
    --bg: #FFFFFF; --paper: #FFFFFF; --ink: #111111; --ink-soft: #6B6B6B;
    --accent: #111111; --accent-soft: #F2F2F2; --rule: #E4E4E4;
    --mono: 'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    --serif: 'Newsreader', Georgia, 'Times New Roman', serif;
    --sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  }
  * { box-sizing: border-box; }
  a { color: var(--accent); text-decoration: none; }
  a:hover { text-decoration: underline; }
  a:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; border-radius: 2px; }
  .back-link { font-family: var(--mono); font-size: 12.5px; color: var(--ink-soft); text-decoration: none; display: block; width: fit-content; margin-bottom: 32px; }
  .back-link:hover { color: var(--accent); text-decoration: none; }
  .eyebrow { font-family: var(--mono); font-size: 12px; letter-spacing: 0.06em; text-transform: lowercase; color: var(--accent); background: var(--accent-soft); display: inline-block; padding: 4px 10px; border-radius: 4px; margin-bottom: 14px; }  .navwrap { max-width: 1200px; margin: 0 auto; padding: 0 clamp(20px, 4.5vw, 48px); }
  nav.top { display: flex; justify-content: space-between; align-items: center; gap: 16px; padding: 20px 0; border-bottom: 1px solid var(--rule); flex-wrap: wrap; }
  .nav-home { font-family: var(--mono); font-size: 13px; color: var(--ink); letter-spacing: 0.02em; text-decoration: none; }
  .nav-links { display: flex; gap: 28px; flex-wrap: wrap; }
  .nav-links a { font-size: 15px; font-weight: 600; color: var(--ink); border-bottom: 2px solid transparent; padding-bottom: 3px; text-decoration: none; }
  .nav-links a:hover, .nav-home:hover { color: var(--accent); text-decoration: none; }
  .nav-links a:hover { border-bottom-color: var(--accent); }
  .site-foot { background: #111111; color: rgba(255,255,255,0.75); }
  .site-foot-in { max-width: 1200px; margin: 0 auto; padding: 28px clamp(20px, 4.5vw, 48px) 32px; display: flex; justify-content: space-between; align-items: center; gap: 12px 32px; flex-wrap: wrap; font-size: 13.5px; }
  .site-foot-in p { margin: 0; color: rgba(255,255,255,0.75); font-size: 13.5px; }
  .site-foot .links { display: flex; gap: 22px; }
  .site-foot .links a { display: inline-flex; align-items: center; justify-content: center; min-width: 32px; min-height: 32px; color: #E4E4E4; }
  .site-foot .links a:hover { color: #FFFFFF; text-decoration: none; }
  @media (max-width: 760px) { .nav-home { display: none; } nav.top { justify-content: flex-end; } }
  @media (max-width: 420px) { .nav-links { gap: 14px; } .nav-links a { font-size: 13px; } }
  /* shared nav: name on the left on every screen, lighter links */
  .nav-home { font-family: var(--serif) !important; font-weight: 700; font-size: 19px !important; letter-spacing: -0.01em !important; color: var(--ink); display: inline !important; text-decoration: none; }
  nav.top .nav-links { gap: 24px; }
  nav.top .nav-links a { font-size: 16px; font-weight: 600; color: var(--ink); }
  nav.top .nav-links a[aria-current] { color: var(--accent); border-bottom-color: var(--accent); }
  @media (max-width: 820px) { nav.top { justify-content: space-between !important; flex-wrap: nowrap !important; } }
  @media (max-width: 420px) { .nav-home { font-size: 15px !important; } nav.top .nav-links { gap: 12px !important; } nav.top .nav-links a { font-size: 13.5px !important; } }
"""

NAV = """<div class="navwrap">
  <nav class="top" aria-label="Main">
    <a class="nav-home" href="/"><span class="wg" aria-hidden="true">wg</span><span class="nav-name">Widi Ginanjar</span></a>
    <div class="nav-links">
      <a href="/research/">Research</a>
      <a aria-current="page" href="/writing/">Essays</a>
      <a href="/about.html">About</a>
      <a href="/services/">SEO<span class="nav-long"> Consulting</span></a>
    </div>
    <div class="nav-social"><a href="mailto:hello@widiginanjar.com" onclick="gtag('event','contact_click',{'method':'email','location':'nav'});" aria-label="Email" title="Email"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><path d="m22 6-10 7L2 6"/></svg></a><a href="https://linkedin.com/in/widiginanjar" target="_blank" rel="noopener noreferrer" onclick="gtag('event','contact_click',{'method':'linkedin','location':'nav'});" aria-label="LinkedIn" title="LinkedIn"><svg width="17" height="17" aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M20.45 20.45h-3.55v-5.57c0-1.33-.02-3.04-1.85-3.04-1.86 0-2.14 1.45-2.14 2.94v5.67H9.36V9h3.41v1.56h.05c.48-.9 1.63-1.85 3.36-1.85 3.6 0 4.27 2.37 4.27 5.45v6.29zM5.34 7.43a2.06 2.06 0 1 1 0-4.12 2.06 2.06 0 0 1 0 4.12zM7.12 20.45H3.56V9h3.56v11.45z"/></svg></a><a href="https://www.instagram.com/wdwynson/" target="_blank" rel="noopener noreferrer" onclick="gtag('event','contact_click',{'method':'instagram','location':'nav'});" aria-label="Instagram" title="Instagram"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="0.6" fill="currentColor"/></svg></a></div>
  </nav>
</div>
"""

FOOTER = """<footer class="sitefoot">
  <div class="sitefoot-in">
    <nav class="sf-col" aria-label="Writing"><p class="sf-h">Writing</p><a href="/writing/">Essays</a><a href="/research/">Research</a><a href="/notes/">SEO Notes</a></nav>
    <nav class="sf-col" aria-label="About"><p class="sf-h">About</p><a href="/about.html">About</a><a href="/services/">SEO Consulting</a><a href="/book.html">Book a call</a></nav>
    <nav class="sf-col" aria-label="Contact"><p class="sf-h">Contact</p><a href="mailto:hello@widiginanjar.com" onclick="gtag('event','contact_click',{'method':'email','location':'site_footer'});">Email</a><a href="https://linkedin.com/in/widiginanjar" target="_blank" rel="noopener noreferrer" onclick="gtag('event','contact_click',{'method':'linkedin','location':'site_footer'});">LinkedIn</a><a href="https://www.instagram.com/wdwynson/" target="_blank" rel="noopener noreferrer" onclick="gtag('event','contact_click',{'method':'instagram','location':'site_footer'});">Instagram</a></nav>
    <div class="sf-news">
      <p class="sf-h">Newsletter</p>
      <p class="sf-news-text">New essays and field notes by email.</p>
      <form class="sf-form" action="https://buttondown.com/api/emails/embed-subscribe/widiginanjar" method="post" target="_blank" onsubmit="gtag('event','newsletter_signup',{'location':'site_footer'});">
        <label class="sf-label" for="bd-email">Email address</label>
        <input type="email" name="email" id="bd-email" placeholder="Your email address" autocomplete="email" required>
        <input type="hidden" name="embed" value="1">
        <button type="submit">Subscribe <span aria-hidden="true">&rarr;</span></button>
      </form>
      <p class="sf-news-note">No spam. Unsubscribe anytime.</p>
    </div>
    <div class="sf-end"><a class="sf-mark" href="/"><span class="wg" aria-hidden="true">wg</span>Widi Ginanjar</a><span>&copy; 2027</span></div>
  </div>
</footer>
"""

# Footer line on every essay without its own "note" in the frontmatter.
DEFAULT_NOTE_ID = "Tulisan di situs ini adalah pandangan pribadi saya dan tidak mewakili organisasi tempat saya bekerja, dulu maupun sekarang."
DEFAULT_NOTE_EN = "The writing on this site is my personal view and does not represent any organisation I work for, past or present."

ARTICLE_TEMPLATE = HEAD_COMMON + """
<title>%%SEO_TITLE%% | Widi Ginanjar</title>
<meta name="description" content="%%DESCRIPTION%%">
<link rel="canonical" href="%%CANONICAL%%">%%HREFLANG_LINKS%%
<link rel="alternate" type="application/rss+xml" title="Esai Widi Ginanjar" href="/writing/feed.xml">

<meta property="og:type" content="article">
<meta property="og:title" content="%%TITLE%%">
<meta property="og:description" content="%%DESCRIPTION%%">
<meta property="og:url" content="%%CANONICAL%%">
<meta property="og:image" content="%%OG_IMAGE%%">
<meta property="og:locale" content="%%OG_LOCALE%%">
<meta property="og:site_name" content="Widi Ginanjar">
<meta name="twitter:card" content="summary_large_image">

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Article",
  "image": "%%OG_IMAGE%%",
  "headline": %%TITLE_JSON%%,%%ALT_HEADLINE%%
  "articleSection": %%ARTICLE_SECTION_JSON%%,
  "keywords": %%KEYWORDS_JSON%%,
  "inLanguage": "%%IN_LANGUAGE%%",
  "author": { "@type": "Person", "@id": "https://widiginanjar.com/#person", "name": "Widi Ginanjar", "url": "https://widiginanjar.com/about.html" },
  "mainEntityOfPage": "%%CANONICAL%%",
  "datePublished": "%%DATE%%",
  "dateModified": "%%DATE_MODIFIED%%",
  "publisher": { "@type": "Person", "name": "Widi Ginanjar", "url": "https://widiginanjar.com" },
  "description": %%DESCRIPTION_JSON%%
}
</script>

<style>
""" + CSS_COMMON + """  body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--sans); line-height: 1.7; -webkit-font-smoothing: antialiased; }
  .wrap { max-width: 1200px; margin: 0 auto; padding: 0 clamp(20px, 4.5vw, 48px); }
  .back-link { margin: 32px 0 24px; }
  .art-hero { margin-top: 40px; display: grid; grid-template-columns: 1fr minmax(0, 0.8fr); gap: 56px; align-items: center; padding-bottom: 48px; border-bottom: 1px solid var(--rule); }
  .art-hero.no-cover { grid-template-columns: 1fr; }
  .art-hero .cover { display: block; width: 100%; height: auto; aspect-ratio: 1200 / 630; object-fit: cover; border-radius: 12px; margin: 0; }
  .art-body { max-width: 42em; padding: 48px 0 72px; }
  .end-actions { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 40px; padding-top: 28px; border-top: 1px solid var(--rule); }
  .btn { display: inline-flex; align-items: center; gap: 8px; padding: 12px 18px; border-radius: 10px; border: 1px solid var(--rule); background: var(--paper); color: var(--ink); font-size: 15px; font-weight: 600; text-decoration: none; }
  .btn:hover { border-color: var(--accent); color: var(--accent); text-decoration: none; }
  .btn-primary { background: var(--accent); border-color: var(--accent); color: #FFFFFF; }
  .btn-primary:hover { background: #000000; color: #FFFFFF; }
  .to-top { position: fixed; right: 16px; bottom: 16px; padding: 9px 14px; border-radius: 999px; background: var(--accent); color: #FFFFFF; font-size: 13.5px; font-weight: 600; text-decoration: none; opacity: 0; pointer-events: none; transition: opacity 0.2s ease; }
  .to-top.show { opacity: 0.92; pointer-events: auto; }
  .to-top:hover { opacity: 1; text-decoration: none; color: #FFFFFF; }
  @media (max-width: 420px) { .end-actions .btn { flex: 1 1 100%; justify-content: center; } }
  h1 { font-family: var(--serif); font-weight: 600; font-size: clamp(28px, 3.6vw, 42px); line-height: 1.15; letter-spacing: -0.01em; margin: 0 0 12px; }
  .meta { font-size: 13px; color: var(--ink-soft); margin: 0; }
  @media (max-width: 760px) { .art-hero { grid-template-columns: 1fr; gap: 24px; padding-bottom: 32px; } .art-hero .cover { order: -1; } .art-body { padding: 32px 0 48px; } }
  article p { font-size: 16.5px; margin: 0 0 1.1em; overflow-wrap: anywhere; }
  article h2 { font-family: var(--serif); font-size: 21px; line-height: 1.3; margin: 1.6em 0 0.6em; }
  article blockquote { margin: 0 0 1.1em; padding-left: 16px; border-left: 2px solid var(--accent); color: var(--ink-soft); }
  article blockquote p { margin: 0 0 0.7em; font-size: inherit; color: inherit; }
    article blockquote p { margin: 0 0 0.7em; font-size: inherit; color: inherit; }
  article strong { color: var(--ink); }
  /* Links: a thin grey underline that turns solid black on hover. Links that
     leave the site get a small arrow, so readers know before they click. */
  article a { color: var(--ink); text-decoration: underline; text-decoration-color: #B8B8B8; text-decoration-thickness: 1px; text-underline-offset: 4px; transition: text-decoration-color 0.15s ease; }
  article a:hover { text-decoration-color: var(--ink); text-decoration-thickness: 2px; }
  article a[href^="http"]:not([href*="widiginanjar.com"])::after { content: "↗"; display: inline-block; margin-left: 0.15em; font-size: 0.72em; line-height: 1; vertical-align: 0.2em; color: var(--ink-soft); text-decoration: none; }
  article a[href^="http"]:not([href*="widiginanjar.com"]):hover::after { color: var(--ink); }
  .subtitle { font-family: var(--serif); font-size: 17px; color: var(--ink-soft); margin: 0 0 10px; }
  .subtitle { font-family: var(--serif); font-size: 17px; color: var(--ink-soft); margin: 0 0 10px; }
  article img { display: block; width: 100%; height: auto; border-radius: 8px; margin: 1.6em 0 8px; }
  article p:has(> img) { margin-bottom: 1.6em; }
  article p:has(> img) em { display: block; font-size: 13px; line-height: 1.5; color: var(--ink-soft); text-align: center; }
  .note { margin-top: 40px; padding-top: 20px; border-top: 1px solid var(--rule); font-size: 13px; color: var(--ink-soft); }
  @media (max-width: 640px) { article p { font-size: 16px; } }

  /* Type scale: body 17/16, lede 17/15.5, card title 20/18, card text 15.5/15, small 14, labels 12 */
  article p, article li { font-size: 17px; }
  .meta, .cta-box .cta-detail, .author-box p, .sources ol { font-size: 14px; }
  figcaption { font-size: 13px; }
  @media (max-width: 600px) {
    article p, article li { font-size: 16px; }
    .meta, .cta-box .cta-detail, .author-box p, .sources ol { font-size: 13.5px; }
    figcaption { font-size: 12.5px; }
  }
  /* Essay page, editorial style (Dec 2026), inspired by Aeon:
     full-width cover with the title on it, serif body text with a drop cap,
     and a side column with a short bio, word count and topic. */
  .art-hero:not(.no-cover) { position: relative; display: grid; grid-template-columns: 1fr; width: 100vw; margin: 0 0 0 calc(50% - 50vw); padding: 0; border: 0; min-height: min(78vh, 720px); align-items: end; overflow: hidden; background: #111111; }
  .art-hero:not(.no-cover) > * { grid-area: 1 / 1; }
  .art-hero:not(.no-cover) .cover { width: 100%; height: 100%; aspect-ratio: auto; border-radius: 0; object-fit: cover; order: 0; filter: brightness(0.52) saturate(0.9); }
  .art-hero:not(.no-cover) > div { position: relative; z-index: 1; color: #FFFFFF; text-align: center; max-width: 820px; margin: 0 auto; padding: 0 24px 46px; text-shadow: 0 1px 12px rgba(0, 0, 0, 0.45); }
  .art-hero:not(.no-cover) h1 { color: #FFFFFF; font-size: clamp(32px, 4.4vw, 52px); line-height: 1.1; }
  .art-hero:not(.no-cover) .subtitle { color: rgba(255, 255, 255, 0.92); font-family: var(--sans); font-size: clamp(16px, 1.4vw, 18px); line-height: 1.45; max-width: 34em; margin: 14px auto 18px; }
  .art-hero:not(.no-cover) .meta { color: rgba(255, 255, 255, 0.85); }
  .art-hero .meta { font-family: var(--sans); font-size: 15px; letter-spacing: 0; text-transform: none; }
  .art-hero .meta span { white-space: nowrap; }
  .art-hero .eyebrow { text-transform: uppercase; letter-spacing: 0.12em; background: none; padding: 0; }
  .art-hero:not(.no-cover) .eyebrow { color: #FFFFFF; opacity: 0.9; }
  .art-body { max-width: 680px; margin: 0 auto; padding: 56px 0 80px; display: grid; grid-template-columns: minmax(0, 1fr); }
  article p, article li { font-family: var(--serif); font-weight: 400; font-size: 17.5px; line-height: 1.7; color: #111111; }
  article h2 { font-size: 23px; margin-top: 1.8em; }
  article > p:first-child:not(:has(> strong:only-child))::first-letter { font-family: var(--serif); font-weight: 600; float: left; font-size: 3.4em; line-height: 0.82; margin: 0.08em 0.1em 0 0; color: var(--accent); }
  .art-side { order: 10; margin-top: 48px; padding-top: 28px; border-top: 1px solid var(--rule); color: var(--ink-soft); }
  .art-side p { margin: 0; }
  .art-side .side-en { font-size: 16.5px; line-height: 1.65; color: var(--ink); margin-bottom: 28px; }
  .art-side .side-en-label { font-weight: 600; }
  .art-side .side-line { font-size: 16px; line-height: 1.5; color: var(--ink-soft); margin-bottom: 10px; }
  .art-side .side-line a { color: var(--ink-soft); text-decoration: underline; text-decoration-color: var(--rule); text-underline-offset: 3px; }
  .art-side .side-line a:hover { color: var(--accent); text-decoration-color: var(--accent); }
  .art-side .side-topic { margin-top: 22px; }
  .art-side .side-topic a { font-family: var(--mono); font-size: 14px; color: var(--accent); text-decoration: underline; text-underline-offset: 4px; }
  @media (min-width: 1100px) {
    .art-body { width: min(1040px, 100%); max-width: none; grid-template-columns: minmax(210px, 240px) minmax(0, 660px); justify-content: space-between; column-gap: clamp(40px, 4.5vw, 64px); }
    article p, article li { font-size: 17.5px; }
    .art-body > * { grid-column: 2; }
    .art-body > .art-side { grid-column: 1; grid-row: 1 / span 10; align-self: start; position: sticky; top: 32px; order: 0; margin-top: 4px; padding-top: 0; border-top: 0; }
  }
  /* Phones and small tablets: like Aeon on mobile, the photo sits on top at full brightness
     and the title follows below it in dark text, aligned left. */
  @media (max-width: 760px) {
    .art-hero:not(.no-cover) { min-height: 0; align-items: start; background: none; }
    .art-hero:not(.no-cover) > * { grid-area: auto; }
    .art-hero:not(.no-cover) .cover { order: -1; height: auto; aspect-ratio: 16 / 10; filter: none; }
    .art-hero:not(.no-cover) > div { color: var(--ink); text-align: left; text-shadow: none; max-width: none; margin: 0; padding: 28px clamp(20px, 4.5vw, 48px) 8px; }
    .art-hero:not(.no-cover) h1 { color: var(--ink); font-size: clamp(28px, 7.5vw, 36px); line-height: 1.15; }
    .art-hero:not(.no-cover) .subtitle { color: var(--ink); font-size: 17px; margin: 14px 0 16px; }
    .art-hero:not(.no-cover) .meta { color: var(--ink-soft); font-size: 15px; }
    .art-hero:not(.no-cover) .eyebrow { color: var(--accent); opacity: 1; }
    .art-hero:not(.no-cover)::after { content: none; }
    .art-body { padding-top: 32px; }
  }
  @media (max-width: 600px) {
    article p, article li { font-size: 16px; line-height: 1.6; }
    article ul, article ol { padding-left: 1.2em; }
  }
  /* Research in nav (Dec 2026): short SEO label on small phones so four links fit on one line */
  .nav-long { display: inline; }
  @media (max-width: 480px) { .nav-long { display: none; } }
  /* Site-wide consistency (Dec 2026): labels in small caps without a box, card titles at
     one size, the same as the essay, research and notes lists. */
  .eyebrow { text-transform: uppercase; letter-spacing: 0.12em; background: none; padding: 0; border-radius: 0; font-size: 12px; }
  .article-card .tag, .case-card .tag, .w-card .tag { font-size: 12px; }
  .article-card h2, .case-card h2, .w-card:not(:first-child) .w-body h3 { font-size: 21px; line-height: 1.2; }
  @media (max-width: 600px) { .article-card h2, .case-card h2, .w-card:not(:first-child) .w-body h3 { font-size: 21px; } }
  /* Article header, editorial finish: serif standfirst, tighter photo-to-title spacing on phones, a hairline before the text. */
  .art-hero .subtitle, .art-hero:not(.no-cover) .subtitle { font-family: var(--serif); font-style: italic; }
  @media (max-width: 760px) {
    .art-hero:not(.no-cover) { gap: 0; }
    .art-hero:not(.no-cover) > div { margin: 0 clamp(20px, 4.5vw, 48px); padding: 24px 0 24px; border-bottom: 1px solid var(--rule); }
    .art-hero .subtitle, .art-hero:not(.no-cover) .subtitle { font-size: 19px; line-height: 1.4; color: var(--ink-soft); margin: 12px 0 16px; }
    .art-hero .meta, .art-hero:not(.no-cover) .meta { font-size: 13.5px; }
    .art-body { padding-top: 28px; }
  }
  /* Phone type scale, one step smaller: Plex Serif runs wide, so 15px reads like 16px elsewhere. */
  @media (max-width: 600px) {
    article p, article li { font-size: 15px; line-height: 1.65; }
    .art-hero h1, .art-hero:not(.no-cover) h1 { font-size: 26px; line-height: 1.18; }
    .art-hero .subtitle, .art-hero:not(.no-cover) .subtitle { font-size: 17px; line-height: 1.4; }
    .art-hero .meta, .art-hero:not(.no-cover) .meta { font-size: 13px; }
    article h2 { font-size: 20px; }
    article h3 { font-size: 17px; }
    .side-en, .art-side p { font-size: 14.5px; }
  }
  /* Header modelled on Aeon's phone layout: photo, a quiet mono label in sentence case, a strong serif title,
     a plain sans standfirst and a grey byline, with space instead of rules. */
  .art-hero .subtitle, .art-hero:not(.no-cover) .subtitle { font-family: var(--sans); font-style: normal; }
  @media (max-width: 760px) {
    .art-hero .eyebrow, .art-hero:not(.no-cover) .eyebrow { font-family: var(--mono); font-size: 14px; letter-spacing: 0.06em; text-transform: none; color: var(--ink); opacity: 1; margin-bottom: 14px; }
    .art-hero .eyebrow::first-letter { text-transform: uppercase; }
    .art-hero h1, .art-hero:not(.no-cover) h1 { font-size: 28px; line-height: 1.15; font-weight: 600; }
    .art-hero .subtitle, .art-hero:not(.no-cover) .subtitle { font-size: 17px; line-height: 1.5; color: var(--ink); margin: 16px 0 18px; }
    .art-hero .meta, .art-hero:not(.no-cover) .meta { font-family: var(--sans); font-size: 15px; color: var(--ink-soft); }
    .art-hero:not(.no-cover) > div { padding: 30px 0 36px; border-bottom: 0; }
    .art-hero:not(.no-cover) .cover { aspect-ratio: 16 / 9; }
    .art-body { padding-top: 8px; }
  }
  /* Articles: the nav stays at the top while reading, like Aeon, and the label gets a small tag icon. */
  .navwrap { position: sticky; top: 0; z-index: 50; background: var(--bg); box-shadow: 0 0 0 100vmax var(--bg); clip-path: inset(0 -100vmax); }
  html { scroll-padding-top: 88px; }
  .art-hero .eyebrow::before { content: ""; display: inline-block; width: 1em; height: 1em; margin-right: 0.5em; vertical-align: -0.15em; background: currentColor; -webkit-mask: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%220%200%2024%2024%22%20fill%3D%22none%22%20stroke%3D%22black%22%20stroke-width%3D%222%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%3E%3Cpath%20d%3D%22M12.586%202.586A2%202%200%200%200%2011.172%202H4a2%202%200%200%200-2%202v7.172a2%202%200%200%200%20.586%201.414l8.704%208.704a2.426%202.426%200%200%200%203.42%200l6.58-6.58a2.426%202.426%200%200%200%200-3.42z%22/%3E%3Ccircle%20cx%3D%227.5%22%20cy%3D%227.5%22%20r%3D%221.5%22/%3E%3C/svg%3E") center / contain no-repeat; mask: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%220%200%2024%2024%22%20fill%3D%22none%22%20stroke%3D%22black%22%20stroke-width%3D%222%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%3E%3Cpath%20d%3D%22M12.586%202.586A2%202%200%200%200%2011.172%202H4a2%202%200%200%200-2%202v7.172a2%202%200%200%200%20.586%201.414l8.704%208.704a2.426%202.426%200%200%200%203.42%200l6.58-6.58a2.426%202.426%200%200%200%200-3.42z%22/%3E%3Ccircle%20cx%3D%227.5%22%20cy%3D%227.5%22%20r%3D%221.5%22/%3E%3C/svg%3E") center / contain no-repeat; }
  /* Pull quote (":::" line in the Markdown): a sentence from the essay repeated large in green serif, like Aeon. */
  article p.pull { font-family: var(--serif); font-weight: 400; font-size: 30px; line-height: 1.25; color: var(--accent); margin: 1.4em 0 1.2em; padding: 0; letter-spacing: -0.005em; }
  @media (max-width: 600px) { article p.pull { font-size: 25px; line-height: 1.28; } }
  /* Nav, editorial finish (Dec 2026): menu labels in spaced capitals, like the small labels
     elsewhere on the site, and no rule under the nav. */
  nav.top { border-bottom: 0; }
  nav.top .nav-links a { font-family: var(--mono); font-size: 13px; font-weight: 500; letter-spacing: 0.12em; text-transform: uppercase; }
  @media (max-width: 420px) { nav.top .nav-links { gap: 12px !important; } nav.top .nav-links a { font-size: 11px !important; letter-spacing: 0.06em; } }

  /* rebrand Dec 2026: wg mark, black and white nav, social icons (see BRAND_GUIDE.md section 2) */
  nav.top { display: flex !important; align-items: center !important; justify-content: space-between; flex-wrap: nowrap !important; gap: 16px; }
  nav.top .nav-home, nav.top .nav-h1 a { display: inline-flex !important; align-items: center; gap: 10px; font-family: var(--serif) !important; font-weight: 600 !important; font-size: 19px !important; line-height: 1 !important; color: var(--ink); text-decoration: none; white-space: nowrap; }
  nav.top .nav-h1 { margin: 0; font-size: inherit; line-height: 1; }
  nav.top .wg { display: inline-flex; align-items: center; justify-content: center; width: 28px; height: 28px; flex-shrink: 0; background: #111111; color: #FFFFFF; border-radius: 5px; font-family: var(--serif); font-weight: 600; font-size: 16px; line-height: 1; letter-spacing: -0.01em; padding-bottom: 2px; box-sizing: border-box; }
  nav.top .nav-links { display: flex; align-items: center; margin-left: auto; }
  nav.top .nav-links a { line-height: 1; padding-bottom: 0 !important; }
  nav.top .nav-social { display: flex; align-items: center; gap: 16px; padding-left: 24px; margin-left: 4px; border-left: 1px solid #E4E4E4; height: 18px; }
  nav.top .nav-social a { display: flex; color: #111111; }
  nav.top .nav-social a:hover { opacity: 0.6; }
  @media (max-width: 1000px) { nav.top .nav-social { display: none; } }
  @media (max-width: 420px) { nav.top .nav-home, nav.top .nav-h1 a { font-size: 15px !important; gap: 8px; } nav.top .wg { width: 24px; height: 24px; font-size: 14px; } }
  @media (max-width: 420px) { nav.top .nav-links { flex-wrap: nowrap !important; gap: 10px !important; } nav.top .nav-links a { letter-spacing: 0.03em !important; white-space: nowrap; } }
  @media (max-width: 374px) { nav.top .nav-home .wg + *, nav.top .nav-name { display: none; } }
  /* bigger nav on computers (Dec 2026): the nav no longer looks lost over full-width photos */
  @media (min-width: 1001px) {
    nav.top { padding-top: 18px !important; padding-bottom: 18px !important; }
    nav.top .nav-home, nav.top .nav-h1 a { font-size: 19px !important; gap: 10px !important; }
    nav.top .wg { width: 28px; height: 28px; font-size: 16px; border-radius: 5px; }
    nav.top .nav-links { gap: 24px !important; }
    nav.top .nav-links a { font-size: 12.5px !important; letter-spacing: 0.11em !important; }
    nav.top .nav-social { gap: 16px; padding-left: 22px; height: 18px; }
    nav.top .nav-social svg { width: 17px; height: 17px; }
  }
  /* type system (Dec 2026, BRAND_GUIDE.md section 3): article text in Newsreader like Aeon, side notes and short text in Inter */
  article > p:not(.pull), article > ul > li, article > ol > li, article > blockquote p, main.content > p, main.content > ul > li, main.content > ol > li, main.content > .intro > p { font-family: var(--serif); font-weight: 400; font-size: 17.5px; line-height: 1.72; color: #111111; }
  article > h2, main.content > h2 { font-family: var(--serif); font-weight: 600; font-size: 24px; line-height: 1.25; letter-spacing: -0.005em; }
  article > h3, main.content > h3 { font-family: var(--serif); font-weight: 600; font-size: 20px; line-height: 1.3; }
  article strong, main.content strong { font-weight: 600; }
  article p:has(> img) em { font-family: var(--sans); }
  /* footer (Dec 2026): light grey with link columns, like Aeon */
  footer.sitefoot { display: block; padding: 0; margin: 0; border: 0; max-width: none; width: auto; background: #F4F4F4; color: #5C5C5C; font-family: var(--sans); font-size: 14px; line-height: 1.6; text-align: left; }
  .sitefoot-in { max-width: 1200px; margin: 0 auto; padding: 48px clamp(20px, 4.5vw, 48px) 32px; display: grid; grid-template-columns: repeat(3, minmax(0, 200px)); gap: 28px 32px; }
  .sitefoot .sf-col { display: flex; flex-direction: column; align-items: flex-start; }
  .sitefoot .sf-h { font-family: var(--mono); font-size: 11.5px; letter-spacing: 0.14em; text-transform: uppercase; color: #111111; margin: 0 0 12px; }
  .sitefoot .sf-col a { color: #5C5C5C; text-decoration: none; padding: 3px 0; }
  .sitefoot .sf-col a:hover { color: #111111; text-decoration: underline; text-underline-offset: 3px; }
  .sitefoot .sf-end { grid-column: 1 / -1; display: flex; justify-content: space-between; align-items: center; gap: 16px; border-top: 1px solid #E4E4E4; padding-top: 20px; margin-top: 8px; }
  .sitefoot .sf-mark { display: inline-flex; align-items: center; gap: 10px; font-family: var(--serif); font-weight: 600; font-size: 17px; color: #111111; text-decoration: none; }
  .sitefoot .wg { display: inline-flex; align-items: center; justify-content: center; width: 26px; height: 26px; background: #111111; color: #FFFFFF; border-radius: 5px; font-family: var(--serif); font-weight: 600; font-size: 15px; line-height: 1; padding-bottom: 2px; box-sizing: border-box; }
  @media (max-width: 600px) { .sitefoot-in { grid-template-columns: 1fr 1fr; padding-top: 40px; } }
  /* newsletter sign-up in the footer (Buttondown, username widiginanjar), like Aeon */
  .sitefoot-in { grid-template-columns: repeat(3, minmax(0, 180px)) minmax(260px, 1fr) !important; }
  .sitefoot .sf-news { max-width: 380px; justify-self: end; width: 100%; }
  .sitefoot .sf-news-text { font-family: var(--serif); font-size: 18px; line-height: 1.35; color: #111111; margin: 0 0 14px; }
  .sitefoot .sf-label { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
  .sitefoot .sf-form { display: flex; gap: 8px; }
  .sitefoot .sf-form input[type="email"] { flex: 1; min-width: 0; font: inherit; font-size: 15px; padding: 11px 12px; border: 1px solid #BDBDBD; border-radius: 0; background: #FFFFFF; color: #111111; }
  .sitefoot .sf-form input[type="email"]:focus { outline: 2px solid #111111; outline-offset: 1px; border-color: #111111; }
  .sitefoot .sf-form button { font-family: var(--sans); font-size: 15px; font-weight: 500; padding: 11px 16px; border: 0; border-radius: 0; background: #111111; color: #FFFFFF; cursor: pointer; white-space: nowrap; }
  .sitefoot .sf-form button:hover { background: #000000; }
  .sitefoot .sf-news-note { font-size: 12.5px; color: #6B6B6B; margin: 10px 0 0; }
  @media (max-width: 900px) { .sitefoot-in { grid-template-columns: repeat(3, minmax(0, 1fr)) !important; } .sitefoot .sf-news { grid-column: 1 / -1; justify-self: start; max-width: 460px; } }
  @media (max-width: 600px) { .sitefoot-in { grid-template-columns: 1fr 1fr !important; } }
  /* nav over the hero photo (Dec 2026, like Aeon): white nav on full-width hero photos, computer only */
  @media (min-width: 761px) {
    body:has(.art-hero:not(.no-cover)) .navwrap, body:has(.feat) .wrap.topbar { position: absolute !important; top: 0; left: 0; right: 0; background: transparent !important; box-shadow: none !important; clip-path: none !important; z-index: 60; }
    body:has(.art-hero:not(.no-cover)) nav.top, body:has(.feat) nav.top { background: transparent !important; box-shadow: none !important; }
    body:has(.art-hero:not(.no-cover)) nav.top a, body:has(.feat) nav.top a { color: #FFFFFF !important; }
    body:has(.art-hero:not(.no-cover)) nav.top .wg, body:has(.feat) nav.top .wg { background: #FFFFFF; color: #111111; }
    body:has(.art-hero:not(.no-cover)) nav.top .nav-social, body:has(.feat) nav.top .nav-social { border-left-color: rgba(255, 255, 255, 0.45); }
    body:has(.art-hero:not(.no-cover)) nav.top .nav-links a[aria-current] { border-bottom-color: #FFFFFF !important; }
    .art-hero:not(.no-cover)::before, .feat::before { content: ""; position: absolute; left: 0; right: 0; top: 0; height: 180px; background: linear-gradient(rgba(0, 0, 0, 0.5), rgba(0, 0, 0, 0)); z-index: 2; pointer-events: none; }
    .art-hero:not(.no-cover) { min-height: min(66vh, 580px) !important; }
    .art-hero:not(.no-cover) h1 { font-size: clamp(34px, 3.5vw, 46px) !important; line-height: 1.1 !important; }
    .feat { height: min(60vh, 540px); }
  }
  /* Aeon touches (Dec 2026): covers turn black and white on hover, hero photos sharpen from a blur on load */
  @media (hover: hover) {
    .w-card .thumb, .article-card .thumb, .case-card .thumb, .card .thumb, .r-card .thumb { transition: filter 0.35s ease; }
    html .w-card:hover .thumb, html .article-card:hover .thumb, html .case-card:hover .thumb, html .card:hover .thumb, html .r-card:hover .thumb { filter: grayscale(1) contrast(1.08); }
    html .w-card:hover h3, html .r-card:hover h3, html .article-card:hover h2, html .case-card:hover h2, html .card:hover h2 { color: #6B6B6B; text-decoration: none; }
  }
  .feat img, .art-hero .cover { transition: filter 0.9s ease, transform 0.9s ease; }
  .js-blur .feat img:not(.is-loaded), .js-blur .art-hero .cover:not(.is-loaded) { filter: blur(24px); transform: scale(1.04); }
  .js-blur .art-hero:not(.no-cover) .cover:not(.is-loaded) { filter: blur(24px) brightness(0.5) saturate(0.9); }
  @media (max-width: 600px) {
    article > p:not(.pull), article > ul > li, article > ol > li, main.content > p, main.content > ul > li, main.content > ol > li, main.content > .intro > p { font-size: 17px; line-height: 1.65; }
    article > h2, main.content > h2 { font-size: 21px; }
    article > h3, main.content > h3 { font-size: 18px; }
  }
  /* Baca juga: three more essays at the end of every essay, the same cards as the homepage */
  .related { width: min(1040px, 100%); margin: 0 auto; border-top: 1px solid #111111; padding: 24px 0 80px; }
  .related-head { font-family: var(--mono); font-size: 13px; font-weight: 400; letter-spacing: 0.14em; text-transform: uppercase; color: var(--ink); margin: 0 0 28px; }
  .related-cards { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 40px 32px; }
  .r-card { display: flex; flex-direction: column; color: var(--ink); text-decoration: none; }
  .r-card:hover { text-decoration: none; }
  .r-card .thumb { display: block; width: 100%; aspect-ratio: 16 / 9; background: #F2F2F2 center / cover no-repeat; box-shadow: inset 0 0 0 1px rgba(0, 0, 0, 0.08); margin-bottom: 20px; }
  .r-card .r-tag { font-family: var(--mono); font-size: 13px; letter-spacing: 0.02em; color: var(--ink); }
  .r-card h3 { font-family: var(--serif); font-weight: 600; font-size: 21px; line-height: 1.18; letter-spacing: -0.01em; margin: 8px 0 10px; color: var(--ink); transition: color 0.2s ease; }
  .r-card p { font-family: var(--sans); font-size: 15px; line-height: 1.48; color: var(--ink); margin: 0; }
  @media (max-width: 1000px) { .related-cards { grid-template-columns: repeat(2, minmax(0, 1fr)); } .r-card:nth-child(3) { display: none; } }
  @media (max-width: 640px) { .related-cards { grid-template-columns: 1fr; gap: 36px; } .r-card:nth-child(3) { display: flex; } .r-card h3 { font-size: 22px; } }
  /* reply line at the end of an essay: readers answer by email or Instagram instead of a comment box */
  .reply-line { font-family: var(--serif); font-size: 20px; line-height: 1.45; color: var(--ink); margin: 40px 0 0; padding-top: 28px; border-top: 1px solid var(--rule); }
  .reply-line a { color: var(--ink); text-decoration: underline; text-underline-offset: 4px; }
  .author-line { font-family: var(--sans); font-size: 15px; line-height: 1.6; color: var(--ink-soft); margin: 40px 0 0; }
  .author-line a { color: var(--ink); text-decoration: underline; text-underline-offset: 3px; }
  .author-line + .reply-line { margin-top: 24px; }
  .reply-line + .end-actions { margin-top: 24px; padding-top: 0; border-top: 0; }
  /* optional language edition switcher in top byline and side column */
  .art-hero .meta a.meta-lang { color: inherit; font-weight: 500; text-decoration: underline; text-underline-offset: 3px; text-decoration-thickness: 1px; }
  .art-hero:not(.no-cover) .meta a.meta-lang { color: #FFFFFF; }
  @media (max-width: 760px) { .art-hero:not(.no-cover) .meta a.meta-lang { color: var(--ink); } }
  .art-hero.no-cover .meta a.meta-lang { color: var(--ink); }
  .art-side .side-en a { color: var(--ink); font-weight: 500; text-decoration: underline; text-underline-offset: 3px; }
  /* Cover caption directly beneath the hero photo (Aeon-style documentary credit line) */
  .cover-caption { font-family: var(--sans); font-size: 12.5px; line-height: 1.45; color: var(--ink-soft); text-align: right; margin: 10px 0 0; }
  @media (max-width: 760px) {
    .cover-caption { text-align: left; font-size: 12px; margin: -22px 0 24px; }
  }
  /* Author bio at top-left of .art-side on wide screens (like Aeon), dropping cleanly to bottom on smaller screens */
  .side-bio { font-family: var(--sans); font-size: 14.5px; line-height: 1.6; color: var(--ink-soft); margin: 0 0 24px !important; padding-bottom: 22px; border-bottom: 1px solid var(--rule); }
  .side-bio strong { font-weight: 600; color: var(--ink); }
  .side-bio a { color: var(--ink); text-decoration: underline; text-underline-offset: 3px; }
  @media (min-width: 1100px) {
    .art-body > .author-line { display: none; }
  }
  @media (max-width: 1099px) {
    .side-bio { display: none; }
  }
  /* TL;DR in the left margin on wide screens (keeping its exact heading), and right above
     paragraph 1 on smaller screens so the opening narrative sentence keeps its drop cap */
  .side-tldr { font-family: var(--sans); font-size: 14px; line-height: 1.58; color: var(--ink-soft); margin-bottom: 24px; padding-bottom: 22px; border-bottom: 1px solid var(--rule); }
  .side-tldr p { font-family: var(--sans) !important; font-size: 14px !important; line-height: 1.5 !important; color: var(--ink) !important; margin: 0 0 10px !important; }
  .side-tldr strong { font-weight: 600; color: var(--ink); }
  .side-tldr ul { margin: 0; padding-left: 1.15em; }
  .side-tldr li { font-family: var(--sans) !important; font-size: 13.5px !important; line-height: 1.56 !important; color: var(--ink-soft) !important; margin: 0 0 8px !important; }
  .side-tldr li:last-child { margin-bottom: 0 !important; }
  @media (max-width: 1099px) {
    .art-body:has(.side-tldr) > .art-side { display: contents; }
    .art-body:has(.side-tldr) .side-tldr { order: -1; margin: 0 0 28px; padding: 0 0 22px; border-bottom: 1px solid var(--rule); }
    .art-body:has(.side-tldr) .side-meta { order: 10; margin-top: 48px; padding-top: 28px; border-top: 1px solid var(--rule); color: var(--ink-soft); }
  }
  /* Data tables in essays: three horizontal rules, no fills; wide tables scroll sideways inside their own box on phones */
  article .tbl-block { margin: 1.8em 0 2em; font-family: var(--sans); color: var(--ink); }
  article .tbl-caption { font-size: 14px; line-height: 1.45; margin: 0 0 8px; }
  article .table-wrap { width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; }
  article table.booktabs { width: 100%; border-collapse: collapse; font-size: 13px; line-height: 1.42; font-variant-numeric: tabular-nums; }
  article table.booktabs thead tr { border-top: 1.6px solid var(--ink); border-bottom: 1px solid var(--ink); }
  article table.booktabs tbody { border-bottom: 1.6px solid var(--ink); }
  article table.booktabs th { font-weight: 600; text-align: left; vertical-align: bottom; padding: 8px 10px 8px 0; }
  article table.booktabs td { vertical-align: top; padding: 5px 10px 5px 0; }
  article table.booktabs tr.group-start td { border-top: 1px solid var(--ink); padding-top: 9px; }
  article table.booktabs tr.group-end td { padding-bottom: 9px; }
  article table.booktabs .num { text-align: right; }
  article table.booktabs td.num { white-space: nowrap; }
  article table.booktabs th:last-child, article table.booktabs td:last-child { padding-right: 0; }
  article table.booktabs tr.highlight-zero td { color: var(--accent); font-weight: 600; }
  article .tbl-block p.tbl-note { font-family: var(--sans); font-size: 12.5px; line-height: 1.5; color: var(--ink-soft); margin: 8px 0 0; }
  @media (max-width: 700px) { article table.booktabs { min-width: 520px; font-size: 12.5px; } article table.booktabs:has(.var-col) { min-width: 760px; } }
  /* Aeon-style Small Caps section transitions (replacing mid-essay <hr> dividers while keeping endnote <hr>) */
  article p.sec-open { margin-top: 2.4em !important; }
  article p.sec-open .lead-in { text-transform: uppercase; font-size: 0.80em; letter-spacing: 0.085em; font-weight: 600; color: var(--ink); }
  /* End-of-essay Aeon colophon: quiet correspondence line + 1-click appreciate + clean text share strip */
  .essay-colophon { margin: 40px 0 0; padding: 24px 0; border-top: 1px solid var(--rule); border-bottom: 1px solid var(--rule); }
  .author-line + .essay-colophon { margin-top: 24px; }
  .essay-colophon .reply-line { font-family: var(--serif); font-style: italic; font-size: 17.5px; line-height: 1.52; color: #333333; margin: 0 0 18px; padding: 0; border: 0; }
  .essay-colophon .reply-line a { font-style: normal; color: var(--ink); text-decoration: underline; text-decoration-color: #999999; text-underline-offset: 4px; }
  .essay-colophon .reply-line a:hover { text-decoration-color: var(--ink); }
  .colophon-bar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px 16px; }
  .like-btn { display: inline-flex; align-items: center; gap: 8px; padding: 6px 13px; border: 1px solid #CCCCCC; border-radius: 0; background: #FFFFFF; color: var(--ink); font-family: var(--sans); font-size: 13.5px; font-weight: 500; cursor: pointer; transition: background 0.15s ease, color 0.15s ease, border-color 0.15s ease; }
  .like-btn:hover { border-color: var(--ink); }
  .like-btn .heart-solid { display: none; }
  .like-btn.is-liked { background: var(--ink); border-color: var(--ink); color: #FFFFFF; }
  .like-btn.is-liked .heart-outline { display: none; }
  .like-btn.is-liked .heart-solid { display: inline-block; }
  appreciate-button { --appreciate-size: 1.35rem; --appreciate-default: #6B6B6B; --appreciate-hover: #111111; --appreciate-clicked: #111111; --appreciate-full: #111111; }
  .colophon-share { display: inline-flex; align-items: center; gap: 10px; font-family: var(--sans); font-size: 13px; color: var(--ink-soft); }
  .colophon-share .share-prefix { font-family: var(--mono); font-size: 11.5px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink-soft); }
  .colophon-share .share-link { background: none; border: 0; padding: 0; font: inherit; font-weight: 500; color: var(--ink); text-decoration: underline; text-decoration-color: #BDBDBD; text-underline-offset: 4px; cursor: pointer; }
  .colophon-share .share-link:hover { text-decoration-color: var(--ink); }
  .colophon-share .share-dot { color: #CCCCCC; }

  /* Editorial Field Notebook v2 Crisp Edition (Dec 2026, BRAND_GUIDE.md):
     Crisp Gallery Ivory #FDFCFB, Soft Warm Paper #F5F2EC, Deep Ink #111110,
     5% Editorial Terracotta #A63A22, open wg. colophon, full-width crystal-clear
     heroes, and Newsreader Display Optical Size (opsz 6..72). */
  :root {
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
  }
  html, body {
    background: var(--bg);
    color: var(--ink);
    font-optical-sizing: auto;
    text-rendering: optimizeLegibility;
  }
  a { color: var(--ink); }
  .topbar, .navwrap { background: var(--bg); box-shadow: 0 0 0 100vmax var(--bg); }
  .band-cta, .band-hero { background: var(--bg) !important; }
  nav.top .nav-home, nav.top .nav-h1 a, .sitefoot .sf-mark {
    align-items: baseline !important;
  }
  nav.top .nav-links a:hover, nav.top .nav-home:hover, nav.top .nav-h1 a:hover { color: var(--ink); }
  nav.top .nav-links a:hover, nav.top .nav-links a[aria-current] { color: var(--ink); border-bottom-color: var(--accent); }
  nav.top .nav-social { border-left-color: var(--rule); }
  nav.top .nav-social a { color: var(--ink); }
  nav.top .wg, .sitefoot .wg {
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
  }
  nav.top .wg::after, .sitefoot .wg::after {
    content: ".";
    color: var(--accent);
  }
  .sitefoot .wg { font-size: 19px !important; }
  @media (min-width: 1001px) {
    nav.top .wg { font-size: 21px !important; width: auto !important; height: auto !important; border-radius: 0 !important; }
  }
  @media (max-width: 420px) {
    nav.top .wg { font-size: 17px !important; width: auto !important; height: auto !important; }
  }

  /* Full-width crystal-clear heroes: 100% natural color clarity (zero grey fog),
     localized top/bottom scrims only behind white text */
  .feat img, .art-hero:not(.no-cover) .cover, .svc-hero img {
    filter: contrast(1.04) saturate(1.04) !important;
  }
  .js-blur .feat img:not(.is-loaded),
  .js-blur .art-hero .cover:not(.is-loaded),
  .js-blur .art-hero:not(.no-cover) .cover:not(.is-loaded) {
    filter: blur(20px) contrast(1.04) saturate(1.04) !important;
    transform: scale(1.03);
  }
  .feat::after {
    background: radial-gradient(ellipse 80% 55% at 50% 78%, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 100%),
                linear-gradient(to top, rgba(0,0,0,0.68) 0%, rgba(0,0,0,0.26) 44%, rgba(0,0,0,0) 74%) !important;
  }
  .feat-in {
    z-index: 3 !important;
  }
  .feat h2 {
    font-family: var(--serif) !important;
    font-optical-sizing: auto !important;
    font-weight: 700 !important;
    font-size: clamp(30px, 3.3vw, 44px) !important;
    line-height: 1.08 !important;
    letter-spacing: -0.02em !important;
    text-shadow: 0 2px 18px rgba(0,0,0,0.42) !important;
  }
  .feat-q {
    color: #FFFFFF !important;
    opacity: 0.98 !important;
    text-shadow: 0 1px 12px rgba(0,0,0,0.45) !important;
  }
  @media (min-width: 761px) {
    body:has(.art-hero:not(.no-cover)) .navwrap, body:has(.feat) .wrap.topbar {
      background: transparent !important;
      box-shadow: none !important;
    }
    body:has(.art-hero:not(.no-cover)) nav.top .wg, body:has(.feat) nav.top .wg {
      background: transparent !important;
      color: #FFFFFF !important;
    }
    body:has(.art-hero:not(.no-cover)) nav.top .wg::after, body:has(.feat) nav.top .wg::after {
      color: #E88468 !important;
    }
    .art-hero:not(.no-cover)::before, .feat::before {
      height: 140px !important;
      background: linear-gradient(to bottom, rgba(0,0,0,0.52) 0%, rgba(0,0,0,0.16) 58%, rgba(0,0,0,0) 100%) !important;
      z-index: 2 !important;
    }
    .art-hero:not(.no-cover)::after {
      content: "";
      position: absolute;
      inset: 0;
      background: radial-gradient(ellipse 80% 55% at 50% 78%, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 100%),
                  linear-gradient(to top, rgba(0,0,0,0.68) 0%, rgba(0,0,0,0.26) 45%, rgba(0,0,0,0) 76%) !important;
      z-index: 1;
      pointer-events: none;
    }
    .art-hero:not(.no-cover) > div {
      z-index: 3 !important;
      text-shadow: 0 2px 18px rgba(0,0,0,0.42) !important;
    }
    .art-hero:not(.no-cover) h1 {
      font-family: var(--serif) !important;
      font-optical-sizing: auto !important;
      font-weight: 700 !important;
      letter-spacing: -0.02em !important;
    }
    .art-hero:not(.no-cover) .eyebrow {
      color: #FFFFFF !important;
    }
  }
  @media (max-width: 760px) {
    .art-hero:not(.no-cover)::before, .art-hero:not(.no-cover)::after {
      content: none !important;
      display: none !important;
    }
    .art-hero .eyebrow, .art-hero:not(.no-cover) .eyebrow {
      color: var(--accent) !important;
    }
    .art-hero h1, .art-hero:not(.no-cover) h1 {
      font-weight: 700 !important;
      letter-spacing: -0.018em !important;
    }
  }

  /* Prose, drop caps, pull quotes & links: crisp #111110 ink + 5% terracotta rule/underline */
  article > p:not(.pull), article > ul > li, article > ol > li, article > blockquote p,
  main.content > p, main.content > ul > li, main.content > ol > li, main.content > .intro > p,
  article p, article li {
    color: var(--ink);
    font-optical-sizing: auto;
  }
  article > h2, main.content > h2, article > h3, main.content > h3, h1 {
    font-optical-sizing: auto;
  }
  article a, main.content a, .about-text a, .side-bio a, .author-line a {
    color: var(--ink);
    text-decoration: underline;
    text-decoration-color: var(--accent);
    text-decoration-thickness: 1.5px;
    text-underline-offset: 3px;
    background: none;
  }
  article a:hover, main.content a:hover, .about-text a:hover, .side-bio a:hover, .author-line a:hover {
    color: var(--accent);
    background: var(--accent-soft);
    text-decoration-thickness: 2px;
  }
  article > p:first-child:not(:has(> strong:only-child))::first-letter {
    color: var(--ink) !important;
    font-weight: 700 !important;
  }
  article p.pull {
    color: var(--ink) !important;
    border-left: 2.5px solid var(--accent);
    padding-left: 20px !important;
  }
  article blockquote, blockquote {
    border-left: 2px solid var(--accent) !important;
    color: var(--ink-soft);
  }

  /* Essay colophon, appreciate button & tag filters */
  .essay-colophon { border-top-color: var(--rule); border-bottom-color: var(--rule); }
  .essay-colophon .reply-line { color: var(--ink); }
  .essay-colophon .reply-line a {
    color: var(--ink);
    text-decoration-color: var(--accent);
  }
  .essay-colophon .reply-line a:hover {
    color: var(--accent);
    background: var(--accent-soft);
    text-decoration-color: var(--accent);
  }
  .like-btn {
    background: transparent !important;
    border: 1px solid #CFC9BE !important;
    color: var(--ink) !important;
  }
  .like-btn:hover {
    background: var(--paper-soft) !important;
    border-color: var(--ink) !important;
  }
  .like-btn.is-liked {
    background: var(--ink) !important;
    border-color: var(--ink) !important;
    color: #FDFCFB !important;
  }
  .like-btn.is-liked .heart-solid {
    color: #E88468 !important;
  }
  appreciate-button {
    --appreciate-default: #57534E;
    --appreciate-hover: #A63A22;
    --appreciate-clicked: #A63A22;
    --appreciate-full: #A63A22;
  }
  .colophon-share .share-link {
    color: var(--ink);
    text-decoration-color: #CFC9BE;
  }
  .colophon-share .share-link:hover {
    color: var(--accent);
    text-decoration-color: var(--accent);
  }
  .colophon-share .share-dot { color: #CFC9BE; }
  .tag-filter { border-bottom-color: var(--rule); }
  .tag-filter button[aria-pressed="true"] {
    color: var(--ink);
    border-bottom-color: var(--accent);
  }
  .feed-url input {
    background: var(--paper-soft) !important;
    border-color: #CFC9BE !important;
    color: var(--ink) !important;
  }

  /* Crisp Aeon Cards: razor-clean photos, sentence-case bookmark tags, 700 Bold serif titles */
  .w-card .thumb, .article-card .thumb, .case-card .thumb, .r-card .thumb, .card .thumb {
    background-color: var(--paper-soft);
    box-shadow: inset 0 0 0 1px rgba(17, 17, 16, 0.04) !important;
  }
  .w-card .tag, .article-card .tag, .case-card .tag, .r-card .tag, .r-tag, .card .tag {
    display: inline-flex !important;
    align-items: center !important;
    gap: 6px !important;
    font-family: var(--mono) !important;
    font-size: 12px !important;
    font-weight: 400 !important;
    text-transform: none !important;
    letter-spacing: 0.01em !important;
    color: var(--accent) !important;
  }
  .w-card .tag::before, .article-card .tag::before, .case-card .tag::before,
  .r-card .tag::before, .r-tag::before, .card .tag::before {
    content: "";
    display: inline-block;
    width: 10px;
    height: 12px;
    flex-shrink: 0;
    background: currentColor;
    -webkit-mask: url("data:image/svg+xml,%3Csvg%20xmlns=%27http://www.w3.org/2000/svg%27%20viewBox=%270%200%2016%2020%27%20fill=%27none%27%20stroke=%27black%27%20stroke-width=%271.8%27%3E%3Cpath%20d=%27M2%201.75h12v16.5L8%2014l-6%204.25V1.75z%27/%3E%3C/svg%3E") center / contain no-repeat;
    mask: url("data:image/svg+xml,%3Csvg%20xmlns=%27http://www.w3.org/2000/svg%27%20viewBox=%270%200%2016%2020%27%20fill=%27none%27%20stroke=%27black%27%20stroke-width=%271.8%27%3E%3Cpath%20d=%27M2%201.75h12v16.5L8%2014l-6%204.25V1.75z%27/%3E%3C/svg%3E") center / contain no-repeat;
  }
  .eyebrow {
    color: var(--accent);
  }
  .w-card h3, .article-card h2, .case-card h2, .r-card h3, .card h2 {
    font-family: var(--serif) !important;
    font-optical-sizing: auto !important;
    font-weight: 700 !important;
    font-size: 22px !important;
    line-height: 1.18 !important;
    letter-spacing: -0.018em !important;
    color: var(--ink) !important;
  }
  @media (max-width: 760px) {
    .w-card h3 { font-size: 24px !important; }
  }
  .w-card p, .article-card .card-q, .article-card .card-desc, .case-card p, .card p {
    color: #242320 !important;
    line-height: 1.48 !important;
  }
  @media (hover: hover) {
    html .w-card:hover h3, html .r-card:hover h3, html .article-card:hover h2,
    html .case-card:hover h2, html .card:hover h2 {
      color: var(--ink-soft) !important;
    }
  }
  .related, .closing-line, .home-seo, .seo-band {
    border-top-color: var(--ink) !important;
  }
  .seo-strip:hover .seo-go, .all-essays:hover, .home-notes li a:hover span:first-child {
    color: var(--accent);
    text-decoration-color: var(--accent);
  }
  .btn-primary, .to-top, .feed-url button {
    background: var(--ink) !important;
    border-color: var(--ink) !important;
    color: #FDFCFB !important;
  }
  .btn-primary:hover, .feed-url button:hover {
    background: #000000 !important;
    color: #FFFFFF !important;
  }
  .cta-box {
    background: var(--paper-soft) !important;
    border: 1px solid var(--rule) !important;
  }
  .widget-frame {
    background: var(--paper);
    border: 1px solid var(--rule);
    border-radius: 4px;
  }
  .author-box .avatar {
    background: #FAF8F5 !important;
    color: var(--ink) !important;
    border: 1px solid #CFC9BE !important;
    border-radius: 2px !important;
    letter-spacing: -0.02em;
  }
  .author-box .avatar::after {
    content: ".";
    color: var(--accent);
  }
  .author-box .author-link {
    color: var(--ink) !important;
    background: var(--paper-soft) !important;
  }
  .author-box .author-link:hover {
    color: var(--accent) !important;
  }
  footer.sitefoot {
    background: var(--paper-soft) !important;
    color: var(--ink-soft) !important;
    border-top: 1px solid var(--rule) !important;
  }
  .sitefoot .sf-h, .sitefoot .sf-mark, .sitefoot .sf-news-text {
    color: var(--ink) !important;
  }
  .sitefoot .sf-col a { color: var(--ink-soft) !important; }
  .sitefoot .sf-col a:hover { color: var(--ink) !important; text-decoration-color: var(--accent) !important; }
  .sitefoot .sf-end { border-top-color: var(--rule) !important; }
  .sitefoot .sf-form input[type="email"] {
    background: var(--paper) !important;
    border-color: #CFC9BE !important;
    color: var(--ink) !important;
  }
  .sitefoot .sf-form input[type="email"]:focus {
    outline-color: var(--accent) !important;
    border-color: var(--accent) !important;
  }
  .sitefoot .sf-form button {
    background: var(--ink) !important;
    color: #FDFCFB !important;
  }
  .sitefoot .sf-form button:hover { background: #000000 !important; }
  .sitefoot .sf-news-note { color: var(--ink-soft) !important; }
</style>
</head>
<body>

%%NAV%%
<div class="wrap">
  <header class="art-hero%%HERO_CLASS%%">
    <div>
      <span class="eyebrow">%%TAG_LABEL%%</span>
      <h1>%%TITLE%%</h1>
%%SUBTITLE_BLOCK%%      <p class="meta"><span>Widi Ginanjar</span> &middot; <span>%%DATE_DISPLAY%%</span> &middot; <span>%%READ_TIME%%</span>%%LANG_META%%</p>
    </div>
%%COVER_BLOCK%%  </header>
%%COVER_CAPTION_BLOCK%%
  <div class="art-body">
  <aside class="art-side" aria-label="%%SIDE_ARIA%%">
%%SIDE_EXTRA%%  </aside>
  <article>
%%CONTENT%%
  </article>
%%NOTE_BLOCK%%
  <p class="author-line">%%AUTHOR_LINE%%</p>
  <section class="essay-colophon" aria-label="%%COLOPHON_ARIA%%">
    <p class="reply-line">%%REPLY_LINE%%</p>
    <div class="colophon-bar">
      <div class="colophon-like">
%%APPRECIATE_WIDGET%%      </div>
      <div class="colophon-share">
        <span class="share-prefix">%%SHARE_PREFIX%%</span>
        <button type="button" class="share-link copy-url-btn" data-url="%%CANONICAL%%" data-default="%%COPY_LABEL%%" data-copied="%%COPIED_LABEL%%">%%COPY_LABEL%%</button>
        <span class="share-dot" aria-hidden="true">&middot;</span>
        <a class="share-link" href="%%WA_SHARE%%" target="_blank" rel="noopener noreferrer" onclick="gtag('event','essay_end_click',{'action':'share_whatsapp'});">WhatsApp</a>
      </div>
    </div>
  </section>
  </div>
%%RELATED%%</div>

<a class="to-top" href="#" aria-label="%%TOP_ARIA%%">&uarr; %%TOP_LABEL%%</a>
<script>
  (function () {
    var b = document.querySelector('.to-top');
    function check() {
      var nearEnd = window.innerHeight + window.scrollY > document.documentElement.scrollHeight - 220;
      b.classList.toggle('show', window.scrollY > 900 && !nearEnd);
    }
    window.addEventListener('scroll', check, { passive: true });
    b.addEventListener('click', function (e) { e.preventDefault(); window.scrollTo({ top: 0, behavior: 'smooth' }); });
  })();
  /* Side column taller than the screen: let it scroll with the page until its last line
     shows, then keep it in place. Short columns stay at the top as before. */
  (function () {
    var side = document.querySelector('.art-side');
    if (!side) return;
    function place() { side.style.top = Math.min(32, window.innerHeight - side.offsetHeight - 24) + 'px'; }
    place();
    window.addEventListener('resize', place);
    window.addEventListener('load', place);
    if (window.ResizeObserver) new ResizeObserver(place).observe(side);
  })();
  (function () {
    var lb = document.querySelector('.like-btn');
    if (lb) {
      var slug = lb.getAttribute('data-slug') || 'essay';
      var key = 'wg_like_' + slug;
      var txt = lb.querySelector('.like-text');
      function syncLike(on) {
        lb.classList.toggle('is-liked', on);
        lb.setAttribute('aria-pressed', on ? 'true' : 'false');
        if (txt) txt.textContent = lb.getAttribute(on ? 'data-liked' : 'data-default') || '';
      }
      try { if (localStorage.getItem(key) === '1') syncLike(true); } catch (e) {}
      lb.addEventListener('click', function () {
        var next = !lb.classList.contains('is-liked');
        syncLike(next);
        try { if (next) localStorage.setItem(key, '1'); else localStorage.removeItem(key); } catch (e) {}
        if (next && typeof gtag === 'function') gtag('event', 'essay_end_click', { 'action': 'appreciate', 'essay': slug });
      });
    }
    var cb = document.querySelector('.copy-url-btn');
    if (cb) {
      var timer = null;
      cb.addEventListener('click', function () {
        var url = cb.getAttribute('data-url') || window.location.href;
        function done() {
          cb.textContent = '\u2713 ' + (cb.getAttribute('data-copied') || 'Tersalin');
          if (timer) clearTimeout(timer);
          timer = setTimeout(function () { cb.textContent = cb.getAttribute('data-default') || 'Salin tautan'; }, 2200);
          if (typeof gtag === 'function') gtag('event', 'essay_end_click', { 'action': 'copy_link' });
        }
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(url).then(done, done);
        } else {
          var ta = document.createElement('textarea');
          ta.value = url; ta.style.position = 'fixed'; ta.style.opacity = '0';
          document.body.appendChild(ta); ta.select();
          try { document.execCommand('copy'); } catch (e) {}
          document.body.removeChild(ta);
          done();
        }
      });
    }
  })();
</script>

%%FOOTER%%
<script>
  /* hero photo: start blurred, sharpen once loaded (skipped for reduced motion) */
  (function () {
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var imgs = document.querySelectorAll('.feat img, .art-hero .cover');
    if (!imgs.length) return;
    document.documentElement.classList.add('js-blur');
    imgs.forEach(function (i) {
      function done() { i.classList.add('is-loaded'); }
      if (i.complete && i.naturalWidth) done(); else { i.addEventListener('load', done); i.addEventListener('error', done); }
    });
  })();
</script>
</body>
</html>
"""

INDEX_TEMPLATE = HEAD_COMMON + """
<title>Essays | Widi Ginanjar</title>
<meta name="description" content="Esai pribadi, catatan lapangan, dan esai data dari Widi Ginanjar, dalam Bahasa Indonesia, beberapa juga dalam bahasa Inggris.">
<link rel="canonical" href="%%SITE_URL%%/writing/">
<link rel="alternate" type="application/rss+xml" title="Esai Widi Ginanjar" href="/writing/feed.xml">

<meta property="og:type" content="website">
<meta property="og:title" content="Essays | Widi Ginanjar">
<meta property="og:description" content="Esai pribadi, catatan lapangan, dan esai data, dalam Bahasa Indonesia, beberapa juga dalam bahasa Inggris.">
<meta property="og:url" content="%%SITE_URL%%/writing/">
<meta property="og:image" content="%%SITE_URL%%/og-home.jpg?v=3">
<meta property="og:locale" content="id_ID">
<meta property="og:site_name" content="Widi Ginanjar">
<meta name="twitter:card" content="summary_large_image">

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "CollectionPage",
  "name": "Essays | Widi Ginanjar",
  "url": "%%SITE_URL%%/writing/",
  "description": "Esai pribadi, catatan lapangan, dan esai data dari Widi Ginanjar, dalam Bahasa Indonesia, beberapa juga dalam bahasa Inggris.",
  "inLanguage": "id",
  "author": {
    "@type": "Person",
    "@id": "%%SITE_URL%%/#person",
    "name": "Widi Ginanjar",
    "url": "%%SITE_URL%%/"
  }
}
</script>

<style>
""" + CSS_COMMON + """  body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--sans); line-height: 1.6; -webkit-font-smoothing: antialiased; }
  .wrap { max-width: 1200px; margin: 0 auto; padding: 48px clamp(20px, 4.5vw, 48px) 72px; }
  h1 { font-family: var(--serif); font-weight: 600; font-size: clamp(28px, 5vw, 36px); line-height: 1.2; letter-spacing: -0.01em; margin: 0 0 12px; }
  .subhead { font-size: 15px; color: var(--ink-soft); margin: 0 0 36px; max-width: 52ch; }
  .article-list { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; margin-bottom: 36px; }
  .article-list { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  @media (max-width: 1000px) { .article-list { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
  @media (max-width: 640px) { .article-list { grid-template-columns: 1fr; } }
  .article-card {
    background: var(--paper); border: 1px solid var(--rule); border-radius: 10px;
    display: flex; flex-direction: column; overflow: hidden; color: inherit; text-decoration: none;
    transition: border-color 0.15s ease;
  }
  .article-card:hover { border-color: var(--accent); text-decoration: none; }
  .article-card .thumb { display: block; background-size: cover; background-position: center; aspect-ratio: 1200 / 630; background-color: var(--accent-soft); }
  .article-card .thumb.empty { display: flex; align-items: center; justify-content: center; color: var(--accent); font-size: 22px; }
  .article-card .card-body { display: flex; flex-direction: column; flex: 1; padding: 18px 20px 20px; min-width: 0; }
  .article-card .card-meta { margin-top: auto !important; padding-top: 14px; }
  .article-card-top { display: flex; align-items: center; justify-content: space-between; }
  .article-card .tag { font-family: var(--mono); font-size: 10.5px; color: var(--accent); text-transform: none; letter-spacing: 0.02em; }
  .article-card .go-arrow { font-family: var(--mono); font-size: 15px; color: var(--ink-soft); transition: color 0.15s ease, transform 0.15s ease; }
  .article-card:hover .go-arrow { color: var(--accent); transform: translateX(2px); }
  .article-card h2 { font-family: var(--serif); font-size: 18px; font-weight: 600; margin: 8px 0 6px; color: var(--ink); }
  .article-card p { font-size: 13.5px; color: var(--ink-soft); margin: 0; }
  .article-card .card-q { font-family: var(--serif); font-size: 16px; line-height: 1.45; color: var(--ink); margin: 2px 0 8px; }
  .article-card .card-q + .card-desc { display: none; }
  .article-card .card-meta { font-family: var(--mono); font-size: 11px; color: var(--ink-soft); margin-top: 10px; opacity: 0.8; }
  @media (prefers-reduced-motion: reduce) { .article-card { transition: none !important; } }

  @media (max-width: 640px) {
    .wrap { padding: 40px 20px 60px; }
    h1 { font-size: clamp(24px, 7vw, 30px); }
    .subhead { font-size: 13px; margin-bottom: 28px; }
    .article-card .card-body { padding: 16px 18px; }
    .article-card h2 { font-size: 16px; }
    .article-card p { font-size: 12.5px; }
    .article-card .card-meta { font-size: 10px; }
  }

  /* Type scale: body 17/16, lede 17/15.5, card title 20/18, card text 15.5/15, small 14, labels 12 */
  h1 { font-size: 36px; }
  .subhead { font-size: 17px; }
  .feed-follow { margin: -8px 0 28px; font-size: 14.5px; color: var(--ink-soft); }
  .feed-follow summary { display: inline-block; cursor: pointer; color: var(--accent); font-weight: 600; list-style: none; }
  .feed-follow summary::-webkit-details-marker { display: none; }
  .feed-follow summary:hover { text-decoration: underline; }
  .feed-follow p { margin: 8px 0 6px; }
  .feed-url { display: flex; gap: 8px; max-width: 520px; }
  .feed-url input { flex: 1; min-width: 0; font-family: var(--mono); font-size: 13px; color: var(--ink); background: var(--paper, #FFFFFF); border: 1px solid var(--rule); border-radius: 6px; padding: 7px 10px; }
  .feed-url button { font: inherit; font-size: 13.5px; font-weight: 600; color: #FFFFFF; background: var(--accent); border: 0; border-radius: 6px; padding: 0 14px; cursor: pointer; }
  .article-card h2 { font-size: 20px; }
  .article-card .card-desc { font-size: 15.5px; }
  .article-card .card-meta, .article-card .tag { font-size: 12px; }
  @media (max-width: 600px) {
    h1 { font-size: 28px; }
    .subhead { font-size: 15.5px; }
    .article-card h2 { font-size: 18px; }
    .article-card .card-desc { font-size: 15px; }
    .article-card .card-meta, .article-card .tag { font-size: 11.5px; }
  }
  /* Research in nav (Dec 2026): short SEO label on small phones so four links fit on one line */
  .nav-long { display: inline; }
  /* Essay list, editorial style (Dec 2026): no card boxes, labels in small caps, larger serif titles */
  .article-list { gap: 48px 32px; }
  .article-card { background: none; border: 0; border-radius: 0; }
  .article-card:hover h2 { color: var(--accent); }
  .article-card .thumb { border-radius: 0; }
  .article-card .card-body { padding: 16px 0 0; }
  .article-card .tag { text-transform: uppercase; letter-spacing: 0.1em; font-size: 11.5px; color: var(--ink-soft); }
  .article-card .go-arrow { display: none; }
  .article-card h2 { font-size: 21px; line-height: 1.2; margin: 9px 0 7px; }
  .article-card .card-q { font-family: var(--sans); font-size: 16px; color: var(--ink-soft); }
  @media (max-width: 600px) { .article-card h2 { font-size: 21px; } }
  @media (max-width: 480px) { .nav-long { display: none; } }
  /* Tag filter (Dec 2026): shown only when JS runs; without JS every essay stays visible */
  .tag-filter { display: flex; flex-wrap: wrap; gap: 4px 28px; margin: 0 0 32px; border-bottom: 1px solid var(--rule); }
  .tag-filter button { font-family: var(--sans); font-size: 15px; font-weight: 500; color: var(--ink-soft); background: transparent; border: 0; border-bottom: 2px solid transparent; border-radius: 0; padding: 10px 0 12px; margin-bottom: -1px; min-height: 44px; cursor: pointer; }
  .tag-filter button:hover { color: var(--ink); }
  .tag-filter button[aria-pressed="true"] { color: var(--ink); border-bottom-color: var(--ink); }
  @media (max-width: 480px) { .tag-filter { gap: 4px 16px; flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; } .tag-filter button { font-size: 14px; white-space: nowrap; } }
  @media (max-width: 374px) { .tag-filter { gap: 4px 12px; } .tag-filter button { font-size: 13px; } }
  .tag-filter button:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
  .tag-filter .count { opacity: 0.75; }
  .tag-filter[hidden], .article-card[hidden] { display: none; }
  /* Site-wide consistency (Dec 2026): labels in small caps without a box, card titles at
     one size, the same as the essay, research and notes lists. */
  .eyebrow { text-transform: uppercase; letter-spacing: 0.12em; background: none; padding: 0; border-radius: 0; font-size: 12px; }
  .article-card .tag, .case-card .tag, .w-card .tag { font-size: 12px; }
  .article-card h2, .case-card h2, .w-card:not(:first-child) .w-body h3 { font-size: 21px; line-height: 1.2; }
  @media (max-width: 600px) { .article-card h2, .case-card h2, .w-card:not(:first-child) .w-body h3 { font-size: 21px; } }
  /* Article header, editorial finish: serif standfirst, tighter photo-to-title spacing on phones, a hairline before the text. */
  .art-hero .subtitle, .art-hero:not(.no-cover) .subtitle { font-family: var(--serif); font-style: italic; }
  @media (max-width: 760px) {
    .art-hero:not(.no-cover) { gap: 0; }
    .art-hero:not(.no-cover) > div { margin: 0 clamp(20px, 4.5vw, 48px); padding: 24px 0 24px; border-bottom: 1px solid var(--rule); }
    .art-hero .subtitle, .art-hero:not(.no-cover) .subtitle { font-size: 19px; line-height: 1.4; color: var(--ink-soft); margin: 12px 0 16px; }
    .art-hero .meta, .art-hero:not(.no-cover) .meta { font-size: 13.5px; }
    .art-body { padding-top: 28px; }
  }
  /* Phone type scale, one step smaller: Plex Serif runs wide, so 15px reads like 16px elsewhere. */
  @media (max-width: 600px) {
    article p, article li { font-size: 15px; line-height: 1.65; }
    .art-hero h1, .art-hero:not(.no-cover) h1 { font-size: 26px; line-height: 1.18; }
    .art-hero .subtitle, .art-hero:not(.no-cover) .subtitle { font-size: 17px; line-height: 1.4; }
    .art-hero .meta, .art-hero:not(.no-cover) .meta { font-size: 13px; }
    article h2 { font-size: 20px; }
    article h3 { font-size: 17px; }
    .side-en, .art-side p { font-size: 14.5px; }
  }
  /* Header modelled on Aeon's phone layout: photo, a quiet mono label in sentence case, a strong serif title,
     a plain sans standfirst and a grey byline, with space instead of rules. */
  .art-hero .subtitle, .art-hero:not(.no-cover) .subtitle { font-family: var(--sans); font-style: normal; }
  @media (max-width: 760px) {
    .art-hero .eyebrow, .art-hero:not(.no-cover) .eyebrow { font-family: var(--mono); font-size: 14px; letter-spacing: 0.06em; text-transform: none; color: var(--ink); opacity: 1; margin-bottom: 14px; }
    .art-hero .eyebrow::first-letter { text-transform: uppercase; }
    .art-hero h1, .art-hero:not(.no-cover) h1 { font-size: 28px; line-height: 1.15; font-weight: 600; }
    .art-hero .subtitle, .art-hero:not(.no-cover) .subtitle { font-size: 17px; line-height: 1.5; color: var(--ink); margin: 16px 0 18px; }
    .art-hero .meta, .art-hero:not(.no-cover) .meta { font-family: var(--sans); font-size: 15px; color: var(--ink-soft); }
    .art-hero:not(.no-cover) > div { padding: 30px 0 36px; border-bottom: 0; }
    .art-hero:not(.no-cover) .cover { aspect-ratio: 16 / 9; }
    .art-body { padding-top: 8px; }
  }
  /* Articles: the nav stays at the top while reading, like Aeon, and the label gets a small tag icon. */
  .navwrap { position: sticky; top: 0; z-index: 50; background: var(--bg); box-shadow: 0 0 0 100vmax var(--bg); clip-path: inset(0 -100vmax); }
  html { scroll-padding-top: 88px; }
  .art-hero .eyebrow::before { content: ""; display: inline-block; width: 1em; height: 1em; margin-right: 0.5em; vertical-align: -0.15em; background: currentColor; -webkit-mask: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%220%200%2024%2024%22%20fill%3D%22none%22%20stroke%3D%22black%22%20stroke-width%3D%222%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%3E%3Cpath%20d%3D%22M12.586%202.586A2%202%200%200%200%2011.172%202H4a2%202%200%200%200-2%202v7.172a2%202%200%200%200%20.586%201.414l8.704%208.704a2.426%202.426%200%200%200%203.42%200l6.58-6.58a2.426%202.426%200%200%200%200-3.42z%22/%3E%3Ccircle%20cx%3D%227.5%22%20cy%3D%227.5%22%20r%3D%221.5%22/%3E%3C/svg%3E") center / contain no-repeat; mask: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%220%200%2024%2024%22%20fill%3D%22none%22%20stroke%3D%22black%22%20stroke-width%3D%222%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%3E%3Cpath%20d%3D%22M12.586%202.586A2%202%200%200%200%2011.172%202H4a2%202%200%200%200-2%202v7.172a2%202%200%200%200%20.586%201.414l8.704%208.704a2.426%202.426%200%200%200%203.42%200l6.58-6.58a2.426%202.426%200%200%200%200-3.42z%22/%3E%3Ccircle%20cx%3D%227.5%22%20cy%3D%227.5%22%20r%3D%221.5%22/%3E%3C/svg%3E") center / contain no-repeat; }
  /* Pull quote (":::" line in the Markdown): a sentence from the essay repeated large in green serif, like Aeon. */
  article p.pull { font-family: var(--serif); font-weight: 400; font-size: 30px; line-height: 1.25; color: var(--accent); margin: 1.4em 0 1.2em; padding: 0; letter-spacing: -0.005em; }
  @media (max-width: 600px) { article p.pull { font-size: 25px; line-height: 1.28; } }
  /* Nav, editorial finish (Dec 2026): menu labels in spaced capitals, like the small labels
     elsewhere on the site, and no rule under the nav. */
  nav.top { border-bottom: 0; }
  nav.top .nav-links a { font-family: var(--mono); font-size: 13px; font-weight: 500; letter-spacing: 0.12em; text-transform: uppercase; }
  @media (max-width: 420px) { nav.top .nav-links { gap: 12px !important; } nav.top .nav-links a { font-size: 11px !important; letter-spacing: 0.06em; } }

  /* rebrand Dec 2026: wg mark, black and white nav, social icons (see BRAND_GUIDE.md section 2) */
  nav.top { display: flex !important; align-items: center !important; justify-content: space-between; flex-wrap: nowrap !important; gap: 16px; }
  nav.top .nav-home, nav.top .nav-h1 a { display: inline-flex !important; align-items: center; gap: 10px; font-family: var(--serif) !important; font-weight: 600 !important; font-size: 19px !important; line-height: 1 !important; color: var(--ink); text-decoration: none; white-space: nowrap; }
  nav.top .nav-h1 { margin: 0; font-size: inherit; line-height: 1; }
  nav.top .wg { display: inline-flex; align-items: center; justify-content: center; width: 28px; height: 28px; flex-shrink: 0; background: #111111; color: #FFFFFF; border-radius: 5px; font-family: var(--serif); font-weight: 600; font-size: 16px; line-height: 1; letter-spacing: -0.01em; padding-bottom: 2px; box-sizing: border-box; }
  nav.top .nav-links { display: flex; align-items: center; margin-left: auto; }
  nav.top .nav-links a { line-height: 1; padding-bottom: 0 !important; }
  nav.top .nav-social { display: flex; align-items: center; gap: 16px; padding-left: 24px; margin-left: 4px; border-left: 1px solid #E4E4E4; height: 18px; }
  nav.top .nav-social a { display: flex; color: #111111; }
  nav.top .nav-social a:hover { opacity: 0.6; }
  @media (max-width: 1000px) { nav.top .nav-social { display: none; } }
  @media (max-width: 420px) { nav.top .nav-home, nav.top .nav-h1 a { font-size: 15px !important; gap: 8px; } nav.top .wg { width: 24px; height: 24px; font-size: 14px; } }
  @media (max-width: 420px) { nav.top .nav-links { flex-wrap: nowrap !important; gap: 10px !important; } nav.top .nav-links a { letter-spacing: 0.03em !important; white-space: nowrap; } }
  @media (max-width: 374px) { nav.top .nav-home .wg + *, nav.top .nav-name { display: none; } }
  /* bigger nav on computers (Dec 2026): the nav no longer looks lost over full-width photos */
  @media (min-width: 1001px) {
    nav.top { padding-top: 18px !important; padding-bottom: 18px !important; }
    nav.top .nav-home, nav.top .nav-h1 a { font-size: 19px !important; gap: 10px !important; }
    nav.top .wg { width: 28px; height: 28px; font-size: 16px; border-radius: 5px; }
    nav.top .nav-links { gap: 24px !important; }
    nav.top .nav-links a { font-size: 12.5px !important; letter-spacing: 0.11em !important; }
    nav.top .nav-social { gap: 16px; padding-left: 22px; height: 18px; }
    nav.top .nav-social svg { width: 17px; height: 17px; }
  }
  /* type system (Dec 2026, BRAND_GUIDE.md section 3): article text in Newsreader like Aeon, side notes and short text in Inter */
  article > p:not(.pull), article > ul > li, article > ol > li, article > blockquote p, main.content > p, main.content > ul > li, main.content > ol > li, main.content > .intro > p { font-family: var(--serif); font-weight: 400; font-size: 17.5px; line-height: 1.72; color: #111111; }
  article > h2, main.content > h2 { font-family: var(--serif); font-weight: 600; font-size: 24px; line-height: 1.25; letter-spacing: -0.005em; }
  article > h3, main.content > h3 { font-family: var(--serif); font-weight: 600; font-size: 20px; line-height: 1.3; }
  article strong, main.content strong { font-weight: 600; }
  article p:has(> img) em { font-family: var(--sans); }
  /* footer (Dec 2026): light grey with link columns, like Aeon */
  footer.sitefoot { display: block; padding: 0; margin: 0; border: 0; max-width: none; width: auto; background: #F4F4F4; color: #5C5C5C; font-family: var(--sans); font-size: 14px; line-height: 1.6; text-align: left; }
  .sitefoot-in { max-width: 1200px; margin: 0 auto; padding: 48px clamp(20px, 4.5vw, 48px) 32px; display: grid; grid-template-columns: repeat(3, minmax(0, 200px)); gap: 28px 32px; }
  .sitefoot .sf-col { display: flex; flex-direction: column; align-items: flex-start; }
  .sitefoot .sf-h { font-family: var(--mono); font-size: 11.5px; letter-spacing: 0.14em; text-transform: uppercase; color: #111111; margin: 0 0 12px; }
  .sitefoot .sf-col a { color: #5C5C5C; text-decoration: none; padding: 3px 0; }
  .sitefoot .sf-col a:hover { color: #111111; text-decoration: underline; text-underline-offset: 3px; }
  .sitefoot .sf-end { grid-column: 1 / -1; display: flex; justify-content: space-between; align-items: center; gap: 16px; border-top: 1px solid #E4E4E4; padding-top: 20px; margin-top: 8px; }
  .sitefoot .sf-mark { display: inline-flex; align-items: center; gap: 10px; font-family: var(--serif); font-weight: 600; font-size: 17px; color: #111111; text-decoration: none; }
  .sitefoot .wg { display: inline-flex; align-items: center; justify-content: center; width: 26px; height: 26px; background: #111111; color: #FFFFFF; border-radius: 5px; font-family: var(--serif); font-weight: 600; font-size: 15px; line-height: 1; padding-bottom: 2px; box-sizing: border-box; }
  @media (max-width: 600px) { .sitefoot-in { grid-template-columns: 1fr 1fr; padding-top: 40px; } }
  /* newsletter sign-up in the footer (Buttondown, username widiginanjar), like Aeon */
  .sitefoot-in { grid-template-columns: repeat(3, minmax(0, 180px)) minmax(260px, 1fr) !important; }
  .sitefoot .sf-news { max-width: 380px; justify-self: end; width: 100%; }
  .sitefoot .sf-news-text { font-family: var(--serif); font-size: 18px; line-height: 1.35; color: #111111; margin: 0 0 14px; }
  .sitefoot .sf-label { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
  .sitefoot .sf-form { display: flex; gap: 8px; }
  .sitefoot .sf-form input[type="email"] { flex: 1; min-width: 0; font: inherit; font-size: 15px; padding: 11px 12px; border: 1px solid #BDBDBD; border-radius: 0; background: #FFFFFF; color: #111111; }
  .sitefoot .sf-form input[type="email"]:focus { outline: 2px solid #111111; outline-offset: 1px; border-color: #111111; }
  .sitefoot .sf-form button { font-family: var(--sans); font-size: 15px; font-weight: 500; padding: 11px 16px; border: 0; border-radius: 0; background: #111111; color: #FFFFFF; cursor: pointer; white-space: nowrap; }
  .sitefoot .sf-form button:hover { background: #000000; }
  .sitefoot .sf-news-note { font-size: 12.5px; color: #6B6B6B; margin: 10px 0 0; }
  @media (max-width: 900px) { .sitefoot-in { grid-template-columns: repeat(3, minmax(0, 1fr)) !important; } .sitefoot .sf-news { grid-column: 1 / -1; justify-self: start; max-width: 460px; } }
  @media (max-width: 600px) { .sitefoot-in { grid-template-columns: 1fr 1fr !important; } }
  /* nav over the hero photo (Dec 2026, like Aeon): white nav on full-width hero photos, computer only */
  @media (min-width: 761px) {
    body:has(.art-hero:not(.no-cover)) .navwrap, body:has(.feat) .wrap.topbar { position: absolute !important; top: 0; left: 0; right: 0; background: transparent !important; box-shadow: none !important; clip-path: none !important; z-index: 60; }
    body:has(.art-hero:not(.no-cover)) nav.top, body:has(.feat) nav.top { background: transparent !important; box-shadow: none !important; }
    body:has(.art-hero:not(.no-cover)) nav.top a, body:has(.feat) nav.top a { color: #FFFFFF !important; }
    body:has(.art-hero:not(.no-cover)) nav.top .wg, body:has(.feat) nav.top .wg { background: #FFFFFF; color: #111111; }
    body:has(.art-hero:not(.no-cover)) nav.top .nav-social, body:has(.feat) nav.top .nav-social { border-left-color: rgba(255, 255, 255, 0.45); }
    body:has(.art-hero:not(.no-cover)) nav.top .nav-links a[aria-current] { border-bottom-color: #FFFFFF !important; }
    .art-hero:not(.no-cover)::before, .feat::before { content: ""; position: absolute; left: 0; right: 0; top: 0; height: 180px; background: linear-gradient(rgba(0, 0, 0, 0.5), rgba(0, 0, 0, 0)); z-index: 2; pointer-events: none; }
    .art-hero:not(.no-cover) { min-height: min(66vh, 580px) !important; }
    .art-hero:not(.no-cover) h1 { font-size: clamp(34px, 3.5vw, 46px) !important; line-height: 1.1 !important; }
    .feat { height: min(60vh, 540px); }
  }
  /* Aeon touches (Dec 2026): covers turn black and white on hover, hero photos sharpen from a blur on load */
  @media (hover: hover) {
    .w-card .thumb, .article-card .thumb, .case-card .thumb, .card .thumb, .r-card .thumb { transition: filter 0.35s ease; }
    html .w-card:hover .thumb, html .article-card:hover .thumb, html .case-card:hover .thumb, html .card:hover .thumb, html .r-card:hover .thumb { filter: grayscale(1) contrast(1.08); }
    html .w-card:hover h3, html .r-card:hover h3, html .article-card:hover h2, html .case-card:hover h2, html .card:hover h2 { color: #6B6B6B; text-decoration: none; }
  }
  .feat img, .art-hero .cover { transition: filter 0.9s ease, transform 0.9s ease; }
  .js-blur .feat img:not(.is-loaded), .js-blur .art-hero .cover:not(.is-loaded) { filter: blur(24px); transform: scale(1.04); }
  .js-blur .art-hero:not(.no-cover) .cover:not(.is-loaded) { filter: blur(24px) brightness(0.5) saturate(0.9); }
  @media (max-width: 600px) {
    article > p:not(.pull), article > ul > li, article > ol > li, main.content > p, main.content > ul > li, main.content > ol > li, main.content > .intro > p { font-size: 17px; line-height: 1.65; }
    article > h2, main.content > h2 { font-size: 21px; }
    article > h3, main.content > h3 { font-size: 18px; }
  }

  /* Editorial Field Notebook v2 Crisp Edition (Dec 2026, BRAND_GUIDE.md):
     Crisp Gallery Ivory #FDFCFB, Soft Warm Paper #F5F2EC, Deep Ink #111110,
     5% Editorial Terracotta #A63A22, open wg. colophon, full-width crystal-clear
     heroes, and Newsreader Display Optical Size (opsz 6..72). */
  :root {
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
  }
  html, body {
    background: var(--bg);
    color: var(--ink);
    font-optical-sizing: auto;
    text-rendering: optimizeLegibility;
  }
  a { color: var(--ink); }
  .topbar, .navwrap { background: var(--bg); box-shadow: 0 0 0 100vmax var(--bg); }
  .band-cta, .band-hero { background: var(--bg) !important; }
  nav.top .nav-home, nav.top .nav-h1 a, .sitefoot .sf-mark {
    align-items: baseline !important;
  }
  nav.top .nav-links a:hover, nav.top .nav-home:hover, nav.top .nav-h1 a:hover { color: var(--ink); }
  nav.top .nav-links a:hover, nav.top .nav-links a[aria-current] { color: var(--ink); border-bottom-color: var(--accent); }
  nav.top .nav-social { border-left-color: var(--rule); }
  nav.top .nav-social a { color: var(--ink); }
  nav.top .wg, .sitefoot .wg {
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
  }
  nav.top .wg::after, .sitefoot .wg::after {
    content: ".";
    color: var(--accent);
  }
  .sitefoot .wg { font-size: 19px !important; }
  @media (min-width: 1001px) {
    nav.top .wg { font-size: 21px !important; width: auto !important; height: auto !important; border-radius: 0 !important; }
  }
  @media (max-width: 420px) {
    nav.top .wg { font-size: 17px !important; width: auto !important; height: auto !important; }
  }

  /* Full-width crystal-clear heroes: 100% natural color clarity (zero grey fog),
     localized top/bottom scrims only behind white text */
  .feat img, .art-hero:not(.no-cover) .cover, .svc-hero img {
    filter: contrast(1.04) saturate(1.04) !important;
  }
  .js-blur .feat img:not(.is-loaded),
  .js-blur .art-hero .cover:not(.is-loaded),
  .js-blur .art-hero:not(.no-cover) .cover:not(.is-loaded) {
    filter: blur(20px) contrast(1.04) saturate(1.04) !important;
    transform: scale(1.03);
  }
  .feat::after {
    background: radial-gradient(ellipse 80% 55% at 50% 78%, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 100%),
                linear-gradient(to top, rgba(0,0,0,0.68) 0%, rgba(0,0,0,0.26) 44%, rgba(0,0,0,0) 74%) !important;
  }
  .feat-in {
    z-index: 3 !important;
  }
  .feat h2 {
    font-family: var(--serif) !important;
    font-optical-sizing: auto !important;
    font-weight: 700 !important;
    font-size: clamp(30px, 3.3vw, 44px) !important;
    line-height: 1.08 !important;
    letter-spacing: -0.02em !important;
    text-shadow: 0 2px 18px rgba(0,0,0,0.42) !important;
  }
  .feat-q {
    color: #FFFFFF !important;
    opacity: 0.98 !important;
    text-shadow: 0 1px 12px rgba(0,0,0,0.45) !important;
  }
  @media (min-width: 761px) {
    body:has(.art-hero:not(.no-cover)) .navwrap, body:has(.feat) .wrap.topbar {
      background: transparent !important;
      box-shadow: none !important;
    }
    body:has(.art-hero:not(.no-cover)) nav.top .wg, body:has(.feat) nav.top .wg {
      background: transparent !important;
      color: #FFFFFF !important;
    }
    body:has(.art-hero:not(.no-cover)) nav.top .wg::after, body:has(.feat) nav.top .wg::after {
      color: #E88468 !important;
    }
    .art-hero:not(.no-cover)::before, .feat::before {
      height: 140px !important;
      background: linear-gradient(to bottom, rgba(0,0,0,0.52) 0%, rgba(0,0,0,0.16) 58%, rgba(0,0,0,0) 100%) !important;
      z-index: 2 !important;
    }
    .art-hero:not(.no-cover)::after {
      content: "";
      position: absolute;
      inset: 0;
      background: radial-gradient(ellipse 80% 55% at 50% 78%, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 100%),
                  linear-gradient(to top, rgba(0,0,0,0.68) 0%, rgba(0,0,0,0.26) 45%, rgba(0,0,0,0) 76%) !important;
      z-index: 1;
      pointer-events: none;
    }
    .art-hero:not(.no-cover) > div {
      z-index: 3 !important;
      text-shadow: 0 2px 18px rgba(0,0,0,0.42) !important;
    }
    .art-hero:not(.no-cover) h1 {
      font-family: var(--serif) !important;
      font-optical-sizing: auto !important;
      font-weight: 700 !important;
      letter-spacing: -0.02em !important;
    }
    .art-hero:not(.no-cover) .eyebrow {
      color: #FFFFFF !important;
    }
  }
  @media (max-width: 760px) {
    .art-hero:not(.no-cover)::before, .art-hero:not(.no-cover)::after {
      content: none !important;
      display: none !important;
    }
    .art-hero .eyebrow, .art-hero:not(.no-cover) .eyebrow {
      color: var(--accent) !important;
    }
    .art-hero h1, .art-hero:not(.no-cover) h1 {
      font-weight: 700 !important;
      letter-spacing: -0.018em !important;
    }
  }

  /* Prose, drop caps, pull quotes & links: crisp #111110 ink + 5% terracotta rule/underline */
  article > p:not(.pull), article > ul > li, article > ol > li, article > blockquote p,
  main.content > p, main.content > ul > li, main.content > ol > li, main.content > .intro > p,
  article p, article li {
    color: var(--ink);
    font-optical-sizing: auto;
  }
  article > h2, main.content > h2, article > h3, main.content > h3, h1 {
    font-optical-sizing: auto;
  }
  article a, main.content a, .about-text a, .side-bio a, .author-line a {
    color: var(--ink);
    text-decoration: underline;
    text-decoration-color: var(--accent);
    text-decoration-thickness: 1.5px;
    text-underline-offset: 3px;
    background: none;
  }
  article a:hover, main.content a:hover, .about-text a:hover, .side-bio a:hover, .author-line a:hover {
    color: var(--accent);
    background: var(--accent-soft);
    text-decoration-thickness: 2px;
  }
  article > p:first-child:not(:has(> strong:only-child))::first-letter {
    color: var(--ink) !important;
    font-weight: 700 !important;
  }
  article p.pull {
    color: var(--ink) !important;
    border-left: 2.5px solid var(--accent);
    padding-left: 20px !important;
  }
  article blockquote, blockquote {
    border-left: 2px solid var(--accent) !important;
    color: var(--ink-soft);
  }

  /* Essay colophon, appreciate button & tag filters */
  .essay-colophon { border-top-color: var(--rule); border-bottom-color: var(--rule); }
  .essay-colophon .reply-line { color: var(--ink); }
  .essay-colophon .reply-line a {
    color: var(--ink);
    text-decoration-color: var(--accent);
  }
  .essay-colophon .reply-line a:hover {
    color: var(--accent);
    background: var(--accent-soft);
    text-decoration-color: var(--accent);
  }
  .like-btn {
    background: transparent !important;
    border: 1px solid #CFC9BE !important;
    color: var(--ink) !important;
  }
  .like-btn:hover {
    background: var(--paper-soft) !important;
    border-color: var(--ink) !important;
  }
  .like-btn.is-liked {
    background: var(--ink) !important;
    border-color: var(--ink) !important;
    color: #FDFCFB !important;
  }
  .like-btn.is-liked .heart-solid {
    color: #E88468 !important;
  }
  appreciate-button {
    --appreciate-default: #57534E;
    --appreciate-hover: #A63A22;
    --appreciate-clicked: #A63A22;
    --appreciate-full: #A63A22;
  }
  .colophon-share .share-link {
    color: var(--ink);
    text-decoration-color: #CFC9BE;
  }
  .colophon-share .share-link:hover {
    color: var(--accent);
    text-decoration-color: var(--accent);
  }
  .colophon-share .share-dot { color: #CFC9BE; }
  .tag-filter { border-bottom-color: var(--rule); }
  .tag-filter button[aria-pressed="true"] {
    color: var(--ink);
    border-bottom-color: var(--accent);
  }
  .feed-url input {
    background: var(--paper-soft) !important;
    border-color: #CFC9BE !important;
    color: var(--ink) !important;
  }

  /* Crisp Aeon Cards: razor-clean photos, sentence-case bookmark tags, 700 Bold serif titles */
  .w-card .thumb, .article-card .thumb, .case-card .thumb, .r-card .thumb, .card .thumb {
    background-color: var(--paper-soft);
    box-shadow: inset 0 0 0 1px rgba(17, 17, 16, 0.04) !important;
  }
  .w-card .tag, .article-card .tag, .case-card .tag, .r-card .tag, .r-tag, .card .tag {
    display: inline-flex !important;
    align-items: center !important;
    gap: 6px !important;
    font-family: var(--mono) !important;
    font-size: 12px !important;
    font-weight: 400 !important;
    text-transform: none !important;
    letter-spacing: 0.01em !important;
    color: var(--accent) !important;
  }
  .w-card .tag::before, .article-card .tag::before, .case-card .tag::before,
  .r-card .tag::before, .r-tag::before, .card .tag::before {
    content: "";
    display: inline-block;
    width: 10px;
    height: 12px;
    flex-shrink: 0;
    background: currentColor;
    -webkit-mask: url("data:image/svg+xml,%3Csvg%20xmlns=%27http://www.w3.org/2000/svg%27%20viewBox=%270%200%2016%2020%27%20fill=%27none%27%20stroke=%27black%27%20stroke-width=%271.8%27%3E%3Cpath%20d=%27M2%201.75h12v16.5L8%2014l-6%204.25V1.75z%27/%3E%3C/svg%3E") center / contain no-repeat;
    mask: url("data:image/svg+xml,%3Csvg%20xmlns=%27http://www.w3.org/2000/svg%27%20viewBox=%270%200%2016%2020%27%20fill=%27none%27%20stroke=%27black%27%20stroke-width=%271.8%27%3E%3Cpath%20d=%27M2%201.75h12v16.5L8%2014l-6%204.25V1.75z%27/%3E%3C/svg%3E") center / contain no-repeat;
  }
  .eyebrow {
    color: var(--accent);
  }
  .w-card h3, .article-card h2, .case-card h2, .r-card h3, .card h2 {
    font-family: var(--serif) !important;
    font-optical-sizing: auto !important;
    font-weight: 700 !important;
    font-size: 22px !important;
    line-height: 1.18 !important;
    letter-spacing: -0.018em !important;
    color: var(--ink) !important;
  }
  @media (max-width: 760px) {
    .w-card h3 { font-size: 24px !important; }
  }
  .w-card p, .article-card .card-q, .article-card .card-desc, .case-card p, .card p {
    color: #242320 !important;
    line-height: 1.48 !important;
  }
  @media (hover: hover) {
    html .w-card:hover h3, html .r-card:hover h3, html .article-card:hover h2,
    html .case-card:hover h2, html .card:hover h2 {
      color: var(--ink-soft) !important;
    }
  }
  .related, .closing-line, .home-seo, .seo-band {
    border-top-color: var(--ink) !important;
  }
  .seo-strip:hover .seo-go, .all-essays:hover, .home-notes li a:hover span:first-child {
    color: var(--accent);
    text-decoration-color: var(--accent);
  }
  .btn-primary, .to-top, .feed-url button {
    background: var(--ink) !important;
    border-color: var(--ink) !important;
    color: #FDFCFB !important;
  }
  .btn-primary:hover, .feed-url button:hover {
    background: #000000 !important;
    color: #FFFFFF !important;
  }
  .cta-box {
    background: var(--paper-soft) !important;
    border: 1px solid var(--rule) !important;
  }
  .widget-frame {
    background: var(--paper);
    border: 1px solid var(--rule);
    border-radius: 4px;
  }
  .author-box .avatar {
    background: #FAF8F5 !important;
    color: var(--ink) !important;
    border: 1px solid #CFC9BE !important;
    border-radius: 2px !important;
    letter-spacing: -0.02em;
  }
  .author-box .avatar::after {
    content: ".";
    color: var(--accent);
  }
  .author-box .author-link {
    color: var(--ink) !important;
    background: var(--paper-soft) !important;
  }
  .author-box .author-link:hover {
    color: var(--accent) !important;
  }
  footer.sitefoot {
    background: var(--paper-soft) !important;
    color: var(--ink-soft) !important;
    border-top: 1px solid var(--rule) !important;
  }
  .sitefoot .sf-h, .sitefoot .sf-mark, .sitefoot .sf-news-text {
    color: var(--ink) !important;
  }
  .sitefoot .sf-col a { color: var(--ink-soft) !important; }
  .sitefoot .sf-col a:hover { color: var(--ink) !important; text-decoration-color: var(--accent) !important; }
  .sitefoot .sf-end { border-top-color: var(--rule) !important; }
  .sitefoot .sf-form input[type="email"] {
    background: var(--paper) !important;
    border-color: #CFC9BE !important;
    color: var(--ink) !important;
  }
  .sitefoot .sf-form input[type="email"]:focus {
    outline-color: var(--accent) !important;
    border-color: var(--accent) !important;
  }
  .sitefoot .sf-form button {
    background: var(--ink) !important;
    color: #FDFCFB !important;
  }
  .sitefoot .sf-form button:hover { background: #000000 !important; }
  .sitefoot .sf-news-note { color: var(--ink-soft) !important; }
</style>
</head>
<body>

%%NAV%%
<div class="wrap">
  <h1>Essays</h1>
  <p class="subhead">Personal essays, field notes and data essays about people and communities, written in Bahasa Indonesia, a few also in English.</p>
  <details class="feed-follow">
    <summary>Follow by RSS</summary>
    <p>Paste this address into a feed reader such as Feedly, Inoreader or NetNewsWire.</p>
    <div class="feed-url"><input type="text" readonly value="https://widiginanjar.com/writing/feed.xml" aria-label="RSS"><button type="button" onclick="var i=this.previousElementSibling;i.select();if(navigator.clipboard)navigator.clipboard.writeText(i.value);this.textContent='Copied';">Copy</button></div>
  </details>

%%FILTER%%
  <div class="article-list">
%%CARDS%%
  </div>
</div>
<script>
(function () {
  var bar = document.querySelector('.tag-filter');
  if (!bar) return;
  var cards = document.querySelectorAll('.article-list .article-card');
  var buttons = bar.querySelectorAll('button');
  function show(tag, push) {
    var found = false;
    buttons.forEach(function (b) { var on = b.dataset.tag === tag; b.setAttribute('aria-pressed', on); if (on) found = true; });
    if (!found) { tag = 'semua'; buttons[0].setAttribute('aria-pressed', 'true'); }
    cards.forEach(function (c) { c.hidden = tag !== 'semua' && c.dataset.tag !== tag; });
    if (push && history.replaceState) history.replaceState(null, '', tag === 'semua' ? location.pathname : '#' + tag);
  }
  buttons.forEach(function (b) {
    b.addEventListener('click', function () {
      show(b.dataset.tag, true);
      if (typeof gtag === 'function') gtag('event', 'writing_filter', { tag: b.dataset.tag });
    });
  });
  bar.hidden = false;
  show(location.hash.slice(1) || 'semua', false);
})();
</script>

%%FOOTER%%
<script>
  /* hero photo: start blurred, sharpen once loaded (skipped for reduced motion) */
  (function () {
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var imgs = document.querySelectorAll('.feat img, .art-hero .cover');
    if (!imgs.length) return;
    document.documentElement.classList.add('js-blur');
    imgs.forEach(function (i) {
      function done() { i.classList.add('is-loaded'); }
      if (i.complete && i.naturalWidth) done(); else { i.addEventListener('load', done); i.addEventListener('error', done); }
    });
  })();
</script>
</body>
</html>
"""

CARD_TEMPLATE = """    <a class="article-card" href="/writing/%%SLUG%%.html" data-tag="%%TAG_SLUG%%">
      %%THUMB%%
      <div class="card-body">
        <div class="article-card-top">
          <span class="tag">%%TAG%%</span>
          <span class="go-arrow">&rarr;</span>
        </div>
        <h2>%%TITLE%%</h2>
%%QUESTION_BLOCK%%        <p class="card-desc">%%DESCRIPTION%%</p>
        <p class="card-meta">%%FORM_LABEL%% &middot; %%DATE_DISPLAY%% &middot; %%READ_TIME%%</p>
      </div>
    </a>"""


PULL_RE = re.compile(r"^::: +(.+?)\s*$\n?", re.MULTILINE)
TLDR_RE = re.compile(
    r"^\s*((?:\*\*TL;DR\*\*|TL;DR)[^\n]*)\n+\s*((?:[-*] +.+?(?:\n|$))+)\s*",
    re.MULTILINE,
)


def extract_leading_tldr(raw_body):
    """If an essay starts with a TL;DR heading and bullet list, lift it out verbatim
    for the side column so the opening narrative paragraph gets the drop cap."""
    m = TLDR_RE.match(raw_body)
    if not m:
        return "", raw_body
    tldr_md = m.group(1).strip() + "\n\n" + m.group(2).strip()
    rest_body = raw_body[m.end():].lstrip()
    return tldr_md, rest_body


def render_tldr_side_html(tldr_md):
    if not tldr_md:
        return ""
    inner = markdown.markdown(tldr_md, extensions=["extra", "sane_lists"]).strip()
    indented = "\n".join("      " + line if line else line for line in inner.splitlines())
    return f'    <div class="side-tldr">\n{indented}\n    </div>\n'


def convert_mid_essay_hrs_to_smallcaps(html_str):
    """Replaces mid-story <hr /> dividers (those followed by a narrative <p> rather than
    an <h2>/<h3> Sources/Notes heading) with vertical breathing room and 3 small-caps lead-in words."""
    def repl(m):
        p_inner = m.group(1)
        # Match first 3 plain words (or 2 if short sentence) before any HTML tag
        wm = re.match(r"^(\s*)([^<>\s]+(?:\s+[^<>\s]+){1,2})(.*)$", p_inner, re.S)
        if not wm:
            return f'<p class="sec-open">{p_inner}</p>'
        return f'<p class="sec-open">{wm.group(1)}<span class="lead-in">{wm.group(2)}</span>{wm.group(3)}</p>'

    return re.sub(r"<hr\s*/?>\s*<p>(?!<strong>TL;DR)(.*?)</p>", repl, html_str, flags=re.S)


def pull_html(match):
    text = html.escape(match.group(1).strip())
    return '\n<p class="pull" aria-hidden="true">' + text + '</p>\n\n'


def fill(template, values):
    """Replace %%KEY%% tokens with values (plain string replace, no escaping needed)."""
    for key, value in values.items():
        template = template.replace("%%" + key + "%%", value)
    return template


def load_posts(folder=POSTS_DIR):
    posts = []
    if not os.path.isdir(folder):
        return posts
    for path in sorted(glob.glob(os.path.join(folder, "*.md"))):
        with open(path, "r", encoding="utf-8") as f:
            raw = f.read()
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.DOTALL)
        if not match:
            print(f"WARNING: {path} has no valid frontmatter, skipping")
            continue
        front = yaml.safe_load(match.group(1)) or {}
        raw_body = match.group(2)
        # Pull quotes: a line starting with "::: " repeats a sentence from the essay as a large quote (Aeon style).
        # Counts, reading time and the RSS feed use the body without them, so the text is not doubled.
        tldr_md, article_raw_body = extract_leading_tldr(raw_body)
        front["tldr_md"] = tldr_md
        front["body_md"] = PULL_RE.sub("", raw_body)
        front["body_md_article"] = PULL_RE.sub(pull_html, article_raw_body)
        front["slug"] = front.get("slug") or os.path.splitext(os.path.basename(path))[0]
        posts.append(front)
    posts.sort(key=sort_date, reverse=True)
    return posts


def sort_date(post):
    """Ordering date: when the essay appeared here. A republished essay keeps its
    original date on the page, but is listed by the day it was republished."""
    return str(post.get("republished_date") or post.get("date", ""))[:10]


def format_date(date_value):
    """'2019-07-28' -> '28 Juli 2019'. Falls back to the raw string if unparseable."""
    text = str(date_value)
    try:
        d = datetime.datetime.strptime(text[:10], "%Y-%m-%d")
        return f"{d.day} {MONTHS_ID[d.month - 1]} {d.year}"
    except ValueError:
        return text


def format_date_en(date_value):
    """'2026-12-11' -> '11 December 2026'. Falls back to the raw string if unparseable."""
    text = str(date_value)
    try:
        d = datetime.datetime.strptime(text[:10], "%Y-%m-%d")
        return f"{d.day} {MONTHS_EN[d.month - 1]} {d.year}"
    except ValueError:
        return text


def prose_only(text):
    """Text as a reader sees it: no data tables, HTML tags or link addresses. Used for word counts."""
    text = re.sub(r"<table.*?</table>", " ", text, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\]\([^)\s]*\)", "]", text)


def reading_time(text):
    """About 200 words per minute, minimum 1 minute."""
    words = re.findall(r"\w+", prose_only(text))
    return f"{max(1, math.ceil(len(words) / 200))} menit baca"


def reading_time_en(text):
    """About 200 words per minute, minimum 1 minute."""
    words = re.findall(r"\w+", prose_only(text))
    return f"{max(1, math.ceil(len(words) / 200))} min read"


def hreflang_html(id_slug, en_slug):
    """Bidirectional hreflang alternate links when an essay has both Indonesian and English editions."""
    if not id_slug or not en_slug:
        return ""
    id_url = f"{SITE_URL}/writing/{html.escape(id_slug, quote=True)}.html"
    en_url = f"{SITE_URL}/writing/en/{html.escape(en_slug, quote=True)}.html"
    return (
        f'\n<link rel="alternate" hreflang="id" href="{id_url}">'
        f'\n<link rel="alternate" hreflang="en" href="{en_url}">'
        f'\n<link rel="alternate" hreflang="x-default" href="{en_url}">'
    )


ALL_POSTS = []

RELATED_CARD_TEMPLATE = """      <a class="r-card" href="/writing/%%SLUG%%.html" onclick="gtag('event','essay_end_click',{'action':'related'});">
        %%THUMB%%
        <span class="r-tag">%%TAG_LABEL%%</span>
        <h3 lang="id">%%TITLE%%</h3>
        <p lang="id">%%TEXT%%</p>
      </a>"""


def related_html(post, count=3):
    """'Baca juga' at the end of an essay: essays with the same tag first, then the newest others."""
    others = [p for p in ALL_POSTS if p["slug"] != post["slug"]]
    if not others:
        return ""
    mtop = main_topic(post)
    tag = str(post.get("tag", ""))
    picked = [p for p in others if main_topic(p) == mtop][:count]
    picked += [p for p in others if p not in picked and str(p.get("tag", "")) == tag][:count - len(picked)]
    picked += [p for p in others if p not in picked][:count - len(picked)]
    cards = []
    for p in picked:
        t = str(p.get("tag", "tulisan"))
        cards.append(fill(RELATED_CARD_TEMPLATE, {
            "SLUG": p["slug"],
            "THUMB": thumb_html(p),
            "TAG_LABEL": card_label(p),
            "TITLE": html.escape(str(p.get("title", "")), quote=True),
            "TEXT": html.escape(str(p.get("question") or p.get("description", "")), quote=True),
        }))
    return ('  <section class="related" aria-labelledby="related-title">\n'
            '    <h2 class="related-head" id="related-title">Baca juga</h2>\n'
            '    <div class="related-cards">\n' + "\n".join(cards) + '\n    </div>\n  </section>\n')


RELATED_EN_CARD_TEMPLATE = """      <a class="r-card" href="%%HREF%%" onclick="gtag('event','essay_end_click',{'action':'related'});">
        %%THUMB%%
        <span class="r-tag">%%TAG_LABEL%%</span>
        <h3 lang="%%TITLE_LANG%%">%%TITLE%%</h3>
        <p lang="%%TEXT_LANG%%">%%TEXT%%</p>
      </a>"""


def related_en_html(en_post, en_by_id_slug, count=3):
    """'More essays' at the end of an English essay: other English editions first, then same tag, then newest."""
    id_slug = str(en_post.get("id_slug") or "")
    others = [p for p in ALL_POSTS if p["slug"] != id_slug and p["slug"] != en_post["slug"]]
    if not others:
        return ""
    mtop = main_topic(en_post)
    tag = str(en_post.get("tag", ""))
    with_en = [p for p in others if p["slug"] in en_by_id_slug]
    picked = with_en[:count]
    picked += [p for p in others if p not in picked and main_topic(p) == mtop][:count - len(picked)]
    picked += [p for p in others if p not in picked and str(p.get("tag", "")) == tag][:count - len(picked)]
    picked += [p for p in others if p not in picked][:count - len(picked)]
    cards = []
    for p in picked:
        ep = en_by_id_slug.get(p["slug"])
        if ep:
            href = f"/writing/en/{ep['slug']}.html"
            title_txt = str(ep.get("title", ""))
            title_lang = "en"
            desc_txt = str(ep.get("description", ""))
            text_lang = "en"
            thumb = thumb_html(ep)
            label = card_label(ep)
        else:
            href = f"/writing/{p['slug']}.html"
            title_txt = str(p.get("title", ""))
            title_lang = "id"
            en_desc = str(p.get("description_en") or "").strip()
            desc_txt = en_desc or str(p.get("question") or p.get("description", ""))
            text_lang = "en" if en_desc else "id"
            thumb = thumb_html(p)
            label = card_label(p)
        cards.append(fill(RELATED_EN_CARD_TEMPLATE, {
            "HREF": html.escape(href, quote=True),
            "THUMB": thumb,
            "TAG_LABEL": label,
            "TITLE_LANG": title_lang,
            "TITLE": html.escape(title_txt, quote=True),
            "TEXT_LANG": text_lang,
            "TEXT": html.escape(desc_txt, quote=True),
        }))
    return ('  <section class="related" aria-labelledby="related-title">\n'
            '    <h2 class="related-head" id="related-title">More essays</h2>\n'
            '    <div class="related-cards">\n' + "\n".join(cards) + '\n    </div>\n  </section>\n')


def build_article(post, en_by_slug=None):
    title_raw = str(post.get("title", "Tanpa judul"))
    description_raw = str(post.get("description", ""))
    slug = post["slug"]
    canonical = f"{SITE_URL}/writing/{slug}.html"
    date = str(post.get("date", ""))[:10]

    en_slug = str(post.get("en_slug") or "").strip()
    has_en = bool(en_slug and en_by_slug and en_slug in en_by_slug)

    body_html = convert_mid_essay_hrs_to_smallcaps(markdown.markdown(post["body_md_article"], extensions=["extra", "sane_lists"]))
    # Indent the generated body so the page source stays readable.
    body_html = "\n".join("    " + line if line else line for line in body_html.splitlines())

    note = post.get("note") or DEFAULT_NOTE_ID
    note_block = f'\n  <p class="note">{html.escape(str(note), quote=True)}</p>' if note else ""

    subtitle = post.get("subtitle")
    subtitle_block = f'      <p class="subtitle">{html.escape(str(subtitle), quote=True)}</p>\n' if subtitle else ""

    image = str(post.get("image") or "").strip()
    if image.startswith("http"):
        og_image = image
    elif image.startswith("/"):
        og_image = SITE_URL + image
    elif image:
        og_image = f"{SITE_URL}/writing/{image}"
    else:
        og_image = f"{SITE_URL}/og-home.jpg?v=3"
    cover_src = og_image[len(SITE_URL):] if image else ""
    cap_raw = str(post.get("image_caption") or "").strip()
    cover_alt = html.escape(cap_raw or title_raw, quote=True)
    cover_block = f'    <img class="cover" src="{cover_src}" alt="{cover_alt}" width="1200" height="630">\n' if cover_src else ""
    cover_caption_block = f'  <p class="cover-caption">{html.escape(cap_raw)}</p>\n' if (cover_src and cap_raw) else ""

    post["_date_display"] = format_date(date)
    if post.get("republished"):
        # Older essays moved here from another blog keep their real date, labelled.
        post["_date_display"] = "Pertama terbit " + post["_date_display"]
    post["_read_time"] = reading_time(post["body_md"])

    # Word count with an English thousands separator (1,962), to match the
    # English side column. Kept outside the f-string: GitHub Actions runs
    # Python 3.11, which rejects backslashes there.
    word_count = "{:,}".format(len(re.findall(r"\w+", prose_only(post["body_md"]))))

    # Side column, Aeon-like: the English summary as an open paragraph (it plays
    # the part of Aeon's author bio), then plain lines, then the tag as a topic link.
    # Each line shows only when the essay has the data.
    # "bio_short: true" in the frontmatter leaves the latest workplace out of the bio.
    if post.get("bio_short"):
        bio_work_id = "dari microfinance bersama YCAB hingga program waste management desa-desa Bali bersama Delterra. "
    else:
        bio_work_id = ("dari microfinance bersama YCAB, program waste management desa-desa Bali bersama Delterra, "
                       "hingga program bambu untuk sustainable construction bersama Bamboo Village Trust. ")
    side_bio_id = ('    <p class="side-bio">Sejak 2016, <strong>Widi Ginanjar</strong> banyak bekerja di program pemberdayaan masyarakat dan field research, '
                   + bio_work_id +
                   'Ia menulis esai dari catatan lapangan, cerita pribadi, dan data. '
                   '<a href="/about.html">Selengkapnya <span aria-hidden="true">&rarr;</span></a></p>\n')
    tldr_side = render_tldr_side_html(post.get("tldr_md", ""))
    side_extra = ""
    en = str(post.get("description_en") or "").strip()
    en_href = f"/writing/en/{html.escape(en_slug, quote=True)}.html" if has_en else ""
    if en and has_en:
        side_extra += (f'    <p class="side-en" lang="en"><span class="side-en-label">In English.</span> '
                       f'{html.escape(en)} <a href="{en_href}">Read in English &rarr;</a></p>\n')
    elif en:
        side_extra += f'    <p class="side-en" lang="en"><span class="side-en-label">In English.</span> {html.escape(en)}</p>\n'
    elif has_en:
        side_extra += f'    <p class="side-en" lang="en"><a href="{en_href}">Read in English &rarr;</a></p>\n'

    place = str(post.get("place") or "").strip()
    if place:
        side_extra += f'    <p class="side-line">{html.escape(place)}</p>\n'
    tag = str(post.get("tag", "tulisan"))
    form_singular = tag_en(tag, plural=False)
    side_extra += f'    <p class="side-line">{html.escape(form_singular)} &middot; {word_count} words</p>\n'
    m = re.search(r"<h([23])>Sumber</h\1>\s*<(ol|ul)>(.*?)</\2>", body_html, re.S)
    if m:
        body_html = body_html.replace(m.group(0), m.group(0).replace(f"<h{m.group(1)}>Sumber", f'<h{m.group(1)} id="sumber">Sumber', 1), 1)
        n_src = m.group(3).count("<li")
        side_extra += f'    <p class="side-line"><a href="#sumber">{n_src} {"source" if n_src == 1 else "sources"}</a></p>\n'
    mtop = main_topic(post)
    topic_slug = tag_slug(mtop)
    side_extra += f'    <p class="side-topic"><a href="/writing/#{topic_slug}">{html.escape(mtop)}</a></p>\n'
    side_extra = side_bio_id + tldr_side + '    <div class="side-meta">\n' + side_extra + '    </div>\n'

    lang_meta = (f' &middot; <span><a class="meta-lang" href="{en_href}" lang="en">Read in English &rarr;</a></span>'
                 if has_en else "")
    reply_subject = urllib.parse.quote("Tentang esai: " + title_raw)
    author_line = ('Sejak 2016, <strong>Widi Ginanjar</strong> banyak bekerja di program pemberdayaan masyarakat dan field research, '
                   + bio_work_id +
                   'Ia menulis esai dari catatan lapangan, cerita pribadi, dan data. '
                   '<a href="/about.html">Selengkapnya <span aria-hidden="true">&rarr;</span></a>')
    reply_line = (f'Ada koreksi data, cerita lapangan serupa, atau sudut pandang lain? Tulis langsung lewat '
                  f'<a href="mailto:hello@widiginanjar.com?subject={reply_subject}" '
                  f'onclick="gtag(\'event\',\'essay_end_click\',{{\'action\':\'reply_email\'}});">email</a> atau sapa di '
                  f'<a href="https://ig.me/m/wdwynson" target="_blank" rel="noopener noreferrer" '
                  f'onclick="gtag(\'event\',\'essay_end_click\',{{\'action\':\'reply_instagram\'}});">Instagram</a>.')

    page = fill(ARTICLE_TEMPLATE, {
        "HTML_LANG": "id",
        "OG_LOCALE": "id_ID",
        "IN_LANGUAGE": "id",
        "HREFLANG_LINKS": hreflang_html(slug, en_slug) if has_en else "",
        "LANG_META": lang_meta,
        "SIDE_ARIA": "Tentang esai ini",
        "AUTHOR_LINE": author_line,
        "REPLY_LINE": reply_line,
        "COLOPHON_ARIA": "Tanggapan dan bagikan",
        "APPRECIATE_WIDGET": render_appreciate_widget(slug, "Apresiasi", "Diapresiasi"),
        "SHARE_PREFIX": "Bagikan:",
        "COPY_LABEL": "Salin tautan",
        "COPIED_LABEL": "Tautan tersalin",
        "TOP_ARIA": "Kembali ke atas",
        "TOP_LABEL": "Ke atas",
        "GA_ID": GA_ID,
        "SITE_URL": SITE_URL,
        "TITLE": html.escape(title_raw, quote=True),
        "TITLE_JSON": json.dumps(title_raw, ensure_ascii=False),
        "ARTICLE_SECTION_JSON": json.dumps(main_topic(post), ensure_ascii=False),
        "KEYWORDS_JSON": json.dumps(seo_keywords_list(post), ensure_ascii=False),
        # Search results can use a plainer title than the essay's own title.
        "ALT_HEADLINE": (f'\n  "alternativeHeadline": {json.dumps(str(post["title_en"]), ensure_ascii=False)},' if post.get("title_en") else ""),
        "SEO_TITLE": html.escape(str(post.get("seo_title") or title_raw), quote=True),
        "DESCRIPTION": html.escape(description_raw, quote=True),
        "DESCRIPTION_JSON": json.dumps(description_raw, ensure_ascii=False),
        "CANONICAL": canonical,
        "DATE": date,
        "DATE_MODIFIED": sort_date(post) or date,
        "DATE_DISPLAY": post["_date_display"],
        "READ_TIME": post["_read_time"],
        "TAG": html.escape(str(post.get("tag", "tulisan"))),
        "TAG_LABEL": card_label(post),
        "TAG_SLUG": re.sub(r"[^a-z0-9]+", "-", str(post.get("tag", "tulisan")).lower()).strip("-"),
        "WORD_COUNT": word_count,
        "CONTENT": body_html,
        "SIDE_EXTRA": side_extra,
        "NOTE_BLOCK": note_block,
        # Share text: the title and a tagged link, so shares show up in analytics.
        "WA_SHARE": "https://wa.me/?text=" + urllib.parse.quote(
            f"{title_raw} {canonical}?utm_source=whatsapp&utm_medium=social&utm_campaign=share_button"),
        "SUBTITLE_BLOCK": subtitle_block,
        "OG_IMAGE": og_image,
        "NAV": NAV,
        "FOOTER": FOOTER,
        "COVER_BLOCK": cover_block,
        "COVER_CAPTION_BLOCK": cover_caption_block,
        "HERO_CLASS": "" if cover_block else " no-cover",
        "RELATED": related_html(post),
    })
    out_path = os.path.join(OUTPUT_DIR, f"{slug}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Built {out_path}")


def build_en_article(post, id_by_slug, en_by_id_slug):
    """Builds an optional English edition from writing/posts/en/<slug>.md to writing/en/<slug>.html."""
    os.makedirs(EN_OUTPUT_DIR, exist_ok=True)
    title_raw = str(post.get("title", "Untitled"))
    description_raw = str(post.get("description", ""))
    slug = post["slug"]
    id_slug = str(post.get("id_slug") or "").strip()
    id_post = id_by_slug.get(id_slug) if id_slug else None
    canonical = f"{SITE_URL}/writing/en/{slug}.html"
    date = str(post.get("date", ""))[:10]

    body_html = convert_mid_essay_hrs_to_smallcaps(markdown.markdown(post["body_md_article"], extensions=["extra", "sane_lists"]))
    body_html = "\n".join("    " + line if line else line for line in body_html.splitlines())

    note = post.get("note") or DEFAULT_NOTE_EN
    note_block = f'\n  <p class="note">{html.escape(str(note), quote=True)}</p>' if note else ""

    subtitle = post.get("subtitle")
    subtitle_block = f'      <p class="subtitle">{html.escape(str(subtitle), quote=True)}</p>\n' if subtitle else ""

    image = str(post.get("image") or "").strip()
    if image.startswith("http"):
        og_image = image
    elif image.startswith("/"):
        og_image = SITE_URL + image
    elif image:
        og_image = f"{SITE_URL}/writing/{image}"
    else:
        og_image = f"{SITE_URL}/og-home.jpg?v=3"
    cover_src = og_image[len(SITE_URL):] if image else ""
    cap_raw = str(post.get("image_caption") or "").strip()
    cover_alt = html.escape(cap_raw or title_raw, quote=True)
    cover_block = f'    <img class="cover" src="{cover_src}" alt="{cover_alt}" width="1200" height="630">\n' if cover_src else ""
    cover_caption_block = f'  <p class="cover-caption">{html.escape(cap_raw)}</p>\n' if (cover_src and cap_raw) else ""

    date_display = format_date_en(date)
    if post.get("republished"):
        date_display = "First published " + date_display
    read_time = reading_time_en(post["body_md"])
    word_count = "{:,}".format(len(re.findall(r"\w+", prose_only(post["body_md"]))))

    side_bio_en = ('    <p class="side-bio">Since 2016, <strong>Widi Ginanjar</strong> has worked mostly on community development programs and field research, '
                   'from microfinance with YCAB and village waste management in Bali with Delterra, to a bamboo program for sustainable construction with Bamboo Village Trust. '
                   'He writes essays from field notes, personal stories and data. '
                   '<a href="/about.html">More about me <span aria-hidden="true">&rarr;</span></a></p>\n')
    tldr_side = render_tldr_side_html(post.get("tldr_md", ""))
    side_extra = ""
    if id_post:
        id_href = f"/writing/{html.escape(id_slug, quote=True)}.html"
        id_title = str(id_post.get("title") or id_slug)
        side_extra += (f'    <p class="side-en">Originally published in Bahasa Indonesia as '
                       f'<a href="{id_href}" lang="id">{html.escape(id_title)}</a>.</p>\n')
    place = str(post.get("place") or "").strip()
    if place:
        side_extra += f'    <p class="side-line">{html.escape(place)}</p>\n'
    tag = str(post.get("tag", "tulisan"))
    form_singular = tag_en(tag, plural=False)
    side_extra += f'    <p class="side-line">{html.escape(form_singular)} &middot; {word_count} words</p>\n'
    m = re.search(r"<h([23])>Sources</h\1>\s*<(ol|ul)>(.*?)</\2>", body_html, re.S)
    if m:
        body_html = body_html.replace(m.group(0), m.group(0).replace(f"<h{m.group(1)}>Sources", f'<h{m.group(1)} id="sources">Sources', 1), 1)
        n_src = m.group(3).count("<li")
        side_extra += f'    <p class="side-line"><a href="#sources">{n_src} {"source" if n_src == 1 else "sources"}</a></p>\n'
    mtop = main_topic(post)
    topic_slug = tag_slug(mtop)
    side_extra += f'    <p class="side-topic"><a href="/writing/#{topic_slug}">{html.escape(mtop)}</a></p>\n'
    side_extra = side_bio_en + tldr_side + '    <div class="side-meta">\n' + side_extra + '    </div>\n'

    lang_meta = (f' &middot; <span><a class="meta-lang" href="/writing/{html.escape(id_slug, quote=True)}.html" '
                 f'lang="id">Baca dalam Bahasa Indonesia &rarr;</a></span>' if id_post else "")
    reply_subject = urllib.parse.quote("On essay: " + title_raw)
    author_line = ('Since 2016, <strong>Widi Ginanjar</strong> has worked mostly on community development programs and field research, '
                   'from microfinance with YCAB and village waste management in Bali with Delterra, to a bamboo program for sustainable construction with Bamboo Village Trust. '
                   'He writes essays from field notes, personal stories and data. '
                   '<a href="/about.html">More about me <span aria-hidden="true">&rarr;</span></a>')
    reply_line = (f'Have a field note, data correction, or a different angle? Write to me by '
                  f'<a href="mailto:hello@widiginanjar.com?subject={reply_subject}" '
                  f'onclick="gtag(\'event\',\'essay_end_click\',{{\'action\':\'reply_email\'}});">email</a> or on '
                  f'<a href="https://ig.me/m/wdwynson" target="_blank" rel="noopener noreferrer" '
                  f'onclick="gtag(\'event\',\'essay_end_click\',{{\'action\':\'reply_instagram\'}});">Instagram</a>.')

    page = fill(ARTICLE_TEMPLATE, {
        "HTML_LANG": "en",
        "OG_LOCALE": "en_US",
        "IN_LANGUAGE": "en",
        "HREFLANG_LINKS": hreflang_html(id_slug, slug) if id_post else "",
        "LANG_META": lang_meta,
        "SIDE_ARIA": "About this essay",
        "AUTHOR_LINE": author_line,
        "REPLY_LINE": reply_line,
        "COLOPHON_ARIA": "Feedback and share",
        "APPRECIATE_WIDGET": render_appreciate_widget(slug, "Appreciate", "Appreciated"),
        "SHARE_PREFIX": "Share:",
        "COPY_LABEL": "Copy link",
        "COPIED_LABEL": "Link copied",
        "TOP_ARIA": "Back to top",
        "TOP_LABEL": "Top",
        "GA_ID": GA_ID,
        "SITE_URL": SITE_URL,
        "TITLE": html.escape(title_raw, quote=True),
        "TITLE_JSON": json.dumps(title_raw, ensure_ascii=False),
        "ARTICLE_SECTION_JSON": json.dumps(main_topic(post), ensure_ascii=False),
        "KEYWORDS_JSON": json.dumps(seo_keywords_list(post), ensure_ascii=False),
        "ALT_HEADLINE": (f'\n  "alternativeHeadline": {json.dumps(str(id_post["title"]), ensure_ascii=False)},' if id_post and id_post.get("title") else ""),
        "SEO_TITLE": html.escape(str(post.get("seo_title") or title_raw), quote=True),
        "DESCRIPTION": html.escape(description_raw, quote=True),
        "DESCRIPTION_JSON": json.dumps(description_raw, ensure_ascii=False),
        "CANONICAL": canonical,
        "DATE": date,
        "DATE_MODIFIED": sort_date(post) or date,
        "DATE_DISPLAY": date_display,
        "READ_TIME": read_time,
        "TAG": html.escape(tag),
        "TAG_LABEL": card_label(post),
        "TAG_SLUG": topic_slug,
        "WORD_COUNT": word_count,
        "CONTENT": body_html,
        "SIDE_EXTRA": side_extra,
        "NOTE_BLOCK": note_block,
        "WA_SHARE": "https://wa.me/?text=" + urllib.parse.quote(
            f"{title_raw} {canonical}?utm_source=whatsapp&utm_medium=social&utm_campaign=share_button"),
        "SUBTITLE_BLOCK": subtitle_block,
        "OG_IMAGE": og_image,
        "NAV": NAV,
        "FOOTER": FOOTER,
        "COVER_BLOCK": cover_block,
        "COVER_CAPTION_BLOCK": cover_caption_block,
        "HERO_CLASS": "" if cover_block else " no-cover",
        "RELATED": related_en_html(post, en_by_id_slug),
    })
    out_path = os.path.join(EN_OUTPUT_DIR, f"{slug}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Built {out_path}")


HOME_FEATURE_TEMPLATE = """        <a class="feat%%BELOW%%" href="/writing/%%SLUG%%.html" onclick="gtag('event','writing_click',{'location':'homepage_hero'});">
          %%PICTURE_OPEN%%<img src="%%IMAGE%%" alt="%%ALT%%" width="1200" height="630" fetchpriority="high">%%PICTURE_CLOSE%%
          <span class="feat-in">
            <span class="feat-tag">%%TAG_LABEL%%</span>
            <h2 lang="id">%%TITLE%%</h2>
            <span class="feat-q" lang="%%Q_LANG%%">%%QUESTION%%</span>
            <span class="feat-meta">%%FORM_LABEL%% &middot; %%READ_TIME%% &middot; %%LANGS%%</span>
          </span>
        </a>"""

HOME_CARD_TEMPLATE = """          <a class="w-card" href="/writing/%%SLUG%%.html" onclick="gtag('event','writing_click',{'location':'homepage_card'});">
            %%THUMB%%
            <span class="w-body">
              <span class="tag">%%TAG_LABEL%%</span>
              <h3 lang="id">%%TITLE%%</h3>
              <p lang="%%DESC_LANG%%">%%DESCRIPTION%%</p>
              <span class="w-meta">%%FORM_LABEL%% &middot; %%READ_TIME%% &middot; %%LANGS%%</span>
            </span>
          </a>"""


def question_html(post, indent):
    """The essay's guiding question, shown on cards as the hook. Optional."""
    q = str(post.get("question") or "").strip()
    return f'{indent}<p class="card-q" lang="id">{html.escape(q, quote=True)}</p>\n' if q else ""


SIZED_DIR = os.path.join(ROOT, "writing", "img", "sized")


def cover_path(post):
    """File path of an essay's own cover photo, or None for no cover or a remote one."""
    image = str(post.get("image") or "").strip()
    if not image or image.startswith("http"):
        return None
    path = os.path.join(ROOT, image.lstrip("/") if image.startswith("/") else os.path.join("writing", image))
    return path if os.path.isfile(path) else None


def sized_path(source, kind):
    """Where make_image_sizes.py keeps the 'card' or 'phone' copy of a cover."""
    with open(source, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()[:8]
    name = os.path.splitext(os.path.basename(source))[0]
    return os.path.join(SIZED_DIR, f"{name}-{digest}-{kind}.webp")


def sized_url(post, kind):
    """Address of the smaller copy, or None when it has not been made."""
    source = cover_path(post)
    path = sized_path(source, kind) if source else None
    return "/" + os.path.relpath(path, ROOT).replace(os.sep, "/") if path and os.path.isfile(path) else None


def thumb_html(post):
    """Cover photo for a homepage card, or a quiet placeholder when the essay has none."""
    image = str(post.get("image") or "").strip()
    if not image:
        return '<span class="thumb empty" aria-hidden="true">&#10086;</span>'
    if not (image.startswith("/") or image.startswith("http")):
        image = "/writing/" + image
    safe = html.escape(sized_url(post, "card") or image, quote=True)
    return f'<span class="thumb" style="background-image:url({safe})" aria-hidden="true"></span>'


def date_en(date_value):
    """'2026-10-30' -> '30 Oct 2026' for the English homepage."""
    text = str(date_value)
    try:
        return datetime.datetime.strptime(text[:10], "%Y-%m-%d").strftime("%-d %b %Y")
    except ValueError:
        return text


# Fills the sixth homepage card while there are fewer than six essays below the hero.
# It drops out by itself once there are enough essays.
HOME_RESEARCH_CARD = """          <a class="w-card" href="/research/garut-housing-market-study.html" onclick="gtag('event','research_click',{'location':'homepage_card'});">
            <span class="thumb" style="background-image:url(/research/img/garut-market-study-cover.jpg)" aria-hidden="true"></span>
            <span class="w-body">
              <span class="tag">Research / Market study</span>
              <h3>Housing market survey for bamboo-frame homes in Garut</h3>
              <p>Would a family in Garut buy a house built on a bamboo frame?</p>
              <span class="w-meta">Case study &middot; in English</span>
            </span>
          </a>"""


def update_homepage(posts, limit=7, en_by_slug=None):
    """Fill the block between the WRITING markers in /index.html: the newest essay as the
    hero, then the next six as cards, in two rows (BRAND_GUIDE.md sections 2.4 and 2.5)."""
    path = os.path.join(ROOT, "index.html")
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        page = f.read()
    pattern = re.compile(r"(<!-- WRITING:START[^>]*-->\n).*?(<!-- WRITING:END -->)", re.DOTALL)
    if not pattern.search(page):
        print("Homepage has no WRITING markers, skipping homepage update")
        return
    def common(p):
        tag = str(p.get("tag", "tulisan"))
        return {
            "SLUG": p["slug"],
            "TAG_LABEL": card_label(p),
            "FORM_LABEL": html.escape(tag_en(p.get("tag"))),
            "TITLE": html.escape(str(p.get("title", "")), quote=True),
            "READ_TIME": p["_read_time"].replace("menit baca", "min read"),
            # Essays with a matching English edition say so, for readers who skip Indonesian.
            "LANGS": ("in Bahasa Indonesia and English"
                      if str(p.get("en_slug") or "").strip() in (en_by_slug or {})
                      else "in Bahasa Indonesia"),
        }

    def card(p):
        return fill(HOME_CARD_TEMPLATE, {**common(p),
            "THUMB": thumb_html(p),
            "DESCRIPTION": html.escape(str(p.get("description_en") or p.get("description", "")), quote=True),
            "DESC_LANG": "en" if p.get("description_en") else "id",
        })

    shown = posts[:limit]
    blocks = []
    if shown and str(shown[0].get("image") or "").strip():
        lead = shown[0]
        image = str(lead["image"]).strip()
        if not (image.startswith("/") or image.startswith("http")):
            image = "/writing/" + image
        question = str(lead.get("question") or "").strip()
        below = str(lead.get("hero_text", "")).strip().lower() == "below"
        # Phones show a 4:5 crop of the hero, so they get a copy already cropped to it.
        phone = None if below else sized_url(lead, "phone")
        blocks.append(fill(HOME_FEATURE_TEMPLATE, {**common(lead),
            "PICTURE_OPEN": f'<picture><source media="(max-width: 760px)" srcset="{html.escape(phone, quote=True)}" type="image/webp">' if phone else "",
            "PICTURE_CLOSE": "</picture>" if phone else "",
            "IMAGE": html.escape(image, quote=True),
            "ALT": html.escape(str(lead.get("title", "")), quote=True),
            "QUESTION": html.escape(question or str(lead.get("description_en") or lead.get("description", "")), quote=True),
            "Q_LANG": "id" if question or not lead.get("description_en") else "en",
            "BELOW": " below" if below else "",
        }))
        shown = shown[1:]
    home_cards = [card(p) for p in shown]
    if len(home_cards) == 5:
        home_cards.append(HOME_RESEARCH_CARD)
    blocks.append('        <div class="w-cards">\n' + "\n".join(home_cards) + "\n        </div>")
    cards = "\n".join(blocks)
    page = pattern.sub(lambda m: m.group(1) + cards + "\n" + m.group(2), page)
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Updated {path}")


# English labels for the essay types (the site frame is in English; essays stay in Bahasa Indonesia).
TAG_EN = {
    "esai pribadi": ("Personal essay", "Personal essays"),
    "catatan lapangan": ("Field notes", "Field notes"),
    "riset kecil": ("Data essay", "Data essays"),
}


def tag_en(tag, plural=False):
    t = str(tag or "tulisan")
    pair = TAG_EN.get(t.lower())
    if pair:
        return pair[1] if plural else pair[0]
    return t[:1].upper() + t[1:]


TOPIC_ORDER = ["Environment", "Economy & Work", "Society & Culture"]


def main_topic(post):
    """Primary SEO/editorial pillar from frontmatter (falls back to form label if unset)."""
    topic = str(post.get("topic") or "").strip()
    return topic or tag_en(post.get("tag"))


def sub_topic(post):
    return str(post.get("subtopic") or "").strip()


def seo_keywords_list(post):
    items = []
    for val in (main_topic(post), sub_topic(post), tag_en(post.get("tag"), plural=False)):
        if val and val not in items:
            items.append(val)
    return items


def card_label(post):
    """Eyebrow label above a title: 'Main Topic · Subtopic' when subtopic is set, else Main Topic."""
    mtop = main_topic(post)
    stop = sub_topic(post)
    if stop:
        return f"{html.escape(mtop)} / {html.escape(stop)}"
    return html.escape(mtop)


def tag_slug(tag):
    """'Economy & Work' -> 'economy-work', for data attributes and URL hashes."""
    return re.sub(r"[^a-z0-9]+", "-", str(tag).lower()).strip("-") or "tulisan"


def filter_html(posts):
    """Dynamic topic filter buttons above /writing/: 'All' first, then Main Topics from frontmatter.
    Canonical pillars appear in consistent editorial order, and any future new topic appears automatically."""
    counts = {}
    for p in posts:
        mt = main_topic(p)
        counts[mt] = counts.get(mt, 0) + 1
    if len(counts) < 2:
        return ""
    topics = sorted(
        counts,
        key=lambda t: (TOPIC_ORDER.index(t) if t in TOPIC_ORDER else len(TOPIC_ORDER), -counts[t], t),
    )
    def btn(slug, label):
        return (f'    <button type="button" data-tag="{slug}" aria-pressed="false">'
                f'{html.escape(label)}</button>')
    rows = [btn("semua", "All")] + [btn(tag_slug(t), t) for t in topics]
    return ('  <div class="tag-filter" role="group" aria-label="Filter essays by topic" hidden>\n'
            + "\n".join(rows) + "\n  </div>\n")


def build_index(posts):
    cards = "\n\n".join(
        fill(CARD_TEMPLATE, {
            "SLUG": p["slug"],
            "THUMB": thumb_html(p),
            "TAG": card_label(p),
            "TAG_LABEL": card_label(p),
            "TAG_SLUG": tag_slug(main_topic(p)),
            "FORM_LABEL": html.escape(tag_en(p.get("tag"), plural=False)),
            "TITLE": html.escape(str(p.get("title", "")), quote=True),
            "DESCRIPTION": html.escape(str(p.get("description", "")), quote=True),
            "QUESTION_BLOCK": question_html(p, "        "),
            "DATE_DISPLAY": p["_date_display"],
            "READ_TIME": p["_read_time"],
        })
        for p in posts
    )
    page = fill(INDEX_TEMPLATE, {"HTML_LANG": "id", "GA_ID": GA_ID, "SITE_URL": SITE_URL, "CARDS": cards, "FILTER": filter_html(posts), "NAV": NAV, "FOOTER": FOOTER})
    out_path = os.path.join(OUTPUT_DIR, "index.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Built {out_path}")


def main():
    posts = load_posts(POSTS_DIR)
    if not posts:
        print("No posts found in writing/posts/, nothing to build.")
        return
    en_posts = load_posts(EN_POSTS_DIR)
    id_by_slug = {p["slug"]: p for p in posts}
    en_by_slug = {p["slug"]: p for p in en_posts}
    en_by_id_slug = {str(p["id_slug"]).strip(): p for p in en_posts if p.get("id_slug")}

    ALL_POSTS[:] = posts
    for post in posts:
        build_article(post, en_by_slug=en_by_slug)
    for en_post in en_posts:
        build_en_article(en_post, id_by_slug=id_by_slug, en_by_id_slug=en_by_id_slug)
    build_index(posts)
    update_homepage(posts, en_by_slug=en_by_slug)
    build_feed(posts)


def build_feed(posts):
    """writing/feed.xml: newest essays for feed readers."""
    items = [{
        "title": str(p.get("title", "")),
        "link": f"{SITE_URL}/writing/{p['slug']}.html",
        "description": str(p.get("description", "")),
        "date": sort_date(p),
        "content_html": markdown.markdown(p["body_md"], extensions=["extra", "sane_lists"]),
    } for p in posts]
    write_feed(os.path.join(OUTPUT_DIR, "feed.xml"),
               title="Esai Widi Ginanjar",
               link=f"{SITE_URL}/writing/",
               feed_url=f"{SITE_URL}/writing/feed.xml",
               description="Esai pribadi dan catatan lapangan tentang manusia dan komunitas, dalam Bahasa Indonesia.",
               language="id",
               items=items)


if __name__ == "__main__":
    main()
