# Limits

Araven Proxy shows traffic that actually passes through it and that the client allows it to decrypt.

| Client | Connects | HTTPS bodies |
|---|---|---|
| Your debug Android app that trusts user CAs | Same Wi-Fi, proxy set | Yes |
| Android emulator using `10.0.2.2:8888` | Yes, with CA installed | Yes, if the debug app trusts user CAs |
| Phone browser that uses the Wi-Fi proxy | Often | Yes, after the CA is trusted |
| Desktop browser with proxy and CA | Yes | Yes |
| curl with proxy and CA file | Yes | Yes |
| Play Store / release Android apps | Proxy may connect | Usually no. User CAs are ignored |
| Apps with certificate pinning | TLS often fails | No |
| Apps that ignore the system proxy | No | No |
| Cellular / mobile data | No | No |

A network security config file only applies to the app that includes it. It does not connect every app on the device.

Araven Proxy does not collect Android `logcat`, iOS console logs, or raw TCP and UDP that is not HTTP.
