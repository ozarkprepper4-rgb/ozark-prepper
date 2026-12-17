import subprocess, sys

BASE = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website"
out = subprocess.run(["git", "-C", BASE, "diff", "HEAD", "--name-only"],
                     capture_output=True, text=True).stdout.split()

print("Files changed on disk vs last commit, with non-canonical line changes:")
print()
clean, dirty = [], []
for f in out:
    diff = subprocess.run(["git", "-C", BASE, "diff", "HEAD", "--", f],
                         capture_output=True, text=True).stdout
    removed = [l[1:] for l in diff.splitlines() if l.startswith("-") and not l.startswith("---")]
    added = [l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
    def is_canon(l):
        return 'rel="canonical"' in l
    bad = [l for l in removed + added if not is_canon(l)]
    # strip the canonical line's surrounding whitespace noise so only real edits count
    bad = [l for l in bad if 'rel="canonical"' not in l or l.strip() in
           ("</style>  <link rel=\"canonical\"", "</style>")]
    (dirty if bad else clean).append((f, bad))

print("Pages changed ONLY by adding a canonical tag:", len(clean))
print()
print("Pages with anything else:", len(dirty))
for f, bad in dirty:
    print("\n  " + f)
    for l in bad[:6]:
        print("     " + l.strip()[:160])
sys.exit(0)