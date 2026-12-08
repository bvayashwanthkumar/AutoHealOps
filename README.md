# AutoHealOps

### Self-Healing Infrastructure Automation Platform

AutoHealOps is a DevOps automation platform designed to detect service
failures, automatically recover Nginx, enforce approved configurations,
and visualize recovery incidents through a web dashboard.

## Features

- Continuous HTTP health monitoring using Nagios Core.
- Event-driven recovery triggered by confirmed CRITICAL HARD states.
- Python-based recovery orchestration.
- Concurrent recovery prevention using exclusive file locking.
- 120-second cooldown with service-status-based bypass.
- 25-second Ansible execution timeout.
- Automated Nginx startup and HTTP 200 verification.
- Configuration drift correction using Puppet.
- Periodic configuration enforcement using systemd timers.
- SQLite-based incident recording.
- Flask dashboard with automatic refresh.

## System Architecture

```mermaid
flowchart TD
    A[Nginx Web Server] -->|HTTP Health Check| B[Nagios Core]
    B -->|CRITICAL HARD| C[Bash Event Handler]
    C --> D[Python Recovery Controller]
    D --> E[Ansible Playbook]
    E -->|Start and Verify| A
    D --> F[(SQLite Database)]
    D --> G[Recovery Log]
    H[systemd Timer] --> I[Puppet]
    J[Approved Configuration] --> I
    I -->|Enforce Configuration| A
    F --> K[Flask Dashboard]
    L[systemd Service Status] --> K
    K --> M[Operator]
```

## Technology Stack

| Technology | Responsibility |
|---|---|
| Nagios Core | Service monitoring and failure detection |
| Bash | Event filtering |
| Python | Recovery orchestration |
| Ansible | Automated service recovery |
| Puppet | Configuration drift management |
| systemd | Service management and scheduling |
| SQLite | Incident persistence |
| Flask | Dashboard and REST API |
| Nginx | Monitored web service |
| Apache2 | Nagios web interface |
| WSL2 Ubuntu | Execution environment |

## Project Structure

```text
AutoHealOps/
├── ansible/
│   ├── inventory.ini
│   └── recover_nginx.yml
├── controller/
│   └── recover.py
├── dashboard/
│   ├── app.py
│   ├── static/
│   │   └── style.css
│   └── templates/
│       └── index.html
├── handlers/
│   └── nginx_event.sh
├── nagios/
│   ├── autohealops.cfg
│   └── autohealops-commands.cfg
├── puppet/
│   ├── files/
│   │   └── nginx-default
│   └── nginx.pp
├── systemd/
│   ├── autohealops-puppet.service
│   └── autohealops-puppet.timer
├── .gitignore
└── README.md
```

## Automated Recovery Workflow

1. Nagios checks the Nginx HTTP endpoint approximately every 10 seconds.
2. Consecutive failures produce a CRITICAL HARD state.
3. The Bash event handler invokes the Python recovery controller.
4. The controller checks privileges, locking and cooldown conditions.
5. Ansible ensures Nginx is running and verifies HTTP 200.
6. The controller records the recovery outcome in SQLite and a log file.
7. The Flask dashboard displays the recorded incident.

## Configuration Drift Management

Puppet maintains an approved Nginx site configuration. A systemd timer
runs the enforcement process approximately every two minutes.

When configuration drift is detected, Puppet restores the approved file
and reloads Nginx only if configuration validation succeeds.

## Local Interfaces

| Interface | URL |
|---|---|
| Nginx | http://localhost/ |
| Nagios | http://localhost:8080/nagios4 |
| AutoHealOps Dashboard | http://localhost:5000/ |

## Dashboard API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Dashboard interface |
| GET | /api/status | Service and timer status |
| GET | /api/stats | Recovery statistics |
| GET | /api/incidents | Recent recovery incidents |

## Demonstration

The following commands assume the platform has already been installed
and configured on a Linux host with systemd enabled.

### Simulate Service Failure

```bash
sudo systemctl stop nginx
```

Allow Nagios and the recovery controller to restore the service
automatically.

### Verify Recovery

```bash
systemctl is-active nginx
curl -I http://127.0.0.1/
sudo tail -n 10 /var/lib/autohealops/recovery.log
```

### Simulate Configuration Drift

```bash
echo '# AutoHealOps drift test' | sudo tee -a /etc/nginx/sites-available/default
```

Allow the Puppet timer to execute.

### Verify Configuration Correction

```bash
sudo diff -u /opt/autohealops/puppet/files/nginx-default \
/etc/nginx/sites-available/default

sudo nginx -t
```

### Launch Dashboard

```bash
sudo /opt/autohealops/dashboard/venv/bin/python \
/opt/autohealops/dashboard/app.py
```

## Performance Observations

During project demonstrations, the dashboard recorded:

| Metric | Observed Value |
|---|---|
| Recorded recovery incidents | 12 |
| Successful recovery incidents | 12 |
| Average recovery execution duration | 3.64 seconds |
| Monitoring interval | Approximately 10 seconds |
| Recovery execution timeout | 25 seconds |
| Cooldown period | 120 seconds |
| Puppet enforcement interval | Approximately 2 minutes |

Recovery execution duration excludes failure detection and confirmation
latency. These observations do not represent full end-to-end MTTR or
guarantee reliability under all failure conditions.

## Security and Limitations

- The current prototype operates on a single WSL2 Ubuntu environment.
- Recovery is limited to supported Nginx failure scenarios.
- Privileged recovery requires a restricted sudoers configuration.
- The cooldown bypass checks systemd service status rather than HTTP health.
- The Flask dashboard is intended for local demonstration.
- Runtime databases, logs and virtual environments are excluded from Git.

## Future Enhancements

- Multi-service monitoring and recovery.
- Remote server management using Ansible.
- Terraform-based cloud infrastructure provisioning.
- Authenticated dashboards.
- Centralized logging and alerting.
- HTTP-aware recovery policies.
- End-to-end recovery latency measurement.

## Project Status

Implemented academic DevOps prototype with demonstrated automated
service recovery, configuration drift correction and incident visualization.

