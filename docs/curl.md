# curl and scripts

Any client that honors `HTTP_PROXY` and `HTTPS_PROXY` can use Araven Proxy.

```bash
export HTTP_PROXY=http://LAN_IP:8888
export HTTPS_PROXY=http://LAN_IP:8888
curl --cacert .state/mitmproxy/mitmproxy-ca-cert.pem https://example.com
```

The CA file appears after the first successful start. If the filename differs, use the certificate downloaded from the setup page.

The request shows up in the UI after you sign in.

Do not commit `.state/`. It holds the CA private material and the UI password.
