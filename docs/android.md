# Android

Use this when a physical Android phone is on the same Wi-Fi as the computer running Araven Proxy.

## Connect

1. Start Araven Proxy and sign in to the UI.
2. On the phone, scan the QR code or open the setup URL. The setup page does not need the UI password.
3. Download the CA certificate.
4. Install it: Settings → Security → Encryption & credentials → Install a certificate → CA certificate. Confirm the warning.
5. Edit the Wi-Fi network: Proxy = **Manual**.
6. Host = the computer LAN IP from the setup page. Port = **8888**, unless you changed it.
7. Optional USB debugging path: Settings → About phone → tap Build number 7 times → Developer options → USB debugging. Connect the phone by USB, then:

```bash
adb devices
adb shell settings put global http_proxy LAN_IP:8888
```

8. Open the app you are testing.
9. Watch the request list in the browser.

A webpage cannot install the certificate or change the Wi-Fi proxy for you. Those prompts are normal.

## HTTPS from your own app

Android apps that target API 24 or higher do not trust a user-installed CA unless the app allows it. A debug build of your app can trust user CAs. See [Android debug trust](android-app-debug.md).

Release builds from the Play Store usually will not show HTTPS bodies. Apps that pin certificates will not show them either.

## Cellular

The Wi-Fi proxy setting does not apply on mobile data. Turn the proxy off before testing on cellular.

## Disconnect

Set the Wi-Fi proxy to **None**. If you used the USB debugging commands, also run:

```bash
adb shell settings put global http_proxy :0
```

Remove the user CA from Trusted credentials → User when testing is finished.
