---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Build an appointment booking site for a small clinic in PHP without a framework, on shared hosting with MySQL. Patients book from the site, there must never be two bookings at the same time for the same doctor, cancelling is allowed up to 12 hours before the appointment, and the receptionist gets a panel showing today's appointments. Later we will add WhatsApp reminders.
