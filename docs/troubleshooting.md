# Troubleshooting

| Problem | What to do |
|---|---|
| UI asks for a password you do not know | Use the **Password** line printed by `araven-proxy start`, or the value in `.env` if start says `set in .env` |
| No rows in the UI | Same Wi-Fi, proxy set to the printed host and port, Araven Proxy still running |
| Phone cannot open setup | Use the LAN **Setup** URL, not `127.0.0.1`. Restart with `--advertise-host` if the printed IP is wrong |
| Setup page shows `127.0.0.1` | Restart without forcing localhost, or pass `--advertise-host` with the computer Wi-Fi IP |
| HTTPS or SSL errors | Install the CA. For your own Android app, use a debug build that trusts user CAs |
| App works but the UI stays empty | The app is not using the proxy. Confirm Wi-Fi proxy is Manual |
| Emulator cannot reach the computer | Use `10.0.2.2:8888`, not `localhost` |
| Port already in use | Set `ARAVEN_PROXY_PROXY_PORT` and `ARAVEN_PROXY_UI_PORT` in `.env`, or start with `--proxy-port 8082 --ui-port 9092` |
| Pages hang and start says already supervised | The process was stopped with Ctrl+Z. Run `araven-proxy status`, then `fg`, or `araven-proxy stop` and start again |
| Certificate download returns 503 | Wait a few seconds after the first start, then refresh |
| Phone on mobile data | Turn the Wi-Fi proxy off. Cellular does not use this proxy |

## After testing

Set the device proxy to None and remove the user CA.
