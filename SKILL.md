---
name: social-content-calendar
description: Plan a month of social media content in one go - content pillars, a posting schedule per platform, every post written with a hook, caption, call to action, hashtags and a visual brief, checked against each platform's limits (X, LinkedIn, Instagram, TikTok, Facebook, Threads, Bluesky, YouTube Shorts, Pinterest), then exported as a CSV, a calendar file for Google/Outlook/Apple Calendar and a printable month view. Use when the user wants a content calendar, a posting plan, 30 days of posts, or help being consistent on social media for a brand, business or personal profile.
---

# 30-day social media content calendar

Output: a month of ready-to-post content the user can schedule in an afternoon.
Script: `scripts/calendar_tool.py` (Python 3.8+, standard library only).

## 1. Brief

Ask (or read from what they shared - website, old posts, profile):
- Who they are and what they sell; who the audience is; the one action they want (DM, sign-up, buy, follow).
- Platforms and realistic frequency (default: LinkedIn 3/week, Instagram 3/week, X 5/week,
  TikTok/Shorts 3/week). Fewer good posts beat daily filler - say so.
- Start date, time zone, posting times they can manage, and anything fixed (launches, sales, holidays).
- 3-5 of their past posts, to match their voice. If none, agree a voice in 3 adjectives.

## 2. Pillars and mix

Define 3-5 content pillars from their business (e.g. *tips*, *behind the scenes*, *proof/results*,
*opinions*, *offer*). Default mix: 40% teach, 25% proof/stories, 20% personal/opinion, 15% offer.
Plan the month as a table first (date, platform, pillar, format, topic) and get a quick OK.

## 3. Write every post

For each post: `hook` (first line; makes the target reader stop - a number, a mistake, a bold
opinion, a before/after; must fit before the "more" cut-off), `caption` (one idea, short lines,
platform-native: LinkedIn spaced text, X tight, Instagram/TikTok support the visual), `cta`
(one ask), `hashtags` (Instagram max 5; LinkedIn/X 0-3; relevant, never #fyp spam), `visual` (a brief
a designer or an image tool can execute: layout, text on image, what's shown). Adapt one idea per
platform rather than pasting the same text everywhere. Never invent results, testimonials or numbers:
use `[add your number]` placeholders.

Save as `plan.json` (list of posts with `date`, `time`, `platform`, `pillar`, `format`, `hook`,
`caption`, `cta`, `hashtags`, `visual`) - or a CSV with those columns.

## 4. Check

```
python scripts/calendar_tool.py check plan.json
```
Flags text over the platform limit, hooks too long for the "more" cut-off, too many hashtags, missing
visual briefs on visual platforms, repeated hooks, long gaps and a lopsided pillar mix. Fix every ERROR,
review the WARNs, re-run until clean.

## 5. Build

```
python scripts/calendar_tool.py build plan.json --outdir calendar --name "January content plan"
```
- `calendar.csv` - one row per post with the final text and character count (paste into a scheduler
  or Google Sheets; most schedulers have a CSV bulk upload, the user may need to match their column names).
- `calendar.ics` - import into Google Calendar / Outlook / Apple Calendar: every post becomes a 30-minute
  reminder with the full text in the description.
- `calendar.html` - month grid + every post in full; prints cleanly to PDF.

## 6. Deliver

Show the month table and 3 sample posts in chat, give the three files, and suggest a weekly 20-minute
review: what got comments/saves -> make more of that pillar next month.
