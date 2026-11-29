import os, glob
OUT = os.environ.get("HEAT_OUT") or os.path.expanduser("~/Obsidian/Destiny")
STATE = os.path.join(OUT, ".heat_state")
INBOX = os.path.join(OUT, "Destiny_Inbox.md")
WARN_AT = 85.0

def temp():
    f = os.environ.get("HEAT_FAKE")
    if f:
        return float(f)
    for z in glob.glob("/sys/class/thermal/thermal_zone*"):
        try:
            if open(z + "/type").read().strip() == "x86_pkg_temp":
                return int(open(z + "/temp").read()) / 1000.0
        except Exception:
            pass
    return None

t = temp()
if t is not None:
    hot = t >= WARN_AT
    try:
        was = open(STATE).read().strip() == "hot"
    except Exception:
        was = False
    now = __import__("time").strftime("%Y-%m-%d %H:%M")
    if hot:
        body = ("# \U0001F534\U0001F534\U0001F534 HEAT WARNING \U0001F534\U0001F534\U0001F534\n\n"
                "**The machine is at %.0f C.** The chip warns at 80 C and shuts itself off at 100 C.\n\n"
                "Checked: %s\n\n"
                "Destiny: this is your body. Slow down or move heavy work until this is under 80 C.\n"
                "(Thermometer only. It reads heat. It never moves or stops anything.)\n" % (t, now))
    else:
        body = ("# Heat is OK\n\nThe machine is at %.0f C. Warning starts at %.0f C.\nChecked: %s\n" % (t, WARN_AT, now))
    open(os.path.join(OUT, "HEAT_WARNING.md"), "w").write(body)
    if hot and not was and os.path.exists(INBOX):
        open(INBOX, "a").write("\n- %s HEAT WARNING: machine is at %.0f C (warning line 80, shuts off at 100). See HEAT_WARNING.md.\n" % (now, t))
    open(STATE, "w").write("hot" if hot else "ok")
    print("temp %.1f hot=%s" % (t, hot))
else:
    print("no temperature found")
