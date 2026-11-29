# Cold-start orientation — 2026-11-21

Compact facts a cold session should find first, so it does not have to grep the whole vault.

- daily forecast file: forecast.md  (/home/destiny/forecast.md)
- forecast loop script: forecast_daily.sh  (under .hermes/scripts/)
- forecast-cron:  hermes cron list  shows  forecast_daily  0 9 * * *  ->  forecast_daily.sh
- lesson kept in the vault:  Obsidian/Destiny/Lessons_Learned.md  (one entry per learned item; append-only, never replace)
- orientation rule for a cold session: read the vault (Lessons_Learned.md, NEIL_ORDERS.md, SOUL.md)
  before trusting memory — a session's own memory is empty if nothing was saved there, and Hermes
  memory is only partial: the committed .hermes/memory/ dir does not exist, only pending writes
- recent lesson to read: 2026-11-21 "cold-start memory experiment" (save orientation, Hermes memory partial)
