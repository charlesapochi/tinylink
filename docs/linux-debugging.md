# Linux Debugging — TinyLink

## Purpose

This document is a quick-reference guide for diagnosing issues with the TinyLink API running as a systemd service on Ubuntu.

## Symptom → Command Cheat Sheet

| Symptom | Command |
|---|---|
| Is the service running? | `sudo systemctl status tinylink` |
| Quick service state | `systemctl is-active tinylink` |
| Check for failure | `systemctl is-failed tinylink` |
| Recent service logs | `sudo journalctl -u tinylink -n 50` |
| Follow logs live | `sudo journalctl -u tinylink -f` |
| Logs since boot | `sudo journalctl -u tinylink -b` |
| Logs from the last 10 minutes | `sudo journalctl -u tinylink --since "10 minutes ago"` |
| Find listening TCP ports | `sudo ss -ltnp` |
| Find port 8000 owner | `sudo ss -ltnp \| grep ':8000'` |
| Inspect port 8000 | `sudo lsof -i :8000` |
| Inspect process resources | `sudo lsof -p PID` |
| CPU/process usage | `top` or `htop` |
| Memory and system activity | `vmstat 1 5` |
| Disk I/O | `iostat -xz 1 3` |
| Trace system calls | `sudo strace -f -p PID` |
| Trace network/file operations | `sudo strace -f -e trace=network,openat -p PID` |
| Save system call trace | `sudo strace -tt -T -f -o /tmp/tinylink.strace -p PID` |

## Tool Notes

### systemctl

Used to manage systemd services.

- `status`: Shows service state, PID and recent logs.
- `start`: Starts a service.
- `stop`: Stops a service.
- `restart`: Restarts a service.
- `enable`: Enables startup at boot.

### journalctl

Used to read systemd journal logs.

- `-u`: Filters by service unit.
- `-n`: Displays the most recent lines.
- `-f`: Follows logs live.
- `-b`: Displays logs from the current boot.
- `--since`: Filters logs by time.

### ss

Used to inspect network sockets.

- `-l`: Listening sockets.
- `-t`: TCP sockets.
- `-n`: Numeric addresses and ports.
- `-p`: Process information.

### lsof

Lists open files, sockets and other resources associated with processes.

### top / htop

Interactive process monitoring tools used to inspect CPU, memory and process activity.

### vmstat

Displays system-wide process, memory, swap, CPU and I/O activity.

### iostat

Displays CPU and storage I/O statistics. Useful when investigating possible disk bottlenecks.

### strace

Traces system calls and signals. Useful for investigating filesystem access, networking, blocking calls and system-level errors.

## Live Application Checks

### Health endpoint

```bash
curl http://127.0.0.1:8000/healthz
```

Expected response:

```json
{"status":"ok"}
```

### Service status

```bash
sudo systemctl status tinylink
```

### Port check

```bash
sudo ss -ltnp | grep ':8000'
```

### Live logs

```bash
sudo journalctl -u tinylink -f
```

## Practical Investigation

When debugging TinyLink:

1. Check the service status.
2. Read recent logs.
3. Verify the listening port.
4. Inspect process resource usage.
5. Check system memory and disk I/O if performance is poor.
6. Use strace when the issue requires investigating system calls.
7. Re-test the health endpoint.

## Notes / Observations

_Record observations from the debugging exercises here._

- Service status:
- Listening port:
- Health check:
- Journal logs:
- CPU/memory:
- Disk I/O:
- strace observations:
