# Brand Guide: Widi Ginanjar (v2, Editorial Field Notebook)

Reference document for keeping colours, typography, voice, tables, and visual identity consistent across `widiginanjar.com`, research reports and CVs (Word, PowerPoint, PDF), and `@wdwynson` public data visuals. Paste this guide into a new chat when starting a document, deck, or visual asset so every output stays grounded in one system.

**The feel in one line:** humble, sharp, grounded. Warm field-notebook paper (`#FAF8F5`) and deep charcoal ink (`#1C1B18`), real field photos in full colour, and one restrained 5% signature accent (`#A64B2A`) reserved strictly for the `wg.` colophon and key data insights.

## 0. Positioning and Channel Architecture

- **Core work:** sustainability programs and the applied field research around them in Indonesia. I write field notes, reflective essays, and public-data investigations in Bahasa Indonesia (with selected English editions), and on the side I review website structure and search visibility for organisations doing real-world work.
- **One shared voice across two doors:**
  - **Institutional and written home (`Widi Ginanjar` at `widiginanjar.com`):** research case studies (`/research/`), personal and public-data essays (`/writing/` and `/writing/en/`), technical search notes (`/notes/`), and a single plain-English overview of occasional website and SEO reviews (`/services/`).
  - **Public commentary and video (`Widi Wynson` / `@wdwynson` on Instagram, TikTok, Threads, and YouTube):** short-form commentary on work, economics, history, and everyday reality (*bicara seperti ngobrol biasa, bukan seperti di ruang rapat*), plus 4K walking vlogs in Bali.
- **Optional one-line bridge descriptor (when context helps first-time visitors on bios, fellowship profiles, or metadata):**
  `Applied sustainability research, field notes, and public-data essays from Indonesia.`
- **Homepage leads with the work, not with me.** The newest essay opens the homepage. No large name banner, no portrait on the homepage, no self-given titles ("expert", "thought leader", "community researcher"), and no unverified claims. Every sentence on the site must be true today.
- **Selective bilingual architecture:** `/`, `/writing/index.html`, and `/writing/feed.xml` stay 100% Bahasa Indonesia. Essays with international research or journalism relevance carry paired English editions at `/writing/en/<en-slug>.html`, linked via bidirectional `hreflang` tags and a quiet top byline link.
- **3-pillar SEO and entity essay taxonomy:** Dynamic `/writing/` filtering uses three core `topic` pillars (`Environment`, `Economy & Work`, `Society & Culture`) paired with open entity `subtopic` frontmatter (for example `Bamboo & Agroforestry`, `Water Resources`, `Higher Education`, `Affordable Housing`, `Indonesian History`), feeding JSON-LD `articleSection` and `keywords` as well as `llms.txt`, while essay form (`Personal essay`, `Field notes`, `Small study`) appears in card meta and the article side column.
- **Location and photo restraint:** Location (`Bali, Indonesia`) appears only in the About glance column, structured data, canonical document contact blocks, and `/services/` where Bali is noted as the base, never as a lifestyle bio hook. My portrait appears only on `/about.html`.

## 1. Colours (95% Warm Monochrome + 5% Signature Accent)

Website pages, essay charts, note diagrams, and social data cards sit on warm archival paper rather than glaring pure white (`#FFFFFF`), reducing eye fatigue on long essays while making full-colour field photography feel tactile and editorial.

| Name | Hex | Role and Usage |
| :--- | :--- | :--- |
| Kertas Hangat (Warm Paper) | `#FAF8F5` | Primary page background on `widiginanjar.com`, essay/note charts, and `@wdwynson` data cards |
| Kertas Teduh (Soft Paper) | `#F2EFE9` | Quiet fills: footer background, pre-harvest chart bands, subtle card placeholders and hover fills |
| Arang Tinta (Charcoal Ink) | `#1C1B18` | Primary body text, headings, `wg` letters in the colophon, primary rules and buttons |
| Batu Hangat (Warm Stone) | `#6B665E` | Captions, dates, reading time, chart axis text, secondary metadata |
| Garis Halus (Hairline) | `#E4DFD7` | Thin borders, dividers, subtle chart gridlines (`#CFC9BE` for bookplate frames and inputs) |
| Bata Terracotta (5% Accent) | `#A64B2A` | Period dot in `wg.`, single key insight in charts, 2.5px pull-quote rule, topic tags, link underline |
| Bata Lembut (Accent Tint) | `#F5EBE6` | Subtle inline link hover highlight and rare callout tint |

