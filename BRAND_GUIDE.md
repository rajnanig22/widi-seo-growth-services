# Brand Guide: Widi Ginanjar (v2, Crisp Editorial Field Notebook)

Reference document for keeping colours, typography, voice, tables, and visual identity consistent across `widiginanjar.com`, research reports and CVs (Word, PowerPoint, PDF), and `@wdwynson` public data visuals. Paste this guide into a new chat when starting a document, deck, or visual asset so every output stays grounded in one system.

**The feel in one line:** humble, sharp, crystal-clear. Crisp gallery ivory paper (`#FDFCFB`) paired with warm soft paper (`#F5F2EC`), deep obsidian-charcoal ink (`#111110`), full-colour field photography with zero grey fog filters, optical-size `Newsreader` display serifs, and one restrained 5% signature accent (`#A63A22`) reserved strictly for the `wg.` colophon and key data insights.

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

## 1. Colours (95% Crisp Gallery Monochrome + 5% Editorial Accent)

Website pages and essay/note charts sit on crisp gallery ivory (`#FDFCFB`) rather than yellowish cream or cold blue-white, preserving a clean white point so full-colour field photos and bold black serifs look razor-sharp while warm soft paper (`#F5F2EC` / `#FAF8F5`) anchors the footer, callout blocks, and `wg.` bookplate stamp.

| Name | Hex | Role and Usage |
| :--- | :--- | :--- |
| Gading Bening (Crisp Gallery Ivory) | `#FDFCFB` | Primary page and chart canvas across `widiginanjar.com` |
| Kertas Teduh (Soft Warm Paper) | `#F5F2EC` | Quiet fills: footer background, pre-harvest chart bands, subtle card placeholders (`#FAF8F5` on `[wg.]` bookplate stamp) |
| Tinta Pekat (Deep Charcoal Ink) | `#111110` | Primary body text, bold display headings, `wg` letters in the colophon, primary rules and buttons |
| Batu Tajam (Crisp Stone) | `#57534E` | Captions, dates, reading time, chart axis text, secondary metadata |
| Garis Halus (Hairline) | `#E6E2DA` | Thin borders, dividers, subtle chart gridlines (`#CFC9BE` for bookplate frames and inputs) |
| Bata Editorial (5% Accent) | `#A63A22` | Period dot in `wg.`, single key insight in charts, 2.5px pull-quote rule, bookmark card tags, link underline |
| Bata Lembut (Accent Tint) | `#F7ECE8` | Subtle inline link hover highlight and rare callout tint |

- **The strict 5% accent rule:** Never use `#A63A22` for full section backgrounds, navigation bars, large primary buttons, or decorative stripes. At least 95% of every non-photo surface stays in `Gading Bening`, `Kertas Teduh`, `Tinta Pekat`, `Batu Tajam`, and `Garis Halus`.
- **Print and Office paper exception:** Word documents (`.docx`), CVs, and formal printable reports keep `#FFFFFF` as the page canvas so office printers never lay down background toner, while using `#111110` ink, `#57534E` secondary text, and pure black three-line academic tables.
- **Retired and excluded palettes:** Old forest greens (`#2F6F5E`, `#1F3D33`), brass-on-cream combinations, purple/teal gradients, and red/amber/green traffic-light status badges stay retired.
- **Photos stay in 100% crystal-clear natural colour.** Never apply full-image darkening (`brightness(0.5)`), desaturation (`saturate(0.9)`), sepia, or colour tints to field photos. Protect white hero headlines solely with localized top/bottom gradient scrims behind the text.

## 2. Identity, Colophon, and Calibrated Desktop Layout

### 2.1 The `wg.` Editorial Colophon
- Open typographic publisher mark: lowercase **`wg.`** set in `Newsreader` (weight 700, optical sizing auto, tracking `-0.02em`), with `wg` in `Tinta Pekat` (`#111110`) and the trailing period `.` in `Bata Editorial` (`#A63A22`).
- **Bookplate stamp variant (`favicon.svg`, `apple-touch-icon.png`, `og-home.jpg`, `og-image.png`, note author avatar, and fallback typographic covers in `scripts/make_note_covers.py`):** Set `wg.` centred on warm archival paper (`#FAF8F5`) inside a crisp hairline border (`#CFC9BE`). Over dark full-width hero photos where the desktop nav floats over a top scrim (`>= 761px`), `wg` renders in `#FFFFFF` and the period `.` renders in `#E88468`.
- Used in: top navigation (`21px` on desktop/tablet next to `19px` `Widi Ginanjar`, `17px` on `<= 420px` phones), footer bottom rule (`19px` next to `17px` `Widi Ginanjar`), notes author box, and square favicon/OG assets.

