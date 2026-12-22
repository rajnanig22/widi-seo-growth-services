# Brand Guide: Widi Ginanjar
Reference doc for keeping colours, fonts, voice, and identity consistent across the website, documents (CV, decks, proposals), and any other external comms. Paste this into a new chat when starting a new document or deck, so Claude (or future-me) doesn't have to rediscover it each time.

**The feel in one line:** humble, smart, classy. Black and white, with real photos as the only colour. Someone who sees it should remember it is Widi's.

## 0. Positioning (how the site introduces me)
- **Who:** community programs and the applied research around them, mostly on sustainability. I write field notes and essays in Bahasa Indonesia. On the side, I help organisations get found on Google and in AI answers.
- **Homepage leads with the work, not with me.** The newest essay is the first thing on the page (see §2.4). No name headline (the name is already in the nav), no portrait, no tagline.
- **Say what I do, not what I am.** No self-given titles ("community researcher", "expert"), no slogans that try to sound deep, no bragging numbers on the homepage.
- **Every line must be true today.** If a sentence describes writing I haven't published yet, it doesn't go on the site.
- **Language:** the site frame (nav, homepage, services) is in English. Essays are in Bahasa Indonesia, and their titles stay in Indonesian everywhere. One exception: /services/konsultan-seo-bali.html is a service page in Bahasa Indonesia for local search in Bali (nav stays in English).
- **No hometown or location in the bio or in the essay signature.** Location appears only in the footer contact details, structured data, and the SEO service pages (/services/ and /services/hospitality.html mention Bali for local search).
- **My photo appears only on the About page.** Nowhere else on the site: not the homepage, not the nav, not the author box under notes (that uses the `wg` mark, §2.1).

## 1. Colours
Black and white for everything the site draws itself. Colour comes only from photos.

| Name | Hex | Use |
|---|---|---|
| Hitam (black) | `#111111` | Text, headings, the `wg` mark, buttons, footer background, title slides |
| Abu (grey) | `#6B6B6B` | Captions, dates, reading time, secondary text |
| Garis (line) | `#E4E4E4` | Borders, dividers, table lines |
| Abu muda (light grey) | `#F2F2F2` | Quiet fills: callouts, table headers, hover |
| Putih (white) | `#FFFFFF` | Page and slide background |

- **No brand colour.** The old greens (`#2F6F5E`, `#E7F0EB`, `#1F3D33` and family) and the cream background (`#FAFAF7`) are retired. Don't bring them back, and don't add a new accent "just for links".
- **No AI-typical colours:** no green or brass on cream, no purple gradients, no teal highlights.
- **Status colours** (done, pending, critical): don't reach for red, amber or green. Use weight, wording, or a filled versus outlined marker in black.
- **Photos stay in full colour.** Never put a grayscale or tint filter on a photo to match the palette. The black and white frame is what makes the photos stand out.
- **Illustrations** made for the site (covers, inline drawings) are black and white or grey, so they sit with the frame instead of competing with photos.

## 2. Identity
### 2.1 The `wg` mark
- Lowercase **wg**, no dot, no line drawings, no animal, no contour lines.
- Set in Newsreader, weight 600, white on a black (`Hitam`) rounded square. Corner radius about 18% of the square's width.
- Used in: the nav (left of the name), the author box under notes, the favicon, and the essay-end signature.
- Clear space around it at least half the square's width. Minimum size 16px on screen.
- Don't stretch, recolour, outline, or put it on a photo.

### 2.2 Name
- The name is set in Newsreader, weight 600, next to the `wg` mark, both vertically centred on one line.
- **No tagline** under or next to the name, anywhere.