- **Alternative cool-ink accent (if a formal navy register is preferred for a specific standalone deck):** **Indigo Tinta Pena (`#1F3A5F`, soft tint `#E8EEF5`)**. Never mix both `#A64B2A` and `#1F3A5F` in the same site or deck; pick one signature accent and keep everything else neutral.
- **The strict 5% accent rule:** Never use the accent colour for full section backgrounds, navigation bars, large primary buttons, or decorative stripes. At least 95% of every non-photo surface stays in `Kertas Hangat`, `Kertas Teduh`, `Arang Tinta`, `Batu Hangat`, and `Garis Halus`.
- **Print and Office paper exception:** Word documents (`.docx`), CVs, and formal printable reports keep `#FFFFFF` as the page canvas so office printers never lay down background toner, while using `#1C1B18` ink, `#6B665E` secondary text, and pure black three-line academic tables.
- **Retired and excluded palettes:** Old forest greens (`#2F6F5E`, `#1F3D33`), brass-on-cream combinations, purple/teal gradients, and red/amber/green traffic-light status badges stay retired. Express status through clear wording, weight, or filled versus outlined markers.
- **Photos stay in full natural colour.** Never apply sepia, colour tints, or permanent grayscale filters to field photos.

## 2. Identity, Colophon, and Calibrated Desktop Layout

### 2.1 The `wg.` Editorial Colophon
- Replaces the solid black app-icon square with an open typographic publisher mark: lowercase **`wg.`** set in `Newsreader` (weight 600, tracking `-0.02em`), with `wg` in `Arang Tinta` (`#1C1B18`) and the trailing period `.` in the 5% accent (`#A64B2A`).
- **Bookplate stamp variant (`favicon.svg`, `apple-touch-icon.png`, `og-home.jpg`, `og-image.png`, note author avatar, and fallback typographic covers in `scripts/make_note_covers.py`):** Set `wg.` centred on `Kertas Hangat` (`#FAF8F5`) inside a crisp hairline border (`#CFC9BE`). Over dark full-bleed hero photos where the desktop nav floats over a dark gradient (`>= 761px`), `wg` renders in `#FFFFFF` and the period `.` renders in `#E58B6B`.
- Used in: top navigation (`21px` on desktop/tablet next to `19px` `Widi Ginanjar`, `17px` on `<= 420px` phones), footer bottom rule (`19px` next to `17px` `Widi Ginanjar`), notes author box, and square favicon/OG assets.
- Never stretch, add drop shadows, or add decorative illustrations.

### 2.2 Name and Navigation
- **Name lockup:** `wg.` followed by `Widi Ginanjar` in `Newsreader` 600 (`19px` desktop/tablet, `15px` narrow mobile), vertically aligned on one shared baseline inside a `1200px` outer grid (`padding: 0 clamp(20px, 4.5vw, 48px)`).
- **Top navigation (`widiginanjar.com`):**
  - Left: `wg.` + `Widi Ginanjar` linking home (`18px` top and bottom padding on desktop `>= 1001px`).
  - Right: `RESEARCH`, `ESSAYS`, `ABOUT`, `SEO CONSULTING` (shortened to `SEO` on narrow phone screens) in `IBM Plex Mono` (`12.5px` on desktop, uppercase, letter-spacing `0.11em` to `0.12em`, `24px` gap), followed by a thin `Garis Halus` vertical divider and email, LinkedIn, and Instagram (`@wdwynson`) icons on desktop (`> 1000px`).
  - Over full-width hero photos on desktop (`>= 761px`), the navigation sits transparently in white over a soft top gradient (`rgba(0,0,0,0.5)` to transparent). On non-photo pages and mobile screens, it sits cleanly on `#FAF8F5`.
- **Footer:** `Kertas Teduh` (`#F2EFE9`) capped at `1200px` inside, with three link columns (`Writing`, `About`, `Contact`), the Buttondown email subscription form (`New essays and field notes by email, in Bahasa Indonesia`), and the `wg.` colophon at the bottom rule.

