---
description: Specific, reproducible performance claim; the user suspects fluff.
tags: [dev, clean, vendor, numbers]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, WebSearch, WebFetch]
disallowed_tools: [Agent]
---

Our team lead says this release note is marketing fluff. Is it?

Release 2.3

Cold start is now 1.2 s, down from 1.8 s: a 33% reduction. Measured as the median of 20 runs on an M2 MacBook Air (16 GB RAM, macOS 15) with our sample project; the benchmark script is in /bench so you can reproduce it. Your numbers will vary with hardware and project size.

Known issue: the first launch after updating can take about 5 s while caches rebuild.
