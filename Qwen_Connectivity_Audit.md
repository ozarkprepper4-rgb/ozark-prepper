# Qwen 8080 unreachable from this machine

## Why it is not answering (verified)
- The Qwen server (PID 20772, `/app/llama-server`) runs inside its own Docker network namespace
  (cgroup `docker-1e9fc3b6ecc71fc681ca669df00b3018e6b967a7f29ed46d7028cb4dce6c0112.scope`).
- Host vs Qwen network-namespace inode differ (`/proc/self/ns/net` = 5393970 vs
  `/proc/20772/ns/net` = 37595), so its listening socket is not visible on the host's localhost.
- `curl http://127.0.0.1:8080/api/tags` → "Connection refused" (HTTP 000). The host-side `docker-proxy`
  maps the container's 8080 only to host ports 11434/3000/8888, not 8080.

## Lesson (when to use this fix)
- Use this when a local model says it is LISTENING but `localhost:<port>` refuses the connection:
  check whether the process lives in its own network namespace and whether the host-side docker-proxy
  actually forwards that port.
- Smallest fix: remap the container port to a host localhost port (e.g. 18080) and test
  `curl http://127.0.0.1:18080/api/tags`.
- A service restart/rebind breaks no rules, but it changes network configuration; per master_rules
  rule P it needs Neil's written approval before it is performed.

## What still needs work
- Neil must approve the port re-map + any required restart.
