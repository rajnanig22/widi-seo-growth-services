---
title: "My SEO Portfolio's Title Tag Said \"Notion\" for Two Weeks"
seo_title: "My Title Tag Said \"Notion\" for Two Weeks"
description: "I built a portfolio to sell SEO audits. Its own title tag was generic platform branding the whole time. A lesson in checking your own site first."
tag: "practice notes"
date: 2026-07-16
slug: "my-own-title-tag-said-notion"
sources:
  - title: "Meta Title and Description Tags in SEO: Best Practices"
    url: "https://seranking.com/blog/title-tags-and-meta-descriptions-in-seo/"
    publisher: "SE Ranking"
image_caption: "Close-up of a glowing laptop screen in a dark room. Photo via Unsplash."
---

I built my portfolio the fast way: a Notion page, shared publicly, five sub-pages for five audiences. It looked clean. Anonymised case studies, a clear CTA, the whole thing done in an afternoon. I linked it everywhere: LinkedIn, email signature, client pitches.

Two weeks in, I did something I tell clients to do on day one: I checked what the raw page actually looked like to something that isn't a browser. Not "does it look good when I open it." What does a crawler, or an AI system that doesn't run JavaScript, actually see.

The title tag said "Notion." The meta description was Notion's own generic product copy: something about teams and agents working together. Nothing about me, nothing about SEO, nothing about the actual content sitting one click away.

## How this actually happens

Notion's public share links render the real page fine in a browser, because your browser runs the JavaScript that builds it. But the raw HTML shell, the version any tool that doesn't execute JavaScript pulls first, ships with Notion's own default metadata. Mine had been sitting there the entire time I was sending the link to people, confident it represented me.

This isn't a rare mistake. [Analysis of 40,000 sites by SE Ranking](https://seranking.com/blog/title-tags-and-meta-descriptions-in-seo/) found that 71% had an empty or missing meta description, and nearly two-thirds had duplicate title tags. Generic or missing metadata isn't an edge case. It's closer to the default state of the average website, mine included, until someone actually checks.

<figure>
  <svg viewBox="0 0 600 170" xmlns="http://www.w3.org/2000/svg">
    <text x="0" y="20" font-family="IBM Plex Mono, monospace" font-size="11" fill="#57534E">what a non-rendering crawler actually saw</text>
    <rect x="0" y="35" width="600" height="50" rx="6" fill="#FDFCFB" stroke="#E6E2DA" stroke-width="1.5"/>
    <text x="16" y="55" font-family="IBM Plex Mono, monospace" font-size="12" fill="#111110">&lt;title&gt;</text>
    <text x="80" y="55" font-family="Inter, sans-serif" font-size="12" fill="#111110">Notion</text>
    <text x="16" y="73" font-family="IBM Plex Mono, monospace" font-size="11" fill="#57534E">Notion's own generic product description, unrelated to my content</text>
    <rect x="0" y="100" width="600" height="50" rx="6" fill="#F5F2EC" stroke="#111110" stroke-width="1.5"/>
    <text x="16" y="120" font-family="IBM Plex Mono, monospace" font-size="12" fill="#111110">&lt;title&gt;</text>
    <text x="80" y="120" font-family="Inter, sans-serif" font-size="12" font-weight="600" fill="#111110">Widi Ginanjar | SEO Consulting</text>
    <text x="16" y="138" font-family="IBM Plex Mono, monospace" font-size="11" fill="#111110">specific, accurate, written for this page and no other</text>
  </svg>
  <figcaption>Same content, two very different first impressions to anything that doesn't run JavaScript</figcaption>
</figure>

## The fix, and the more useful lesson

The fix itself was straightforward: move the front door of the portfolio to a plain static HTML page I fully control, with hand-written title tags, meta descriptions, and structured data. That's what this site is now. At first I kept the detailed notes on Notion before moving everything onto this site, while making sure the front door crawlers actually see was one I built by hand.

The more useful lesson is the order I did things in. I'd been telling myself the portfolio was "done" because it looked right in a browser. I hadn't checked what it looked like to anything else. That's an easy mistake to make precisely because it's invisible from the inside: everything about the experience of visiting your own site feels fine, right up until you look at it the way a machine does.

I'd been about to pitch AI-citability audits to clients while my own site's raw metadata said "Notion." If I hadn't caught it, that's not a hypothetical embarrassment, that's the exact failure I'd be auditing someone else for.

<div class="cta-box">
  <p><strong>Curious what search crawlers and AI tools see when they read your pages without JavaScript?</strong></p>
  <p class="cta-detail">Send the URL and a short note to <a href="mailto:hello@widiginanjar.com" onclick="gtag('event','contact_click',{'method':'email','location':'notes_cta'});">hello@widiginanjar.com</a>, or see <a href="/services/">how I approach search diagnostics</a>.</p>
</div>
