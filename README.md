# crypto-price-tool

**三数据源实时查 BTC/ETH/SOL 等加密货币价格，互相校验防单点错价。**
Real-time crypto prices from three independent sources, cross-validated to catch any single-source error.

```bash
python crypto_price.py BTC ETH SOL

币种     Binance($)      OKX($)     Gecko($)     人民币(¥)     24h涨跌
--------------------------------------------------------------------
BTC       67,234.50   67,240.10   67,238.00      487,120  ▲  2.14%
ETH        3,412.80    3,413.50    3,412.00       24,720  ▲  1.87%
SOL          148.32      148.40      148.28        1,076  ▼  0.42%
```

## 为什么做 / Why

查币价的工具很多，但单一数据源可能因为地区限流、接口延迟出现错价。这个工具**同时查三个源**（Binance 镜像 + OKX + CoinGecko），一眼对比就知道哪个数字不对劲，顺便还换算成人民币。

Single-source price tools can silently return stale or region-limited data. This tool queries three independent sources at once so a bad number stands out immediately, plus a CNY conversion for convenience.

## 特性 / Features

- 🔀 **三源互验**：Binance（公开数据镜像，绕开国内 451 限制）+ OKX + CoinGecko
- 💴 **自动换算人民币**
- 📊 **CSV 记录**：加 `--save` 把结果追加存档，方便后续画图/复盘
- 🔑 **零 API key**：三个源都是公开行情接口，不需要注册

## 安装 / Install

```bash
pip install requests
```

## 用法 / Usage

```bash
python crypto_price.py                 # 默认查 BTC ETH SOL
python crypto_price.py BTC ETH SOL DOGE BNB XRP
python crypto_price.py BTC --save      # 追加一行到 价格记录.csv
```

## License

MIT © 2026 Cindy Yisa