### 2.2 Name and Navigation
- **Name lockup:** `wg.` followed by `Widi Ginanjar` in `Newsreader` (`19px` desktop/tablet, `15px` narrow mobile), vertically aligned on one shared baseline inside a `1200px` outer grid (`padding: 0 clamp(20px, 4.5vw, 48px)`).
- **Top navigation (`widiginanjar.com`):**
  - Left: `wg.` + `Widi Ginanjar` linking home (`18px` top and bottom padding on desktop `>= 1001px`).
  - Right: `RESEARCH`, `ESSAYS`, `ABOUT`, `SEO CONSULTING` (shortened to `SEO` on narrow phone screens) in `IBM Plex Mono` (`12.5px` on desktop, uppercase, letter-spacing `0.11em` to `0.12em`, `24px` gap), followed by a thin vertical divider and email, LinkedIn, and Instagram (`@wdwynson`) icons on desktop (`> 1000px`).
  - Over full-width hero photos on desktop (`>= 761px`), the navigation sits transparently in white over a soft `140px` top gradient. On non-photo pages and mobile screens, it sits cleanly on `#FDFCFB`.
- **Footer:** `Kertas Teduh` (`#F5F2EC`) capped at `1200px` inside, with three link columns (`Writing`, `About`, `Contact`), the Buttondown email subscription form (`New essays and field notes by email, in Bahasa Indonesia`), and the `wg.` colophon at the bottom rule.

### 2.3 Full-Width Crystal-Clear Heroes, Cards, and Reading Proportions
1. **Homepage hero (`.feat`):** Full-width `100vw` edge-to-edge cover (`min(60vh, 540px)` on desktop so the 3-column essay grid peeks above the fold) at 100% photo clarity (`contrast(1.04) saturate(1.04)`) with topic label (`IBM Plex Mono` uppercase), bold Indonesian title (`Newsreader` 700 optical display, up to `44px`), and guiding question over a localized bottom scrim.
2. **Article, research, and note hero (`.art-hero`):** Full-width `100vw` cover at `min(66vh, 580px)` on desktop with 100% photo clarity, centered bold title up to `46px`, and documentary photo caption directly below the cover, followed by a `min(1040px, 100%)` reading grid (`>= 1100px`: `240px` left margin holding `.side-bio`, lifted `.side-tldr`, and metadata + `660px` prose column; ending in `.essay-colophon` with a quiet correspondence line, 1-click `Apresiasi` button, and `Salin tautan · WhatsApp` share strip).
3. **Six essays in a 3-column grid** (`max-width: 1200px`, side padding `clamp(20px, 4.5vw, 48px)`, `28px` to `32px` column gap, `44px` to `48px` row gap; 1 column on phones):
   - `16:9` sharp-cornered cover photo (`1200x630`, real field photography or clean line illustration, never clip-art icons) with ultra-light `1px` inner border (`rgba(17, 17, 16, 0.04)`).
   - Sentence-case bookmark tag (`IBM Plex Mono`, `12px`, `Bata Editorial` `#A63A22` with outline bookmark icon, e.g. `Environment / Bamboo & agroforestry`), bold title (`Newsreader` 700 optical display, `22px`, `-0.018em` tracking), crisp summary (`Inter`, `15px`, `#242320`), and reading time + essay form (`Inter`, `13.5px`, `Batu Tajam`).
   - Desktop hover transitions the card photo to high-contrast grayscale (`grayscale(1) contrast(1.08)`) and softens the title to `Batu Tajam`.

## 3. Typography

### Website and `@wdwynson` Visual Cards
- **`Newsreader` (loaded WITH full optical size axis `opsz 6..72`, `font-optical-sizing: auto`):**
  - Display optical cuts (`weight 700`, tight `-0.018em` to `-0.02em` tracking) on hero headlines, card titles (`22px`), `wg.` colophon, and `3.4em` opening drop caps; `weight 600` on section headings (`h2` at `24px`, `h3` at `20px`); text optical cut (`weight 400`, `17.5px`, line-height `1.72` across a `660px` column on desktop; `17px` / `1.65` on mobile) on running prose.
- **`Inter`:**
  - Card summaries, left-column `.side-bio` and `.side-tldr` notes, figure and photo captions, colophon buttons, and dense comparison tables on web pages.
