# iOS

Use this for an iPhone or iPad on the same Wi-Fi as the computer running Araven Proxy.

## Connect

1. Start Araven Proxy and open the setup page in Safari on the phone.
2. Download the CA certificate.
3. Install the profile: Settings → Profile Downloaded, or Settings → General → VPN & Device Management → Install. Downloading the CA is not the same as installing it.
4. Enable full trust: Settings → General → About → Certificate Trust Settings → Enable full trust.
5. Set the proxy: Settings → Wi-Fi → i → Configure Proxy → Manual.
6. Server = the computer LAN IP. Port = **8888**, unless you changed it.
7. Open a website in Safari and confirm the request appears in the Araven Proxy UI.

Apps that pin certificates will not show HTTPS bodies.

## Disconnect

Set HTTP Proxy to **Off**. Remove the profile and turn off the certificate trust when testing is finished.
