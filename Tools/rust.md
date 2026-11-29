# Tool: Rust 1.96.0 / cargo 1.96.0

- Environment: host Ubuntu-family.
- What it does: one fast compiler for standalone CLI tools and libraries. This box is CPU-only
  (i7-4790 8-thread, 32 GB), so small single-thread CPU builds are the fit; GPU crates do not win here.
- Commands: `cargo new <name>`, `cargo build --release`, `cargo run --release`.
- Use on the job: tools you want to keep fast and self-contained; build your own local versions of
  anything you like (see Python/node pages for builds you already run).
- Status: OK. Test any new crate on the real job against the 2 GB VRAM / 32 GB RAM limits.