- **`IBM Plex Mono`:**
  - Navigation links, sentence-case bookmark topic tags, timestamps, chart axis labels, exhibit numbers, and source lines.

### Documents, Reports, CVs, and Slide Decks (Word, PowerPoint, PDF)
- **Headings and Titles:** `Cambria`
- **Body Text, Tables, and Captions:** `Calibri`
- **Rule:** Never embed `Newsreader`, `Inter`, or `IBM Plex Mono` in `.docx` or `.pptx` files sent to external partners, committees, or clients. `Cambria` and `Calibri` ship on every standard Office setup and preserve exact layout fidelity.

## 4. Voice and Editorial Standards

- **Zero long or double dashes anywhere:** Never use em dashes, en dashes, or double hyphens in any essay, report, CV, cover letter, slide deck, website copy, commit message, or chat message. Use periods, commas, colons, or parentheses instead.
- **Talk like a perceptive human, not a meeting room:** Prefer plain everyday words over consultant or NGO buzzwords.
- **Strict factual and role precision:** State collaborative authorship accurately (for example, *"co-drafted with consortium partners"* rather than claiming sole authorship of joint studies). Never overstate pending proposals, unconfirmed titles, or technical credentials beyond verified work.
- **Skimmable restraint:** Bold short phrases that carry an actual takeaway, never entire paragraphs or decorative lead-ins on every bullet.
- **Excluded tools in workflows and recommendations:** Keep web assets in clean HTML/CSS/SVG, Python scripts (`matplotlib` / `Pillow`), Office (`Cambria` + `Calibri`), and Buttondown.

### 4.1 Canonical Contact Block
- **Name:** Widi Ginanjar
- **Website:** widiginanjar.com
- **Email:** hello@widiginanjar.com
- **LinkedIn:** linkedin.com/in/widiginanjar
- **Location:** Bali, Indonesia (contact metadata only, never in prose bios)

## 5. Data Visualization and Academic Tables

### 5.1 Editorial Charts (Website Essays, Notes, and `@wdwynson` Cards)
- **Canvas:** `#FDFCFB` background (blending seamlessly into `#FDFCFB` essay and note pages with zero box border; `#FAF8F5` optional on standalone social carousel cards), zero heavy outer frames, zero 3D effects, zero drop shadows.
- **95/5 hierarchy:** Baseline bars, comparison peers, and historical reference lines use `Batu Tajam` (`#57534E`) or muted stone (`#CFC9BE` / `#B8B2A8`). Only the single finding that answers the chart's headline uses `Bata Editorial` (`#A63A22`). When contrasting two extremes (such as `Rp54,0 juta` preserved bamboo versus `Rp7,8 juta` raw bamboo), pair `#A63A22` on the key insight with `#111110` on the baseline extreme, keeping intermediate points in `#B8B2A8`.
- **Direct labelling:** Label values directly at the end of horizontal bars or key line endpoints so readers do not hunt back and forth to an axis.

### 5.2 Academic and Research Report Tables ("Gaya Garut" Three-Line Standard)
- **Pure black-and-white three-line (`booktabs`) construction:** `1pt` top rule, `0.75pt` to `1pt` header bottom rule, `1pt` table bottom rule; zero coloured header fills, zero zebra shading, zero vertical gridlines; `Calibri` `10pt` to `10.5pt`, bold `Tabel N:` title above, italic `*Catatan.*` below.

## 6. Creator Extension (`Widi Wynson` / `@wdwynson`)

- **Talking-head videos and 4K walking vlogs:** Keep framing natural, conversational, and unforced without heavy colour overlays.
- **4:5 Data Cards (`1080x1350`):** `#FDFCFB` or `#FAF8F5` canvas with `64px` to `80px` outer margins, `IBM Plex Mono` eyebrow in `#57534E`, `Newsreader` 700 optical display headline in `#111110`, single focal insight in `#A63A22`, and `wg.` + `@wdwynson · widiginanjar.com` footer stamp.

## 7. Deck and Document Guardrails (Avoiding the "AI Deck" Look)

- **Backgrounds:** Content slides default to `#FFFFFF` (or `#FDFCFB` on editorial PDF briefs). Reserve dark `#111110` strictly for cover and closing slides at most.
- **No decorative stripes:** Separate blocks with whitespace, a `1px` `Garis Halus` border, or a quiet `Kertas Teduh` fill.
- **Action titles and MECE structure:** Write slide and section headings as concrete conclusions backed by numbers, keeping category splits mutually exclusive and collectively exhaustive.
