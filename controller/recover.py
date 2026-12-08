
#!/usr/bin/env python3

import os
import sys
import fcntl
import sqlite3
import subprocess
import time
from datetime import datetime
from pathlib import Path

# AutoHealOps file paths
BASE = Path("/var/lib/autohealops")
LOCK = BASE / "recovery.lock"
COOLDOWN = BASE / "last_recovery.txt"
LOG = BASE / "recovery.log"
DATABASE = BASE / "incidents.db"

PLAYBOOK = "/opt/autohealops/ansible/recover_nginx.yml"
INVENTORY = "/opt/autohealops/ansible/inventory.ini"

COOLDOWN_SECONDS = 120
TIMEOUT_SECONDS = 25


def log(message):
    with open(LOG, "a") as file:
        file.write(f"{datetime.now().isoformat()} - {message}\n")


def save_incident(started_at, status, duration, details):
    # Store one completed recovery attempt
    try:
        with sqlite3.connect(DATABASE, timeout=5) as connection:
            connection.execute(
                """
                INSERT INTO incidents
                (service, started_at, finished_at,
                 status, duration_seconds, details)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    "nginx",
                    started_at,
                    datetime.now().isoformat(),
                    status,
                    round(duration, 2),
                    details
                )
            )
    except sqlite3.Error as error:
        log(f"Database error: {error}")


def recover():
    with open(LOCK, "a") as lock:

        # Prevent simultaneous recovery attempts
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("Recovery already running")
            log("Recovery skipped - already running")
            return 0

        # Prevent repeated recovery attempts within 120 seconds
        now = time.time()

        if COOLDOWN.exists():
        	last = float(COOLDOWN.read_text())

        	if now - last < COOLDOWN_SECONDS:

                	# Check whether Nginx is actually running
                	health = subprocess.run(
                        	["/usr/bin/systemctl", "is-active", "--quiet", "nginx"])

                	if health.returncode == 0:
                        	print("Cooldown active - Nginx already running")
                        	log("Recovery skipped - Nginx already running")
                        	return 0

                	# Nginx is down, so recovery is allowed
                	log("Nginx is down - bypassing cooldown")

        COOLDOWN.write_text(str(now))

        started_at = datetime.now().isoformat()
        start_time = time.monotonic()

        log("Recovery started")

        status = "FAILED"
        details = ""

        try:
            result = subprocess.run(
                [
                    "/usr/bin/ansible-playbook",
                    "-i", INVENTORY,
                    PLAYBOOK
                ],
                timeout=TIMEOUT_SECONDS,
                capture_output=True,
                text=True,
                cwd="/opt/autohealops",
                env={
                    "PATH": "/usr/sbin:/usr/bin:/sbin:/bin",
                    "HOME": "/root",
                    "LANG": "C.UTF-8"
                }
            )

            if result.returncode == 0:
                status = "SUCCESS"
                details = "Ansible recovery completed"
                print("Recovery successful")
                log("Recovery successful")
            else:
                details = result.stderr[-500:]
                print("Recovery failed")
                log("Recovery failed: " + details)

        except subprocess.TimeoutExpired:
            status = "TIMEOUT"
            details = "Ansible execution exceeded timeout"
            print("Recovery timed out")
            log("Recovery timed out")

        duration = time.monotonic() - start_time

        save_incident(started_at, status, duration, details)

        if status == "SUCCESS":
            return 0

        return 1


if __name__ == "__main__":
    if os.geteuid() != 0:
        print("Error: controller must run as root")
        sys.exit(1)

    sys.exit(recover())