### 2.3 Nav
- Left: `wg` mark plus "Widi Ginanjar", linking home.
- Right: Research, Essays, About, SEO Consulting, in IBM Plex Mono, uppercase, letter-spaced, black. Then a thin `Garis` divider and the email, LinkedIn, and Instagram icons in black.
- From 1000px down, the social icons are hidden in the nav (they stay in the footer). On phones "SEO Consulting" shortens to "SEO".
- No border under the nav. White background, except on pages that open with a full-width photo (homepage, essays and case studies with a cover): from 761px up the nav sits on the photo in white, with a soft dark gradient behind it, like Aeon.
- Footer: light grey (#F4F4F4) with three link columns (Writing, About, Contact) and the `wg` mark with the name at the bottom.
- SEO pages (Services, service pages, SEO notes) follow the same layout as essays and research: photo header with the title on it, the side column on the left for notes, More notes at the end, and the call to action as one line under a black rule. Homepage `<title>` is just the name.

### 2.4 Homepage
In order, top to bottom:
1. **Hero: the newest essay.** Its cover photo, edge to edge across the whole window (about 60vh up to 540px on desktop so the card row below peeks into view; essays and research heroes sit at about 66vh up to 580px with titles up to 46px), with the essay label, the Indonesian title (white, Newsreader 600, up to 40px on the homepage), and its guiding question over a soft dark gradient at the bottom. If a cover is too light for white text, the title goes under the photo instead.
2. **Six more essays** in a grid of three columns (one column on phones): cover, label, title, one-line English summary, reading time and language. Then "All essays" at the bottom right.
3. **SEO consulting and SEO notes** under a thin black rule, in two columns: the one-sentence offer with its link on the left, the three newest notes on the right. No boxes.
4. Light grey footer with link columns.

### 2.5 Essay cards (the Aeon proportions)
- The cards line up with the nav: the same page margins as every other page (the `wrap`, at most 1200px, side padding 20 to 48px), so the `wg` mark never moves between pages. 3 columns, 28px between columns, 44px between rows.
- Cover 16:9, square corners, no shadow. A hairline inner edge (black at 8%) so white illustrations don't melt into the page.
- Label (IBM Plex Mono, 12px, sentence case, black), title (Newsreader 600, 21px on desktop, 25px on single-column mobile), summary (Inter 15px on desktop, 17px on mobile, black), then reading time and language (Inter 13.5px on desktop, 16px on mobile, `Abu`). The publish date lives on the essay page and the Essays page, not on the card.

- On hover (computer only), a card's cover turns black and white and its title fades to grey. Same on the Essays, Research, Notes and Services lists.
- Hero photos (homepage and case studies) start blurred and sharpen once loaded, unless the reader asked for reduced motion.
- Every essay ends with **Baca juga**: three more essays, same tag first, in the same card style.

### 2.6 Covers and photos
- Essay covers: 1200x630, landscape, saved in `writing/img/`. A real photo is best. A black and white illustration is fine. An icon graphic (little people, chart icons, coloured symbols) is not.
- For the hero, the bottom middle of the cover should be calm enough to carry a white title.
- Inline essay photos: 4:5 crop, around 900px wide, under about 300 KB.

## 3. Fonts
**Website:**
- Headings and titles: `Newsreader`, 600 for titles and the name, 500 for list titles (SEO notes). Load it without the optical size axis (`family=Newsreader:ital,wght@...`), so large and small titles look like one font.
- **The rule (like Aeon): article text in Newsreader, side notes and short text in Inter.**
- Newsreader: titles, card titles, section headings (h2 600 at 24px, h3 600 at 20px), pull quotes, drop caps, and the running text of essays, research case studies, About, SEO notes and service pages (400, 17.5px, line height 1.72 in a 660px column on desktop; 17px on phones).
- Inter: side notes (the left column on articles), card summaries, intros under page titles, captions, meta lines, buttons.
- Labels, nav, tags, dates in lists: `IBM Plex Mono`

**Documents (Word, PowerPoint, PDF): use safe Office-installed fonts instead:**
- Headings: `Cambria`
- Body: `Calibri`

Reason: Newsreader, Inter and IBM Plex Mono aren't guaranteed to be installed on whoever opens the document (for example a client's laptop), so PowerPoint or Word would silently substitute a random font and possibly break layout. Cambria and Calibri ship with every Office install and render the same everywhere. Never use the web fonts in a .docx, .pptx or .pdf deliverable.

## 4. Voice
See `writing_guide.md` for full writing rules. Key ones that also apply to decks/documents, not just notes articles:
- **Never use em dashes or double-hyphen (`--`) as a substitute for them, in any document, deck, or chat response.** Use periods, commas, colons, or parentheses instead.
- Plain, direct phrasing over native-flavored idiom (see WRITING_GUIDE #2)
- Bold key phrases/sentences for skimmability, not entire paragraphs
- Never overstate a role, title, or relationship that hasn't been confirmed (e.g. don't write "leads X" when it's still a proposal, don't assume a claimed title/collaboration is more definite than it actually is)

## 4.5 Canonical Contact Block
Use this exact block wherever a document needs identity or contact info: cover pages, footers, closing signatures, email signatures. Update this section first if any of it changes, don't let individual documents drift from what's live on the site.
- **Name:** Widi Ginanjar
- **Website:** widiginanjar.com
- **Email:** hello@widiginanjar.com
- **LinkedIn:** linkedin.com/in/widiginanjar
- **Location:** Bali, Indonesia (contact details only, never in a bio)

No tagline. On SEO client documents (proposals, audits, quotations), the document title already says what the work is, so no line under the name is needed. Place the `wg` mark, name, website and email together on a document's cover, and repeat name and website in the closing signature. Don't link to superseded profiles (for example old Notion portfolio links).

