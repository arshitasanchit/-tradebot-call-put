#!/bin/bash
# LIVE PAPER bot launcher — pehle secret daalo: /tmp/alpaca.env me 2 lines:
#   ALPACA_KEY_ID=PKM3HB6DPQCCMB7OC244DHZIXF
#   ALPACA_SECRET_KEY=<tera secret>
cd "$(dirname "$0")/.."
if [ ! -f /tmp/alpaca.env ]; then echo "BLOCKED: /tmp/alpaca.env nahi mila — secret daalo pehle"; exit 1; fi
source /tmp/alpaca.env
export ALPACA_KEY_ID ALPACA_SECRET_KEY
nohup python3 -u run.py --config config.livepaper.yaml > /tmp/tradebot_live.log 2>&1 &
echo "BOT LIVE (pid $!) — log: /tmp/tradebot_live.log"
