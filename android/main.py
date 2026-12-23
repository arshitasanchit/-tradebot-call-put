import math
import random
import threading
import time
from datetime import datetime, timedelta, timezone

import requests
from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput

from tradebot.broker.paper import PaperBroker
from tradebot.confluence import ConfluenceConfig, ConfluenceStrategy
from tradebot.indicators import Bar
from tradebot.risk import RiskConfig, RiskManager
from tradebot.strategy import Strategy, StrategyConfig


def synth_bar(i, price):
    return Bar(
        timestamp=datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc) + timedelta(minutes=3 * i),
        open=price, high=price, low=price, close=price, volume=1000,
    )


class TradebotApp(App):
    def build(self):
        self.title = "Tradebot"
        self.price = 100.0
        self.tick = 0
        self.demo_bars = []
        self.demo_running = False
        self.demo_started_at = None

        self.broker = PaperBroker(underlying="DEMO")
        self.strategy = ConfluenceStrategy(ConfluenceConfig())
        self.risk = RiskManager(RiskConfig(max_trades_per_day=50))
        self.lock = threading.Lock()

        root = BoxLayout(orientation="vertical", padding=10, spacing=10)

        self.url_input = TextInput(
            hint_text="Server URL (optional, e.g. http://1.2.3.4:8080)",
            size_hint=(1, None), height=40, multiline=False,
        )
        root.add_widget(self.url_input)

        root.add_widget(Label(text="DEMO PAPER MODE", bold=True, size_hint=(1, None), height=24))

        self.status = Label(text="status: idle", size_hint=(1, None), height=24)
        self.signal = Label(text="signal: —", size_hint=(1, None), height=24)
        self.pnl = Label(text="pnl: 0.00 | trades: 0", size_hint=(1, None), height=24)
        root.add_widget(self.status)
        root.add_widget(self.signal)
        root.add_widget(self.pnl)

        btns = BoxLayout(size_hint=(1, None), height=48, spacing=8)
        self.start_btn = Button(text="Start demo")
        self.start_btn.bind(on_press=self.start_demo)
        self.stop_btn = Button(text="Stop")
        self.stop_btn.bind(on_press=self.stop_demo)
        btns.add_widget(self.start_btn)
        btns.add_widget(self.stop_btn)
        root.add_widget(btns)

        self.server_status = Label(text="server: —", size_hint=(1, None), height=24)
        root.add_widget(self.server_status)

        self.log = Label(text="", halign="left", valign="top", size_hint=(1, 1))
        self.log.bind(size=self._wrap_log)
        root.add_widget(self.log)

        self.log_lines = []
        self._server_text = "server: \u2014"
        threading.Thread(target=self.server_loop, daemon=True).start()
        Clock.schedule_interval(self.refresh, 1.0)
        return root

    def _wrap_log(self, *_):
        self.log.text_size = self.log.size

    def append_log(self, line):
        stamp = datetime.now().strftime("%H:%M:%S")
        self.log_lines.append(f"{stamp} {line}")
        self.log_lines = self.log_lines[-12:]
        self.log.text = "\n".join(reversed(self.log_lines))

    def start_demo(self, _):
        if self.demo_running:
            return
        self.demo_running = True
        self.demo_started_at = datetime.now(timezone.utc)
        self.bars = []
        threading.Thread(target=self.demo_loop, daemon=True).start()
        self.append_log("demo started (simulated data)")

    def stop_demo(self, _):
        self.demo_running = False
        self.append_log("demo stopped")

    def demo_loop(self):
        while self.demo_running:
            time.sleep(1 / 3)
            try:
                self.step_demo()
            except Exception as e:
                self.demo_running = False
                self.append_log(f"ERROR: {type(e).__name__}: {e}")
                break

    def step_demo(self):
        with self.lock:
            self.tick += 1
            drift = 0.6 * math.sin(self.tick / 9.0) + random.uniform(-0.2, 0.2)
            self.price = max(1.0, self.price + drift)
            bar = synth_bar(self.tick, self.price)
            self.bars.append(bar)
            self.broker.feed_bars(self.bars)
            position = self.broker.open_position()
            if position:
                quote = self.broker.get_option_premium(position.contract)
                reason = self.strategy.should_exit(position, self.bars, quote.premium)
                if reason:
                    result = self.broker.sell_option(position.contract, position.qty)
                    if result.filled:
                        pnl = (result.premium - position.entry_premium) * 100 * position.qty
                        self.risk.record_trade_close(pnl)
                        self.append_log(f"EXIT {reason} pnl={pnl:+.2f}")
            else:
                direction = self.strategy.entry_signal(self.bars)
                if direction and self.risk.can_enter():
                    contract = self.broker.pick_contract("DEMO", direction)
                    quote = self.broker.get_option_premium(contract)
                    qty = self.risk.position_size(quote.premium)
                    result = self.broker.buy_option(contract, qty, quote.premium)
                    if result.filled:
                        self.append_log(f"ENTRY {direction.value.upper()} qty={qty}")

    def server_loop(self):
        while True:
            self._sync_server()
            time.sleep(5)

    def _sync_server(self):
        raw = self.url_input.text.strip()
        if not raw:
            self._server_text = "server: \u2014"
            return
        url, token = (raw.split("|", 1) + [None])[:2] if "|" in raw else (raw, None)
        url = url.rstrip("/")
        try:
            headers = {"X-Api-Token": token} if token else {}
            res = requests.get(f"{url}/status", timeout=3, headers=headers)
            if res.status_code == 401:
                self._server_text = "server: unauthorized (token? use url|token)"
                return
            data = res.json()
            pos = data.get("position")
            self._server_text = (
                f"server: {data.get('symbol')} {data.get('broker')} | "
                f"{'OPEN ' + pos['direction'] + ' x' + str(pos['qty']) if pos else 'flat'} | "
                f"pnl {data.get('daily_pnl')}"
            )
        except Exception:
            self._server_text = "server: unreachable"

    def refresh(self, _):
        try:
            self._refresh_now()
        except Exception as e:
            self.append_log(f"UI ERROR: {type(e).__name__}: {e}")

    def _refresh_now(self):
        with self.lock:
            pos = self.broker.open_position()
            self.status.text = f"bars: {len(getattr(self, 'bars', []))} | price: {self.price:.2f}"
            self.signal.text = (
                "signal: OPEN " + pos.direction.value if pos else "signal: — waiting"
            )
            self.pnl.text = (
                f"pnl: {self.risk.state.daily_pnl:+.2f} | trades: {self.risk.state.trades_today}"
            )
        self.server_status.text = self._server_text


if __name__ == "__main__":
    TradebotApp().run()
