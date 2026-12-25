---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

I want to add order cancellation to the shop: a customer can cancel their order if it hasn't shipped, if more than 24 hours have passed since the order we deduct 10% from the refund, and the quantity goes back into stock. It has to work from the customer page, the admin panel and the API.
