from __future__ import annotations
import time
from datetime import datetime
from typing import Dict, Any
import ccxt
import pandas as pd
import config
from indicators import ema, rsi, bollinger_bands
from notifier import notify, send_telegram_message

def build_exchange() -> ccxt.Exchange:
    return ccxt.bitget({
        "enableRateLimit": True, 
        "options": {"defaultType": "spot"}
    })

def fetch_ohlcv_df(exchange: ccxt.Exchange, symbol: str) -> pd.DataFrame:
    rows = exchange.fetch_ohlcv(symbol, timeframe=config.TIMEFRAME, limit=config.CANDLE_LIMIT)
    if not rows: raise ValueError(f"Không lấy được dữ liệu cho {symbol}")
    return pd.DataFrame(rows, columns=["ts", "open", "high", "low", "close", "volume"])

def evaluate_symbol(df: pd.DataFrame) -> Dict[str, Any]:
    close = pd.to_numeric(df["close"], errors="coerce")
    volume = pd.to_numeric(df["volume"], errors="coerce")
    
    df["ema9"] = ema(close, config.EMA_FAST)
    df["ema21"] = ema(close, config.EMA_SLOW)
    df["rsi"] = rsi(close, config.RSI_PERIOD)
    df["avg_vol"] = volume.rolling(window=20).mean()

    row = df.iloc[-1]
    prev_row = df.iloc[-2]
    
    price = float(row["close"])
    ema9, ema21 = float(row["ema9"]), float(row["ema21"])
    rsi_val, vol, avg_vol = float(row["rsi"]), float(row["volume"]), float(row["avg_vol"])
    dp = ((row["close"] - row["open"]) / row["open"]) * 100

    # LOGIC TÍN HIỆU 
    sig = "HOLD"
    action = "Thị trường đang đi ngang. Quan sát thêm."
    emoji = "🟡"

    if ema9 > ema21:
        emoji = "🟢"
        if prev_row["ema9"] <= prev_row["ema21"]:
            sig = "GOLDEN_CROSS"
            action = "🌟 GIAO CẮT VÀNG: Tín hiệu MUA mạnh!"
        elif rsi_val > 70:
            sig = "OVERBOUGHT"
            action = "⚠️ QUÁ MUA: Giá đang cao, hạn chế đu lệnh."
        else:
            sig = "UPTREND"
            action = "🚀 UPTREND: Xu hướng tăng bền vững."
            
    elif ema9 < ema21:
        emoji = "🔴"
        if prev_row["ema9"] >= prev_row["ema21"]:
            sig = "DEATH_CROSS"
            action = "💀 GIAO CẮT TỬ THẦN: Thoát hàng ngay!"
        else:
            sig = "DOWNTREND"
            action = "🆘 DOWNTREND: Rủi ro cao, đứng ngoài."

    # Cảnh báo Volume
    if vol > avg_vol * 1.8:
        action += "\n⚡ CẢNH BÁO: Có dòng tiền đột biến!"
        sig += "_VOL"

    return {
        "last_price": price, "ema9": ema9, "ema21": ema21,
        "rsi": rsi_val, "vol": vol, "avg_vol": avg_vol, "dp": dp,
        "final_signal": sig, "action_text": action, "emoji": emoji
    }

def print_decision(symbol: str, decision: Dict[str, Any]) -> None:
    now = datetime.now().strftime("%H:%M:%S - %d/%m/%Y")
    
    # Lưu ý: Các mục quan trọng được bao quanh bởi dấu * để in đậm
    message = (
        f"📊 *ROBO-ADVISOR SIGNAL*\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"{decision['emoji']} *Mã:* {symbol}\n"
        f"💰 *Giá:* {decision['last_price']:.4f} USDT\n"
        f"📈 *Biến động:* {decision['dp']:+.2f}%\n"
        f"📊 *RSI:* {decision['rsi']:.2f}\n"
        f"📉 *EMA9:* {decision['ema9']:.2f}\n"
        f"📉 *EMA21:* {decision['ema21']:.2f}\n"
        f"🔊 *Volume:* {decision['vol']:.1f}\n"
        f"⏰ *Giờ:* {now}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"👉 *HÀNH ĐỘNG:* {decision['action_text']}"
    )
    
    notify(f"[{symbol}] Gửi tín hiệu: {decision['final_signal']}")
    send_telegram_message(message)

def main() -> None:
    ex = build_exchange()
    last_signals = {}
    
    print("🚀 Bot Advisor đã sẵn sàng! Đang quét tín hiệu...")
    
    while True:
        for sym in config.SYMBOLS:
            try:
                df = fetch_ohlcv_df(ex, sym)
                dec = evaluate_symbol(df)
                current_sig = dec["final_signal"]
                
                # BÁO KHI THAY ĐỔI TÍN HIỆU 
                if sym not in last_signals or last_signals[sym] != current_sig:
                    if "HOLD" not in current_sig:
                        print_decision(sym, dec)
                        last_signals[sym] = current_sig
                
            except Exception as e:
                print(f"❌ Lỗi quét {sym}: {e}")
        
        time.sleep(config.POLL_SECONDS)

if __name__ == "__main__":
    main()