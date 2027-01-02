# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this is

The source for **widiginanjar.com**: a static personal site served by GitHub Pages (custom domain in `CNAME`). No framework, no CMS, no JavaScript build step. Plain HTML and CSS, plus Python scripts that turn Markdown into pages.

- `/` homepage: the newest essay as a full-width hero, the next nine as cards in three rows (all filled in automatically; a research card fills the ninth spot until there are enough essays; essays with an English edition are labelled "in Bahasa Indonesia and English"), then a one-line link to Research, then SEO consulting and the 3 newest SEO notes (filled in automatically)
- `/research/` Research: field research and data work case studies, **in English**
- `/writing/` Essays: field notes and essays, **in Bahasa Indonesia** (with selected English editions under `/writing/en/`)
- `/services/` SEO Consulting, **in English** (older subpages redirect to `/services/`)
- `/notes/` SEO Notes, part of SEO Consulting, **in English**

## How the build works

| Source | Script | Output |
|---|---|---|
| `writing/posts/*.md` (+ optional `writing/posts/en/*.md`) | `scripts/build_writing.py` | `writing/*.html`, optional `writing/en/*.html`, `writing/index.html`, the hero and cards between the `WRITING:START` and `WRITING:END` markers in `index.html` |
| `notes/posts/*.md` | `scripts/build_notes.py` | `notes/*.html`, `notes/index.html`, the list between the `NOTES:START` and `NOTES:END` markers in `index.html` |
| all of the above + static pages | `scripts/build_site_index.py` | `sitemap.xml`, `llms.txt` |
| essay covers | `scripts/make_image_sizes.py` (needs Pillow) | `writing/img/sized/*.webp`: smaller copies for cards and for the homepage hero on phones |
| `notes/posts/*.md` without a cover | `scripts/make_note_covers.py` (fallback, run by hand, needs Playwright) | `notes/img/<slug>.jpg`, 1200x630 typographic cover |

GitHub Actions (`.github/workflows/build-site.yml`) runs all of these except the note covers on push to `main` and commits the generated files. Keep it as one workflow: two workflows committing the same files at the same time make one of them fail.

Every pull request also runs `.github/workflows/check-site.yml`: it builds the site and runs `scripts/check_site.py`, which fails on broken internal links, missing images, invalid frontmatter, a note tag outside the six, or em dashes and double hyphens in visible text, and warns about essay photos over about 300 KB and Google titles or descriptions likely to be cut off. That workflow never commits.

Run locally:

```bash
pip install markdown pyyaml
python3 scripts/build_writing.py
python3 scripts/build_notes.py
python3 scripts/build_site_index.py
python3 scripts/check_site.py   # same checks as on pull requests
```

## Rules

- **Never edit generated files by hand**: `writing/*.html`, `notes/*.html`, the blocks between the `WRITING` and `NOTES` markers in `index.html`, `sitemap.xml`, `llms.txt`. Change the Markdown source or the script instead, or the next build overwrites the edit.
- **Never use em dashes or double hyphens** in visible text, copy, or commit messages. Use periods, commas, colons, or parentheses.
- **Never overstate roles or claims.** Describe what Widi does, not titles. Every sentence on the site must be true today. See `BRAND_GUIDE.md` section 0.
- **Language:** site frame, services, and notes in English. Essays in Bahasa Indonesia; keep their titles in Indonesian everywhere.
- **Brand:** Crisp Editorial Field Notebook v2 system (`#FDFCFB` Crisp Gallery Ivory, `#F5F2EC` Soft Warm Paper, `#111110` Deep Ink, `#57534E` Crisp Stone, `#E6E2DA` Hairline, and 5% `#A63A22` Bata Editorial accent), fonts (`Newsreader` with optical size `opsz 6..72` enabled and `700` bold titles, `Inter`, `IBM Plex Mono`), full-width crystal-clear heroes without full-photo darkening, sentence-case bookmark card tags, the open `wg.` colophon mark (bookplate `[wg.]` stamp on `#FAF8F5` for favicon, OG link cards, and avatars), and design guardrails are in `BRAND_GUIDE.md`. Follow its "avoid the AI look" rules: no icon-in-circle, no drop shadow on every card, no decorative accent bars.
- **Mobile first:** check every layout change at 360px and 390px wide with no horizontal scroll.
- **Note covers:** free Unsplash photos, 1200x630, in `notes/img/<slug>.jpg`, each listed in `notes/img/CREDITS.md`. No clear faces or brand logos.
- **Images:** essay photos go in `writing/img/`, 4:5 crop around 900px wide, under about 300 KB. Covers for cards, the homepage hero and link previews are 1200x630: a real photo or a clean line illustration, never an icon graphic.
- **SEO notes** follow `writing_guide.md`, including its six official tags.
- **Privacy:** don't name people from fieldwork without their consent. Never commit client data or credentials. API keys go in repository secrets.

## Frontmatter

Essay (`writing/posts/<slug>.md`):

```yaml
---
title: "..."
subtitle: "..."        # optional
description: "..."     # one line, under about 160 characters
tag: catatan lapangan
topic: "Environment"  # primary pillar (Environment, Economy & Work, Society & Culture; new pillars auto-appear in /writing/ filter)
subtopic: "Bamboo & Agroforestry"  # specific standard SEO/entity subtopic shown after topic in the eyebrow
date: 2026-10-30
slug: ...
image: img/cover.jpg   # optional
image_caption: "..."  # caption/credit shown directly beneath the hero cover
seo_title: "..."      # optional, title for Google results
republished: true     # optional, essay first published elsewhere: date shows as "Pertama terbit ..."
republished_date: 2026-12-11  # optional, with republished: orders the essay (lists, homepage, RSS) by when it came back here
title_en: "..."       # optional, English title (llms.txt and search data only)
description_en: "..." # optional, English summary for the homepage card and llms.txt
question: "..."       # optional, guiding question in Indonesian, shown on essay cards and under the homepage hero title
hero_text: below      # optional, title under the cover (not on it) when this essay leads the homepage and its cover is too light for white text
en_slug: ...           # optional, slug of matching English edition in writing/posts/en/<en_slug>.md
note: "..."            # optional footer line
---
```

Essay taxonomy (in English, shown as `Topic · Subtopic` above titles and injected into JSON-LD `articleSection` + `keywords` and `llms.txt`): three core pillars (`Environment`, `Economy & Work`, `Society & Culture`) power the `/writing/` filter dynamically from frontmatter, paired with an open entity `subtopic` per essay (for example `Bamboo & Agroforestry`, `Water Resources`, `Higher Education`, `Affordable Housing`, `Indonesian History`), while the essay form (`Personal essay`, `Field notes`, `Data essay`) appears in card meta and the article side column.

Inline photo: `![alt text](/writing/img/photo.jpg)` with the caption in *italics* on the next line.

Pull quote: a line starting with `::: ` repeats one sentence from the essay as a large serif pull quote with a thin terracotta left rule (like Aeon). Use the essay's own words, at most one or two per essay, placed a few paragraphs away from the original sentence. It is left out of word counts, reading time and the RSS feed.

Note (`notes/posts/<slug>.md`): `title`, `description` (under about 155 characters), `tag` (one of the six in `writing_guide.md`), `date`, `slug`, optional `seo_title` (title for Google results, under about 45 characters), optional `sources` list.

## Workflow

- Work on a branch and open a pull request. Widi reviews and merges; merging to `main` publishes the site.
- Write clear commit messages that say what changed and why.
- Planned work lives in GitHub Issues and in the README roadmap.