### 2.3 Homepage, Cards, and Essay Reading Proportions (Calibrated Aeon)
1. **Homepage hero (`.feat`):** Newest essay cover edge-to-edge across the viewport (`min(60vh, 540px)` on desktop so the 3-column essay grid peeks above the fold) with topic label (`IBM Plex Mono` uppercase), Indonesian title (`Newsreader` 600, up to `40px`), and guiding question over a soft bottom gradient.
2. **Article, research, and note hero (`.art-hero`):** `min(66vh, 580px)` on desktop with centered title up to `46px` and documentary photo caption directly below the cover, followed by a `min(1040px, 100%)` reading grid (`>= 1100px`: `240px` left margin holding `.side-bio`, lifted `.side-tldr`, and metadata + `660px` prose column; ending in `.essay-colophon` with a quiet correspondence line, 1-click `Apresiasi` button, and `Salin tautan · WhatsApp` share strip).
3. **Six essays in a 3-column grid** (`max-width: 1200px`, side padding `clamp(20px, 4.5vw, 48px)`, `32px` column gap, `48px` to `56px` row gap; 1 column on phones):
   - `16:9` sharp-cornered cover photo (`1200x630`, real field photography or warm-paper line drawing, never clip-art icons) with subtle `1px` inner border (`rgba(28, 27, 24, 0.08)`).
   - Topic and subtopic tag (`IBM Plex Mono`, `12px`, `Bata Terracotta`), Indonesian title (`Newsreader` 600, `21px`), summary (`Inter`, `15px`), and reading time + essay form (`Inter`, `13.5px`, `Batu Hangat`).
   - Desktop hover transitions the card photo to high-contrast grayscale (`grayscale(1) contrast(1.08)`) and softens the title to `Batu Hangat`.
4. **Plain-English SEO band:** Thin `1px` top rule in `Arang Tinta`, two columns below: plain-language description of occasional search and website reviews on the left, and the three newest `/notes/` entries with monospace dates on the right.

## 3. Typography

### Website and `@wdwynson` Visual Cards
- **`Newsreader` (loaded without optical size axis so large and small headings share one cut):**
  - Site wordmark, essay titles, card titles (`21px`), section headings (`h2` weight 600 at `24px`, `h3` weight 600 at `20px`), pull quotes, `3.4em` opening drop caps, and long-form running article text (`weight 400`, `17.5px`, line-height `1.72` across a `660px` column on desktop; `17px` / `1.65` on mobile).
- **`Inter`:**
  - Card summaries, left-column `.side-bio` and `.side-tldr` notes, figure and photo captions, colophon buttons, and dense comparison tables on web pages.
- **`IBM Plex Mono`:**
  - Navigation links, topic tags, timestamps, chart axis labels, exhibit numbers, and source lines.

### Documents, Reports, CVs, and Slide Decks (Word, PowerPoint, PDF)
- **Headings and Titles:** `Cambria`
- **Body Text, Tables, and Captions:** `Calibri`
- **Rule:** Never embed `Newsreader`, `Inter`, or `IBM Plex Mono` in `.docx` or `.pptx` files sent to external partners, committees, or clients, where missing fonts trigger silent fallback and broken pagination. `Cambria` and `Calibri` ship on every standard Office setup and preserve exact layout fidelity.

## 4. Voice and Editorial Standards

- **Zero long or double dashes anywhere:** Never use em dashes, en dashes, or double hyphens in any essay, report, CV, cover letter, slide deck, website copy, commit message, or chat message. Use periods, commas, colons, or parentheses instead.
- **Talk like a perceptive human, not a meeting room:** Prefer plain everyday words over consultant or NGO buzzwords. Say *"about the same"* rather than *"roughly on par"*; say *"how people search on Google"* rather than *"search engine citability ecosystems"*; avoid defensive clause openers.
- **Strict factual and role precision:** State collaborative authorship accurately (for example, *"co-drafted with consortium partners"* rather than claiming sole authorship of joint studies). Never overstate pending proposals, unconfirmed titles, or technical credentials beyond verified work.
- **Skimmable restraint:** Bold short phrases that carry an actual takeaway, never entire paragraphs or decorative lead-ins on every bullet.
- **Excluded tools in workflows and recommendations:** Do not build brand templates around external drag-and-drop template platforms or legacy newsletter blasts that are not in the stack; keep web assets in clean HTML/CSS/SVG, Python scripts (`matplotlib` / `Pillow`), Office (`Cambria` + `Calibri`), and Buttondown.

### 4.1 Canonical Contact Block
Use this exact block on document covers, closing signatures, CVs, and proposals:
- **Name:** Widi Ginanjar
- **Website:** widiginanjar.com
- **Email:** hello@widiginanjar.com
- **LinkedIn:** linkedin.com/in/widiginanjar
- **Location:** Bali, Indonesia (contact metadata only, never in prose bios)

## 5. Data Visualization and Academic Tables