## 5. Deck/Document Design Guardrails (avoid the "AI deck" look)
These aren't stylistic nice-to-haves, they're the specific tells that make a deck or document read as generated rather than designed. Check every deliverable against this list before sending, but judgment beats mechanical compliance, if a rule below doesn't fit the specific piece, override it deliberately rather than following it blindly.

**Backgrounds**
- A full-bleed black background (`Hitam`) is reserved for title and closing slides only, maximum. Never use it on a content-heavy slide (findings, roadmap, comparisons), that's the single biggest "AI deck" tell.
- Content slides default to white (`Putih`). Dark should feel like the exception, not the base.
- Never default to cream or beige (`F5F5DC`, `FAF0E6`, `FAFAF7`, etc.) when no background is specified. Use `Putih` (`#FFFFFF`).

**Structure**
- Never put an accent line or underline directly beneath a title. Never add a decorative color bar or accent stripe (header bar, vertical sidebar, edge stripe on a card). If a card needs separation, use a thin `Garis` border or a `Abu muda` fill, not an edge stripe or a shadow.
- Don't repeat the identical layout on every slide (same grid of cards, same icon-in-circle pattern every time). Vary between cards, two-column, stat callouts, and timeline/process layouts across a deck.
- Black and white carry the slide. Colour comes from photos, or from one highlighted element at most.

**Text**
- Left-align body text and lists. Center only titles.
- Bold titles need real size contrast against body (titles 26-36pt+, body 10-12pt), don't let them sit close in size.
- Every card needs breathing room between its label/title and its body text, don't let fixed box heights create a visible gap where text ends early. Size text boxes to content, not to a round number.

**Icons and shapes**
- Don't put every single item in a generic icon-in-circle. Vary between numbers, letters, or no icon at all across a deck.
- Rounded corners + drop shadow on every single box reads as templated. Mix in sharp corners or borderless cards for variety.
- Skip connector arrows between items when the sequence is already clear from numbering or labels, arrows between every step is a generative-flow-diagram tell.

**Symmetry**
- Rule-of-3 columns for everything is a recognizable pattern. Let content dictate the split, sometimes 2 items or an asymmetric 1-big-plus-3-small layout reads more intentional.
- Perfectly uniform spacing everywhere can look suspicious. Real design has small deliberate variation for hierarchy, not machine-perfect regularity.

**Content**
- No generic claims ("innovative solution," "boost efficiency") without a number or specific example backing it up. Specific data is both more convincing and harder to mistake for a template.
- No placeholder-looking content: suspiciously round numbers (100%, 10x), generic example names, anything that reads like a filled-in template field.
- No generic openers ("Di era digital yang serba cepat ini...") or stacked formal transitions ("selain itu", "lebih lanjut", "dengan demikian") back to back.
- Don't bold random words for "emphasis" without a clear reason that specific word carries the point.

**Before sending**
- Would this slide still make sense stripped of icons and colors, just the words? If the words are generic, the design is doing work the content should be doing.
- Zoom out and squint: does one slide look identical in shape to the slide before it? If yes, change the layout.
- 3-second test: if someone can tell it's AI-made in the first 3 seconds, it's usually because it's too uniform and symmetric, not because it's messy. Good human design has small intentional imperfection.

## 6. McKinsey-Style Conventions (structure, keep the brand palette)
Adopt the discipline of consulting-style decks and documents where it earns its place, but every colour reference below maps to §1, never introduce new colours for this. These are habits of mind, not a checklist to tick off on every single deliverable, a short internal update doesn't need a storyline and an exhibit number.

- **Action titles.** The slide or section title states the takeaway, not the topic, when the content supports it. Not "Rencana" but "Perbaikan dasar bisa dikerjakan tim internal dalam 2 minggu tanpa biaya tambahan." Read all the titles in sequence, they should form one argument (the storyline).
- **MECE breakdowns.** Any framework, pillar list, or category split should be mutually exclusive and collectively exhaustive, no overlap, nothing missing.
- **Minimal colour, one highlight for the insight.** `Abu` and `Garis` as the neutral base across charts and tables, `Hitam` used only to highlight the single most important bar, number, or row. No brand colour is spread around for decoration.
- **Functional charts and tables, not decorative ones.** Horizontal bar, waterfall, 2x2 matrix, process flow, status table, chosen because the shape fits the data, not to look more "designed."
- **"So what" callout.** Dense sections benefit from one short line stating the insight directly ("Domain Rating 0,1 means zero authority, starting from zero"), use it where it adds clarity, not as a mandatory box on every section.
- **Source line + exhibit number.** Useful on longer, more formal data-heavy documents. Skip it on shorter or more casual pieces where it would feel like empty formality.
- **Strict grid alignment.** Every element aligns to the same margins and grid across all slides/pages, don't let alignment drift. This is separate from and compatible with the layout variation in §5, vary the layout type, not the grid discipline.

