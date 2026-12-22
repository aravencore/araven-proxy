# Desktop browser

Use this to inspect Chrome on this computer.

Use the computer Wi-Fi or LAN IP. Do not use `127.0.0.1`.

## Connect

1. Start Araven Proxy.
2. Open the setup page Web tab.
3. Download the CA from the setup page, or:

```bash
curl -o araven-proxy-ca.cer http://LAN_IP:9090/cert
```

4. Install the CA:

```bash
sudo cp araven-proxy-ca.cer /usr/local/share/ca-certificates/araven-proxy-ca.crt
sudo update-ca-certificates
```

5. Import the certificate in Chrome: copy `chrome://certificate-manager/` and paste it in the browser address bar, import `araven-proxy-ca.cer`, and trust it for websites.
6. Set Network Proxy: Ubuntu Settings → Network → Network Proxy → Manual. Host `LAN_IP`, port `8888` for HTTP and HTTPS. Do not add a trailing space.
7. Restart Chrome and open the website. Requests appear in the Araven Proxy UI.

## Disconnect

1. Set Network Proxy to Off.
2. Clear shell proxy variables if you set them:

```bash
unset HTTP_PROXY HTTPS_PROXY
```

3. Remove the CA:

```bash
sudo rm -f /usr/local/share/ca-certificates/araven-proxy-ca.crt
sudo update-ca-certificates --fresh
```

Remove the certificate from Chrome as well if you imported it there.
