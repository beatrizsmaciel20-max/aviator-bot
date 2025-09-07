# aviator_bot.py
# Simple Telegram bot that generates Aviator "signals" and sends them to a chat.
# Modes:
#  - SIMULATION (default): generates simulated multipliers and issues signals using heuristics.
#  - CSV: if HISTORY_CSV path is provided and updated, bot will read it and generate signals from real data.
#
# Usage (local):
#  1) pip install -r requirements.txt
#  2) export TELEGRAM_TOKEN="your_token"
#     export TELEGRAM_CHAT_ID="your_chat_id"
#     (optional) export HISTORY_CSV="history.csv"
#  3) python aviator_bot.py
#
import os
import time
import random
import logging
from statistics import mean, stdev
from datetime import datetime
from telegram import Bot

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
HISTORY_CSV = os.getenv("HISTORY_CSV", "")  # optional path to CSV with past multipliers (timestamp,multiplier)
MODE = os.getenv("MODE", "SIMULATION")  # SIMULATION or CSV
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "5"))  # seconds between simulated rounds or CSV checks
INITIAL_BANKROLL = float(os.getenv("INITIAL_BANKROLL", "100.0"))
MAX_STAKE_PERCENT = float(os.getenv("MAX_STAKE_PERCENT", "0.01"))  # 1%

SHORT_WINDOW = int(os.getenv("SHORT_WINDOW", "20"))
LONG_WINDOW = int(os.getenv("LONG_WINDOW", "50"))

bot = Bot(token=TELEGRAM_TOKEN) if TELEGRAM_TOKEN else None

# Simple in-memory history (most recent multipliers)
history = []

def simulate_round():
    # simulate a multiplier with a heavy-tail distribution similar to crash games
    # generate from exponential with occasional big outliers
    base = random.expovariate(1.0)  # mean 1.0
    # shift to be more plausible multipliers (min 1.0)
    mult = max(1.00, round(1.0 + base, 2))
    # introduce rare large multipliers
    if random.random() < 0.02:
        mult = round(random.uniform(3.0, 12.0), 2)
    return mult

def max_consecutive(seq, pred):
    cur = 0
    for x in reversed(seq):
        if pred(x):
            cur += 1
        else:
            break
    return cur

def generate_signal(recent):
    n = len(recent)
    if n == 0:
        return {"action":"NO_DATA", "cashout": None, "reason":"sem dados"}
    avg = mean(recent)
    highs = sum(1 for x in recent if x >= 2.0)
    consec_lows = max_consecutive(recent, lambda x: x < 1.5)
    consec_highs = max_consecutive(recent, lambda x: x >= 3.0)
    if consec_lows >= 6:
        return {"action":"NO_ENTRY", "cashout": None, "reason": f"{consec_lows} seguidas <1.5x (evitar)"}
    if n >= LONG_WINDOW and avg > 1.9 and (highs / n) >= 0.30:
        return {"action":"ENTER_CONSERVATIVE", "cashout": 2.0, "reason": f"média {avg:.2f} nos últimos {n}; {highs} >=2x"}
    if consec_highs >= 3:
        return {"action":"ENTER_AGGRESSIVE", "cashout": 2.5, "reason": f"{consec_highs} seguidas >=3x (oportunidade)"}
    return {"action":"NO_ENTRY", "cashout": None, "reason": f"sem sinal forte (avg {avg:.2f})"}

def send_telegram(text):
    logging.info("Enviar: %s", text)
    if bot and TELEGRAM_CHAT_ID:
        try:
            bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=text)
        except Exception as e:
            logging.error("Erro ao enviar Telegram: %s", e)

def format_signal(sig, stake, bankroll):
    t = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"[{t}] SINAL: {sig['action']} | Cashout: {sig.get('cashout')} | Stake: {stake:.2f} | Bankroll: {bankroll:.2f}\nRazão: {sig['reason']}"

def main_loop():
    bankroll = INITIAL_BANKROLL
    last_csv_mtime = None
    # pre-fill history with reasonable values
    for _ in range(LONG_WINDOW):
        history.append(simulate_round())
    send_telegram("Bot iniciado (modo: {})".format(MODE))
    while True:
        if MODE.upper() == "CSV" and HISTORY_CSV:
            # check if CSV file updated
            try:
                import os, csv
                mtime = os.path.getmtime(HISTORY_CSV)
                if last_csv_mtime is None or mtime > last_csv_mtime:
                    last_csv_mtime = mtime
                    # read multipliers from CSV (expect header with multiplier column)
                    with open(HISTORY_CSV, "r", encoding="utf-8") as f:
                        reader = csv.DictReader(f)
                        new = []
                        for row in reader:
                            try:
                                new.append(float(row.get("multiplier") or row.get("mult") or row.get("value")))
                            except:
                                pass
                        if new:
                            history[:] = new[-LONG_WINDOW:]
                            logging.info("CSV lido: %d valores", len(history))
            except Exception as e:
                logging.error("Erro lendo CSV: %s", e)
        else:
            # simulation mode: generate a new round
            m = simulate_round()
            history.append(m)
            if len(history) > 1000:
                history[:] = history[-1000:]
            logging.info("Nova rodada simulada: %.2fx", m)

        recent = history[-LONG_WINDOW:]
        sig = generate_signal(recent)
        stake = bankroll * MAX_STAKE_PERCENT
        # send signal only when clear ENTER (conservative/aggressive) and not NO_ENTRY
        if sig['action'].startswith("ENTER"):
            text = format_signal(sig, stake, bankroll)
            send_telegram(text)
            # simulate outcome immediately (for user's info) using the next simulated round
            outcome = simulate_round() if MODE.upper()=="SIMULATION" else (history[-1] if history else 1.0)
            target = sig['cashout'] or 1.0
            if outcome >= target:
                profit = stake * (target - 1.0)
                bankroll += profit
                send_telegram(f"Resultado: WIN {outcome}x → lucro R${profit:.2f} | Bankroll: R${bankroll:.2f}")
            else:
                bankroll -= stake
                send_telegram(f"Resultado: LOSE {outcome}x → perda R${stake:.2f} | Bankroll: R${bankroll:.2f}")
        else:
            logging.info("Sem entrada: %s", sig['reason'])
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    try:
        main_loop()
    except KeyboardInterrupt:
        logging.info("Interrompido pelo usuário.")
