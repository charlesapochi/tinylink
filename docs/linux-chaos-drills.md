# TinyLink — Linux Chaos Engineering Drills

**Date:** 2 December 2026  
**Environment:** Ubuntu VM  
**Application:** TinyLink FastAPI  
**Service manager:** systemd  
**Service:** `tinylink.service`

## Objective

Deliberately introduce four controlled failure conditions, diagnose them using Linux CLI tools, observe application recovery and document the results.

## Baseline

Commands:

```bash
sudo systemctl status tinylink
curl -i http://127.0.0.1:8000/healthz
sudo ss -ltnp | grep ':8000'
df -h /
free -h
```

Observations:

- Service status:
- Application health:
- Listening PID:
- Available disk:
- Available memory:

## Drill 1 — Disk exhaustion

**Failure injected:** Filled a separate 64 MB tmpfs filesystem.

Commands:

```bash
df -h /mnt/tinylink-chaos
sudo dd if=/dev/zero of=/mnt/tinylink-chaos/fill.bin bs=1M count=80
df -h /mnt/tinylink-chaos
df -i /mnt/tinylink-chaos
```

**Expected symptom:** `No space left on device`.

**Diagnosis:** Used `df` to inspect filesystem capacity and `du` to inspect file usage.

**Recovery:**

```bash
sudo rm -f /mnt/tinylink-chaos/fill.bin
sudo umount /mnt/tinylink-chaos
sudo rmdir /mnt/tinylink-chaos
```

**Actual observations:**

- Did the write fail?
- What capacity did `df` report?
- Did TinyLink remain available?
- Was the test filesystem successfully unmounted?

## Drill 2 — Kill application process

**Failure injected:** Sent SIGKILL to the TinyLink main process.

Commands:

```bash
PID=$(systemctl show -p MainPID --value tinylink)
ps -fp "$PID"
sudo kill -9 "$PID"
sudo systemctl status tinylink
sudo journalctl -u tinylink -n 40 --no-pager
```

**Expected symptom:** The original process terminates unexpectedly.

**Diagnosis:** Checked service status, journal logs and process IDs.

**Recovery:** systemd should automatically restart the application.

**Actual observations:**

- Original PID:
- Replacement PID:
- Did automatic restart work?
- Approximate recovery time:
- Did the health endpoint recover?

## Drill 3 — File descriptor exhaustion

**Failure injected:** Ran a disposable Python process with a low file descriptor limit.

Command:

```bash
bash -c 'ulimit -n 32; python -c "
import os
files = []
try:
    while True:
        files.append(open(\"/dev/null\"))
except OSError as e:
    print(repr(e))
    input(\"Press Enter to exit...\")
"'
```

Diagnosis:

```bash
ps -ef | grep '[p]ython -c'
cat /proc/PID/limits
ls /proc/PID/fd | wc -l
lsof -p PID
```

Replace `PID` with the test process ID.

**Expected symptom:** `Too many open files`.

**Actual observations:**

- Error received:
- File descriptor limit:
- Number of open descriptors:
- Did TinyLink remain healthy?

**Recovery:** Exited the disposable process, closing its open files.

## Drill 4 — CPU saturation

**Failure injected:** Ran a time-limited CPU-intensive process.

Commands:

```bash
timeout 15s sha256sum /dev/zero > /dev/null &
HOG_PID=$!
```

Diagnosis:

```bash
top
ps -p "$HOG_PID" -o pid,comm,%cpu,%mem,stat
vmstat 1 5
```

Application response measurement:

```bash
curl -w '\nHTTP time: %{time_total}s\n' \
  -s -o /dev/null \
  http://127.0.0.1:8000/healthz
```

**Expected symptom:** Elevated CPU usage and potentially slower application responses.

**Actual observations:**

- CPU usage:
- `vmstat` observations:
- API response time:
- Was the application still available?

**Recovery:** Workload terminated automatically after 15 seconds.

## Final Health Verification

```bash
sudo systemctl is-active tinylink
curl -i http://127.0.0.1:8000/healthz
sudo journalctl -u tinylink -n 50 --no-pager
```

Results:

- Service active:
- Health endpoint returns HTTP 200:
- No leftover test processes:
- Temporary filesystem removed:

## Lessons Learned

1. Disk exhaustion can prevent applications from writing files.
2. systemd can recover an application process after an unexpected termination.
3. File descriptor limits are per-process resource controls.
4. CPU saturation can affect application responsiveness.
5. Linux diagnostic tools help identify the underlying resource or process failure.

## Conclusion

The four controlled failure scenarios were tested against the TinyLink deployment. Results and recovery behaviour were recorded using Linux command-line tools.
