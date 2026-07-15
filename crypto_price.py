# -*- coding: utf-8 -*-
"""
加密币价采集器（基于 api-integration-playbook）
三数据源：Binance + OKX + CoinGecko（全部公开行情，免key），互相校验。
查 BTC/ETH/SOL 等实时价、24h涨跌，可存 CSV/Markdown。

用法：
    python crypto_price.py                 # 默认查 BTC ETH SOL
    python crypto_price.py BTC ETH SOL DOGE
    python crypto_price.py BTC --save      # 追加一行到 价格记录.csv

说明：
    Binance 主站 api.binance.com 在国内IP返回 451，但公开数据镜像
    data-api.binance.vision 不被墙，本工具用它取币安行情，免代理。
    （币安"下单交易"仍需主站+HMAC签名，那才要挂代理。）
"""
import sys, os, argparse, requests
sys.stdout.reconfigure(encoding="utf-8")

# 币种映射：符号 -> (OKX instId, CoinGecko id)
COINS = {
    "BTC": ("BTC-USDT", "bitcoin"),
    "ETH": ("ETH-USDT", "ethereum"),
    "SOL": ("SOL-USDT", "solana"),
    "DOGE": ("DOGE-USDT", "dogecoin"),
    "BNB": ("BNB-USDT", "binancecoin"),
    "XRP": ("XRP-USDT", "ripple"),
}

def from_binance(sym):
    # 用公开数据镜像 data-api.binance.vision，绕开主站 451 地域限制
    b = COINS[sym][0].replace("-", "")       # BTC-USDT -> BTCUSDT
    try:
        r = requests.get("https://data-api.binance.vision/api/v3/ticker/24hr",
                         params={"symbol": b}, timeout=12)
        if r.status_code != 200:
            return None
        t = r.json()
        return {"usd": float(t["lastPrice"]), "chg": float(t["priceChangePercent"])}
    except Exception:
        return None

def from_okx(sym):
    inst = COINS[sym][0]
    r = requests.get("https://www.okx.com/api/v5/market/ticker",
                     params={"instId": inst}, timeout=12)
    d = r.json()
    if d.get("code") != "0" or not d.get("data"):
        return None
    t = d["data"][0]
    last, open24 = float(t["last"]), float(t["open24h"])
    chg = (last - open24) / open24 * 100 if open24 else 0
    return {"usd": last, "chg": chg}

def from_gecko(syms):
    ids = ",".join(COINS[s][1] for s in syms)
    r = requests.get("https://api.coingecko.com/api/v3/simple/price",
                     params={"ids": ids, "vs_currencies": "usd,cny",
                             "include_24hr_change": "true"}, timeout=15)
    d = r.json()
    out = {}
    for s in syms:
        g = d.get(COINS[s][1], {})
        if g:
            out[s] = {"usd": g.get("usd"), "cny": g.get("cny"),
                      "chg": g.get("usd_24h_change", 0)}
    return out

def main():
    ap = argparse.ArgumentParser(description="加密币价采集器 OKX+CoinGecko")
    ap.add_argument("coins", nargs="*", default=["BTC", "ETH", "SOL"],
                    help="币种符号，如 BTC ETH SOL")
    ap.add_argument("--save", action="store_true", help="追加一行到 价格记录.csv")
    args = ap.parse_args()
    syms = [c.upper() for c in args.coins]
    unknown = [s for s in syms if s not in COINS]
    if unknown:
        print(f"⚠ 暂不支持：{unknown}（可在脚本 COINS 里加映射）")
        syms = [s for s in syms if s in COINS]
    if not syms:
        sys.exit("没有可查的币种")

    gecko = from_gecko(syms)
    print(f"\n{'币种':<6}{'Binance($)':>13}{'OKX($)':>12}{'Gecko($)':>13}{'人民币(¥)':>13}{'24h涨跌':>11}")
    print("-" * 68)
    rows = []
    for s in syms:
        b = from_binance(s) or {}
        o = from_okx(s) or {}
        g = gecko.get(s, {})
        bn_p = b.get("usd")
        okx_p = o.get("usd")
        gk_p = g.get("usd")
        cny = g.get("cny")
        chg = g.get("chg", b.get("chg", o.get("chg", 0))) or 0
        arrow = "▲" if chg >= 0 else "▼"
        bn_s = f"{bn_p:,.2f}" if bn_p else "—"
        okx_s = f"{okx_p:,.2f}" if okx_p else "—"
        gk_s = f"{gk_p:,.2f}" if gk_p else "—"
        cny_s = f"{cny:,.0f}" if cny else "—"
        print(f"{s:<6}{bn_s:>13}{okx_s:>12}{gk_s:>13}{cny_s:>13}{arrow}{abs(chg):>8.2f}%")
        rows.append([s, bn_p, okx_p, gk_p, cny, round(chg, 2)])

    if args.save:
        import csv, datetime  # datetime 仅取本地时间戳记录用
        fn = "价格记录.csv"
        new = not os.path.exists(fn)
        with open(fn, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["时间", "币种", "Binance_USD", "OKX_USD", "Gecko_USD", "CNY", "24h涨跌%"])
            ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            for r in rows:
                w.writerow([ts] + r)
        print(f"\n✅ 已追加 {len(rows)} 行到 {os.path.abspath(fn)}")
    print("\n数据源：Binance(镜像) + OKX + CoinGecko。价格实时波动，仅供参考，非投资建议。")

if __name__ == "__main__":
    main()
