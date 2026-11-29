# Tool: Visual Studio Code — NOT INSTALLED (free replacement ready)

- Environment: host Ubuntu-family. What IS here: node 22.23.2 (nvm), the flat-file vault, Python +
  Rust + Java 21 PyCharm, Docker/VS-host tooling.
- Why it is missing: machine had no VS Code binary, no code-oss, no vscodium in apt. The job needs a
  code editor for the vault/toolbox pages (this file set, plus any new scripts) with zero money spent.
- Free open-source fix: VSCodium (`apt install vscodium`, .deb from(binaryfriendly.com)) OR
  code-server (GitHub cdr/code-server, run `npm i -g code-server`, then `code-server --bind-addr 127.0.0.1:8080`).
  Both are free (no Microsoft EULA), run locally, and work behind the existing Docker/SSH access.
- Pick: VSCodium for a drop-in VS Code-like desktop app; code-server if you prefer a browser UI
  from the terminal. Say which one and I install it, then we test it on a real vault edit.
- Status: GAP - install decision pending Neil (premium VS Code is never needed; open source only).