## 7. Word Document Toolkit: Proposals & Quotations
This is a toolkit, not a fixed skeleton. It's built from what worked in the Cothink proposal/quotation, but the actual best version of any given document depends on the client, the scope, and what needs emphasis, so treat every section below as available, not mandatory. Merge two sections when they're thin enough to share space, drop a section that doesn't apply, reorder if the story reads better differently, add something not listed here if the situation calls for it. Palette from §1, fonts from §3 (Cambria headings, Calibri body), guardrails from §5, McKinsey conventions from §6 apply wherever they fit.

**Header block**
Small caps eyebrow (`PREPARED FOR [CLIENT NAME]`), document title, a one-line subtitle naming the actual deliverable (not a generic label), prepared-by line from the canonical contact block (§4.5), and a validity/currency line if the quote has a shelf life.

**Executive summary + plain-terms callout**
One paragraph on the situation and the cost structure, in prose. Follow with a short `Abu muda` callout that states the "so what" in plain language. Worth including on almost anything with a price attached, since it's the paragraph a busy client actually reads.

**Current state**
A two-column table (Area | Status) works well when there's a clear before-state to diagnose. Skip it if there's no real "current state" to describe, e.g. a brand-new engagement with nothing to audit yet. Status should read as a full sentence, specific rather than a red/amber label.

**Objectives & success criteria**
Bullets stated as outcomes, not tasks, closing with a concrete "Success looks like:" line. Useful whenever the client needs to know how they'll judge whether it worked, not needed for very short, transactional documents.

**Approach (pillars)**
Name a framework only if there's a real MECE structure to name, don't force a "Four Pillars" label onto something that's really just three sequential steps. State explicitly if the order is dependency-driven.

**Phase / pricing table**
The core of a quotation. Columns adapt to what's actually being split out, Pillar / Research & Recs / Applied By / Fee worked for Cothink because work was split between Widi and their team, a different engagement might just need Deliverable / Fee. Always end with a bold, right-aligned total row. Any caveat that changes scope or timing gets its own explicit `Note:` line rather than buried in a bullet.

**Timeline**
A When / What Happens table earns its place when there are real dependencies or waiting periods worth flagging (e.g. waiting on client's hosting access). For a fast, self-contained engagement, a single sentence on turnaround may say more than a table.

**Optional/recurring work**
Same table logic as the main phase table, framed as a package with a quarterly or monthly fee. Only needed if there's a genuine ongoing component being proposed.

**Terms & assumptions**
Bullets stating concrete conditions (payment split and timing, what has to be true for the estimate to hold), not boilerplate legal language. Nearly always worth including, cheap to add and prevents disputes later.

**Closing**
Canonical contact block (§4.5), no extra sign-off flourish needed.

**Table styling, when tables are used:**
Header row `Abu muda` background with bold `Hitam` text. Alternate `Putih` and `Abu muda` row shading on long tables, all `Putih` is fine on short ones. Thin `Garis` borders, never heavy black grid lines. Right-align purely numeric columns.

## 8. Where this has been applied so far
- Website (widiginanjar.com): source of truth for the palette, web fonts, and canonical contact info
- Homepage, two-door version (Oct 2026): name headline, Writing door with own field photo, SEO door with a small search-result illustration, newest essays fill in automatically. SEO content lives at /services/
- Link preview image (og-home.jpg, Dec 2026): the lowercase `wg` mark in white Newsreader, centred on solid #111, nothing else (like Aeon's own preview). The app shows the page title, description and domain under it. Used by the homepage, Book, Essays, SEO Notes, SEO Consulting, Research, and essays without a cover. Essays, notes, research and service pages with their own cover use that cover
- CV / cover letters (docx): Cambria + Calibri, ink/accent colors only, no dark sections
- Cothink proposal deck (pptx): full palette including dark-mode extension, Cambria + Calibri
- Cothink proposal & quotation (docx): Cambria + Calibri, ink/accent/accent-soft only, canonical contact block on cover and closing, source of the §7 toolkit
- TEB pitch deck (pptx): full palette including dark-mode extension, Cambria + Calibri, no em dashes anywhere in copy
- SAH audit/strategy deck (pptx): full palette, dark background limited to title slide only after content slides read as too "AI-generated" in dark green, Cambria + Calibri
- Visual rebrand (Dec 2026): black and white frame with colour photos, Newsreader, Inter and IBM Plex Mono, lowercase `wg` mark, no tagline, portrait only on About, homepage led by the newest essay with Aeon-style cards. Replaces the green and cream palette, the IBM Plex Serif and Sans fonts, the name headline, and the two-door homepage. Earlier documents above keep their old palette; new ones follow §1.
