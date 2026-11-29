=== TOOLS AUDIT — one-shot proof run (2026-11-22) ===

--- HERES ---
Hermes Agent v0.23.3 (2026.9.24) · stable · local caafe5389ae5
Install directory: /home/destiny/.hermes/hermes-agent
installed: 

--- SCHEDULED LOOPS (since 13:25 update) ---
    Name:      onboarding-continue
    Name:      tidy-scan-repeat
    Name:      lead-reply-watch
    Name:      victoria-daily-jobs
    Name:      Burn ban page daily refresh
    Name:      First-sale watcher (Stripe -> Revenue Ledger)
    Name:      ozark-whole-system-test
    Name:      readiness-check-daily
    Name:      e2e-verification-daily
    Name:      ozark-trend-scouter
    Name:      destiny-work-decision-loop
    Name:      ozark-maintenance-daily
    Name:      ozark-maintenance-weekly
    Name:      forecast_daily
    Name:      curiosity_daily
    Name:      case_study_review
    Name:      memcheck
    Name:      learn_cycle
    Name:      video_labeller
    Name:      thermo_guard

--- DOCKER (host) ---
NAMES                            STATUS                 PORTS
ods-llama-server                 Up 6 hours (healthy)   127.0.0.1:11434->8080/tcp
ods-webui                        Up 2 days (healthy)    127.0.0.1:3000->8080/tcp
ods-dashboard                    Up 2 days (healthy)    127.0.0.1:3001->3001/tcp, 80/tcp, 127.0.0.1:3011->3011/tcp
ods-litellm                      Up 2 days (healthy)    127.0.0.1:4000->4000/tcp
ods-whisper                      Up 2 days (healthy)    127.0.0.1:9000->8000/tcp
ods-searxng                      Up 2 days (healthy)    127.0.0.1:8888->8080/tcp
ods-remote-provider-egress       Up 2 days (healthy)    8091/tcp
containers on host: 12
images on host: 24

--- BEDROCK ---
bedrock dir: /bedrock (28 bins); tools: brl pmm pmm-dpkg pmm-file pmm-mark strat 
cross/bin count: 3705

--- GUEST/VIRTUALBOX ---
"kali-linux-2026.1-virtualbox-amd64" {e0b26239-4e20-4e3d-bff0-e44798844d54}
"omarchy" {1c286be7-17f0-4d07-bcec-fd0783ba9a97}

--- LANGUAGES/RUNTIME ---
node: v22.23.2
python3: Python 3.14.9
cargo/rustc: cargo 1.96.0 (30a34c682 2026-05-25)
rustc 1.96.0 (ac68faa20 2026-05-25)
gcc: gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
git: git version 2.43.0
docker compose: Docker Compose version v5.5.1

--- EDITOR/IDE ---
pycharm-2026.1.4

=== END OF AUDIT ===
