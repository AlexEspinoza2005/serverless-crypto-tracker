import os
import json
import requests
from binance.spot import Spot

# Traer llaves de los Secrets de GitHub
api_key = os.environ.get("BINANCE_API_KEY")
api_secret = os.environ.get("BINANCE_SECRET_KEY")
tg_token = os.environ.get("TELEGRAM_TOKEN")
chat_id = os.environ.get("TELEGRAM_CHAT_ID")

def main():
    if not api_key:
        print("Faltan credenciales. Revisa los Secrets.")
        return

    # Conectar a Binance
    client = Spot(api_key=api_key, api_secret=api_secret)
    account = client.account()
    balances = account['balances']
    
    # Obtener precios
    tickers = {t['symbol']: float(t['price']) for t in client.ticker_price()}
    total_usdt = 0.0
    message_lines = ["📊 *Tu Resumen Diario de Binance* 📊\n"]
    
    for b in balances:
        total_coin = float(b['free']) + float(b['locked'])
        if total_coin > 0:
            asset = b['asset']
            if asset == 'USDT':
                total_usdt += total_coin
                if total_coin > 1.0:
                    message_lines.append(f"💵 *USDT*: ${total_coin:.2f}")
            else:
                symbol = f"{asset}USDT"
                if symbol in tickers:
                    value = total_coin * tickers[symbol]
                    if value > 1.0:
                        total_usdt += value
                        message_lines.append(f"🔸 *{asset}*: {total_coin:.4f} (${value:.2f})")
    
    # Historial PnL
    history_file = 'history.json'
    prev_total = 0.0
    if os.path.exists(history_file):
        with open(history_file, 'r') as f:
            data = json.load(f)
            prev_total = data.get('last_total', 0.0)
    
    if prev_total > 0:
        diff = total_usdt - prev_total
        pct = (diff / prev_total) * 100
        sign = "+" if diff >= 0 else ""
        message_lines.append(f"\n💰 *Valor Total Hoy*: ${total_usdt:.2f}")
        message_lines.append(f"📉 *Valor Ayer*: ${prev_total:.2f}")
        message_lines.append(f"⚖️ *Balance 24h*: {sign}${diff:.2f} ({sign}{pct:.2f}%)")
    else:
        message_lines.append(f"\n💰 *Valor Total Hoy*: ${total_usdt:.2f}")
    
    with open(history_file, 'w') as f:
        json.dump({'last_total': total_usdt}, f)
    
    # Enviar a Telegram
    final_message = "\n".join(message_lines)
    url = f"https://api.telegram.org/bot{tg_token}/sendMessage"
    requests.post(url, json={"chat_id": chat_id, "text": final_message, "parse_mode": "Markdown"})
    print("¡Mensaje enviado a Telegram!")

if __name__ == '__main__':
    main()