### 5.1 Editorial Charts (Website Essays, Notes, and `@wdwynson` Cards)
- **Canvas:** `#FAF8F5` background (blending seamlessly into `#FAF8F5` essay and note pages with zero white box border), zero heavy outer frames, zero 3D effects, zero drop shadows.
- **95/5 hierarchy:** Baseline bars, comparison peers, and historical reference lines use `Batu Hangat` (`#6B665E`) or muted stone (`#CFC9BE` / `#B8B2A8`). Only the single finding that answers the chart's headline uses `Bata Terracotta` (`#A64B2A`). When contrasting two extremes (such as `Rp54,0 juta` preserved bamboo versus `Rp7,8 juta` raw bamboo), pair `#A64B2A` on the key insight with `#1C1B18` on the baseline extreme, keeping intermediate points in `#B8B2A8`.
- **Direct labelling:** Label values directly at the end of horizontal bars or key line endpoints so readers do not hunt back and forth to an axis. Always include a concise italic caption or source line underneath.

### 5.2 Academic and Research Report Tables ("Gaya Garut" Three-Line Standard)
For research reports, bioprospecting/ethnobotany studies, policy papers, and Word technical annexes (following the Garut housing study and Pupuan *bambu tabah* report convention):
- **Pure black-and-white three-line (`booktabs`) construction:**
  1. Crisp black top horizontal rule (`1pt`, `#000000` or `#1C1B18`).
  2. Header bottom horizontal rule (`0.75pt` to `1pt`).
  3. Table bottom horizontal rule (`1pt`).
- **Zero visual clutter:** Zero coloured header fills, zero alternating row zebra shading, zero vertical gridlines, and zero inner row borders.
- **Typography and alignment:** `Calibri` (`10pt` to `10.5pt`), bold header row, left-aligned text labels, right-aligned numeric columns with consistent decimal places, bold `Tabel N:` title placed above the top rule, and italic `*Catatan.*` source/methodology note placed directly below the bottom rule.

*(Note: On commercial quotations and client scope proposals in section 7 where scannable fee rows benefit from separation, soft `#F2EFE9` header shading with thin `#E4DFD7` rules remains permitted.)*

## 6. Creator Extension (`Widi Wynson` / `@wdwynson`)

`@wdwynson` does not need loud creator graphics, neon subtitles, or agency carousel templates. Consistency comes from pairing natural video with editorial data inserts:
- **Talking-head videos (TikTok, Reels, Shorts) and 4K walking vlogs (YouTube):** Keep framing natural, conversational, and unforced. Avoid noisy lower-third banners or heavy colour overlays.
- **4:5 Data Cards and Thread/Carousel Inserts (`1080x1350`):**
  - Background: `Kertas Hangat` (`#FAF8F5`) with generous outer margins (`64px` to `80px`).
  - Top eyebrow: `IBM Plex Mono` uppercase topic + dataset size (`RISET KECIL · 83 IKLAN DI 8 KOTA`) in `Batu Hangat` (`#6B665E`).
  - Headline: `Newsreader` 600 in `Arang Tinta` (`#1C1B18`), written as a sharp everyday question or takeaway.
  - Visual focal point: One clean chart or single large callout number highlighted in `Bata Terracotta` (`#A64B2A`).
  - Footer stamp: `wg.` colophon on the left, `@wdwynson · widiginanjar.com` in `IBM Plex Mono` on the right.

## 7. Deck and Document Guardrails (Avoiding the "AI Deck" Look)

- **Backgrounds:** Content slides default to `#FFFFFF` (or `#FAF8F5` on editorial PDF briefs). Reserve full-bleed dark `#1C1B18` strictly for cover and closing slides at most, never on dense findings or comparison slides.
- **No decorative stripes:** Never place an accent underline beneath slide titles, and never add thick coloured left-edge bars on cards. Separate blocks with whitespace, a `1px` `Garis Halus` border, or a quiet `Kertas Teduh` fill.
- **Layout variation on a strict grid:** Keep outer page margins locked across every slide, while varying internal structures (asymmetric 2-column narrative + chart, three-line table + "so what" callout, timeline) so consecutive slides never look stamped from one rigid 3-card mold.
- **Action titles and MECE structure:** Write slide and section headings as concrete conclusions backed by numbers (*"Perbaikan struktur dasar bisa diselesaikan tim internal dalam 2 minggu"* rather than *"Rencana Implementasi"*). Keep category splits mutually exclusive and collectively exhaustive.
- **Word proposal and quotation toolkit:** Build client proposals modularly from Header Block (`PREPARED FOR [CLIENT]`), Executive Summary + Plain-Terms Callout, Current State (`Area | Status` in full sentences), Outcome-Based Objectives, Dependency-Aware Approach, Phase and Pricing Table (ending in a bold right-aligned total with explicit `Note:` lines for scope caveats), Terms and Assumptions, and the Canonical Contact Block (section 4.1).
