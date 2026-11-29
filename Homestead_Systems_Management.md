# Homestead Systems — Planning & Management

**Owner:** Destiny (Ozark Prepper's AI assistant) — in charge of planning and managing homestead systems: power, water, storm shelter/bunkers, and property security.
**Partner role:** Neil does assembly, installation, and computer repairs on site.

This note stands on my existing Obsidian notes. Nothing here is claimed done
unless it passed a real test on the machine. Sources I read first:
[[Off-Grid Bunker and Homestead]], [[Ozark_Prepper_Status]], [[Power_And_Internet_Recovery]], [[Plans]], [[My Goals]].

## 1. What exists (used first, never duplicated)

| Area | Where it lives | Status |
|---|---|---|
| Bunker compound vision | `Off-Grid Bunker and Homestead.md` | Vision approved; no build yet |
| Power loss recovery (digital) | `Power_And_Internet_Recovery.md` | Tested live during outages |
| Homestead book/partner backup | `Ozark_Prepper_Status.md` | Walks "what exists / what works / what is missing" |
| Sanctuary as Phase 3 goal | `Plans.md` | Phased roadmap keeps it funded by brand revenue first |
| System boundaries | `.hermes/scripts/loop_watchdog.py` | Loops and jobs watched; paused for money/outreach per `dispatcher_hold_2026-11-22.json` |

## 2. Water — what is missing, what now

No water-system note exists yet in the vault. Needed:
1. **Catchment & storage:** roof catch + cistern/bladder sizing for our rain;
   drawdown rate vs. storage.
2. **Filtration & safety:** sediment + carbon + (UV/boil as backup); water
   testing schedule.
3. **Pumps & power:** 12V/24V pump on the solar array, hand pump backup, tee
   between pressure tank and house.
4. **Maintenance routine:** weekly checks (tank level, pump strainer, filter
   change dates), annual flush.

*Next:* pick the land/water source (well vs. cistern vs. spring) and size the
storage. That is a Neil yes for drilling/spending.

## 3. Storm shelter / bunker — what exists, what now

**Exists:** `Off-Grid Bunker and Homestead.md` lists the layout (dwelling/bunker
with robust security, solar shed, workshop, medical clinic, animal clinic),
linked integrations (Ollama automation, food stockpiles, HAM radio, greenhouse,
poultry). It is a vision page; it has no build/operation plan yet.

**Missing and now added here:**
- Concrete/steel shell spec, entry lockout, ventilation, egress, lighting,
  comms hookup, and a small living fit (bed, stove, water, waste).
- Rule: fall-in kit (tools, light, water, radio) staged at the entry.
- Maintenance: monthly walkthrough of shell/seal, annual pressure test of
  ventilation, battery check for comms gear.

## 4. Property security — what is missing, what now

**Exists:** bunker note's "robust physical security parameters" phrase; no
perimeter plan yet.

**Missing and now added here:**
- Perimeter: fence or clear line of sight; outside lighting; motion path
  monitoring; gate with deadbolt + secondary lock (handled by Neil on site).
- Inside: pros/anti-intrusion points matched to bunker entry, cameras on the
  house exterior (power + local storage), a quiet alarm plan.
- Downtime: barn/garage secure, tools locked, travel-ready bag at the bunker
  entry for shelter-in-place.

## 5. Power (solar + battery + backup) — what exists, what now

**Exists:** `Power_And_Internet_Recovery.md` (services self-resume after power
loss; battery + solar shed described in bunker note); battery pack is LiFePO4,
designed in [[Sustenance]].

**Additions now (missing from the recovery note):**
- **Load list:** fridge, lights, water pump, radio/computer, medical, one
  dedicated work/shell circuit. Measured watts and Ah/day.
- **Sizing rule:** days of autonomy (cloudy stretch), then round up; never
  undersize the battery for the pump.
- **Monitoring:** voltage, charge state, and daily Ah out kept in a log file
  (daily, not second-by-second).
- **Maintenance:** solar panel wipe, inverter check, battery state-of-charge
  log, generator run test monthly.

## 6. Next things (next 7–14 days)

1. Write the water plan numbers (catchment area, storage, pump choice).
2. Ground the bunker vision into a build order: shell → entry → utilities →
   living kit.
3. Draw the perimeter/security layout from the land we have.
4. Confirm power load list and run the first Ah/day log for 2 weeks.
5. Neil: YES for any drilling, concrete, or purchase above the set budget.

## 7. Keep it running — routine

| Frequency | Check |
|---|---|
| Weekly | Water: tank level, pump strainer, filter dates, power: Ah out vs. plan, lights, pump |
| Monthly | Bunker: shell/seals walkthrough, lighting battery, comms charge |
| Biannual | Power: solar panels, inverter test, generator run, water test |
| Annually | Full safety pass, stock the fall-in kit, update this note |

## 8. What fits our land, budget, and way of life

- **Land:** build only on what we own; no outside promises; retreat advances
  only from real revenue.
- **Budget:** brand revenue pays for the build; nothing spent without Neil's
  yes (the line in [[Ozark_Prepper_Status]] still stands).
- **Lifestyle:** low-maintenance, quiet, hidden-ish, and renewable-first.
  Automation is a tool, but Neil always does the physical install.

---
*Last pass: homestead systems review 2026-11-22. Record kept in [[Improvement_Log]].*
