#!/bin/bash
# WATCHDOG — bot mara toh auto-restart (60s check). Secret /tmp/alpaca.env se.
# Note: sandbox expiry pe ye bhi marta hai — wahan manual restart (start_livepaper.sh).
cd "$(dirname "$0")/.."
LOG=/tmp/watchdog.log
echo "$(date -u +%FT%TZ) watchdog started" >> $LOG
while true; do
    if ! pgrep -f "run.py --config config.livepaper.yaml" > /dev/null; then
        if [ -f /tmp/alpaca.env ]; then
            echo "$(date -u +%FT%TZ) BOT DEAD -> restart" >> $LOG
            source /tmp/alpaca.env
            export ALPACA_KEY_ID ALPACA_SECRET_KEY
            nohup python3 -u run.py --config config.livepaper.yaml > /tmp/tradebot_live.log 2>&1 &
            echo "$(date -u +%FT%TZ) restarted pid $!" >> $LOG
        else
            echo "$(date -u +%FT%TZ) BOT DEAD but /tmp/alpaca.env missing — manual restart chahiye" >> $LOG
        fi
    fi
    sleep 60
done
