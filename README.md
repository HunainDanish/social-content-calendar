# 30-day social media content calendar

![cover](assets/cover.png)

Plan a month of social media content in one go - content pillars, a posting schedule per platform, every post written with a hook, caption, call to action, hashtags and a visual brief, checked against each platform's limits (X, LinkedIn, Instagram, TikTok, Facebook, Threads, Bluesky, YouTube Shorts, Pinterest), then exported as a CSV, a calendar file for Google/Outlook/Apple Calendar and a printable month view. Use when the user wants a content calendar, a posting plan, 30 days of posts, or help being consistent on social media for a brand, business or personal profile.

An agent skill in the open **SKILL.md** format. It works with Claude Code, Codex CLI, Cursor, Gemini CLI, VS Code Copilot and other agents that load skills.

## Install

**Claude Code** (personal skills folder):

```bash
git clone https://github.com/HunainDanish/social-content-calendar.git ~/.claude/skills/social-content-calendar
```

Windows (PowerShell):

```powershell
git clone https://github.com/HunainDanish/social-content-calendar.git "$env:USERPROFILE\.claude\skills\social-content-calendar"
```

Other agents: copy this folder into the agent's skills directory. Then just ask your agent for the task; it loads the skill when it fits.

Also on the Agensi marketplace: https://www.agensi.io/creators/hunain-danish

## What's inside

- `SKILL.md` - the instructions your agent follows
- `scripts/calendar_tool.py` - check posts against platform limits, export CSV, .ics calendar and a printable HTML month view

## Author

Hunain Danish - Full-stack & AI engineer. [LinkedIn](https://www.linkedin.com/in/hunaindanish) · [Portfolio](https://hunain-danish.vercel.app)

## License

MIT
