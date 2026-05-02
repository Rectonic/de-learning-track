# Live timeline — INC-YYYY-MM-DD-<short-slug>

> Заполняется в реальном времени, минута-в-минуту. Не редактируй задним числом — для постмортема нужна сырая правда.

**Severity:** P?
**Started by:** <alert source / user report>
**On-call:** <name>

| UTC | Action | Note |
|---|---|---|
| HH:MM | Pager fired: <alert text> | |
| HH:MM | Acknowledged | |
| HH:MM | Slack #data-incidents: "<status msg>" | |
| HH:MM | Opened Marquez, found upstream X | |
| HH:MM | SQL check: `SELECT count(*)...` → result | |
| HH:MM | Hypothesis: <root cause guess> | |
| HH:MM | Tried mitigation: <action> → outcome | |
| HH:MM | Mitigation succeeded | |
| HH:MM | BI users notified | |
| HH:MM | Started writing postmortem | |
