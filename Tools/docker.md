# Tool: Docker (engine 29.1.3 + compose v5.5.1)

- Environment: host Ubuntu-family, docker0 bridge 172.17.0.1, KVM available, 32 GB RAM.
- What it does: runs the ODS stack as containers. 8 containers healthy on this box:
  ods-llama-server (127.0.0.1:11434), ods-webui (3000), ods-dashboard (3001/80/3011),
  ods-litellm (4000), ods-whisper (9000), ods-searxng (8888),
  ods-remote-provider-egress (8091), ods-model-router (9099), ods-embeddings (8090).
- Working paths: `docker ps`, `docker logs <name>`, `docker compose up -d`.
- WARNINGS (verified): direct container 8080 bind fails (container netns + docker-proxy mapping).
  Host listens on 11434 for llama.cpp and 8080 only on the docker network. Restarting
  ods-llama-server needs Neil's written yes per Rule P.
- Status: OK - the machine's service environment. Use for anything hosted, no internet services.
