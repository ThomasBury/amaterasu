---
description: Sound, modestly stated A/B test write-up.
tags: [holdout, clean, numbers]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, WebSearch, WebFetch]
disallowed_tools: [Agent]
---

Is this analysis solid? My PM wants to post it on the company blog.

Onboarding email test: results

We randomized 24,000 new sign-ups 50/50 between the current onboarding email and a new version, over 3 weeks.

Day-7 activation (our pre-registered primary metric): 31.0% control vs 32.4% new email. That's a 1.4 percentage-point lift (about 4.5% relative); 95% confidence interval for the difference: +0.2 to +2.6 points.

We saw no difference in day-30 retention.

We're shipping the new email, but the effect is modest.
