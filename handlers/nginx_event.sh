
#!/bin/bash

STATE="$1"
STATE_TYPE="$2"

# Recover only after Nagios confirms a critical failure
if [ "$STATE" = "CRITICAL" ] && [ "$STATE_TYPE" = "HARD" ]; then
    /usr/bin/sudo -n /usr/bin/python3 \
        /opt/autohealops/controller/recover.py
fi
