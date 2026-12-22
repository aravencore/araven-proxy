# Android emulator

The Android emulator reaches the host computer at `10.0.2.2`, not at `localhost` and not at the LAN IP. Use one proxy address: `10.0.2.2:8888`.

## Connect

1. Start Araven Proxy on the host.
2. Open the setup page and copy the **Android emulator** proxy: `10.0.2.2:8888`.
3. Find the emulator name:

```bash
adb devices -l
```

4. Set the emulator proxy. Replace `emulator-5554` with the name from `adb devices -l`:

```bash
adb -s emulator-5554 shell settings put global http_proxy 10.0.2.2:8888
```

5. Install the CA on the emulator the same way as on a phone.
6. Open the UI on the host at `http://127.0.0.1:9090`.
7. Use the app in the emulator.

You can also set the emulator Wi-Fi or extended-controls proxy to host `10.0.2.2` and port `8888`.

Turn the proxy off after testing:

```bash
adb shell settings put global http_proxy :0
```

If your debug app must trust the user CA, follow [Android debug trust](android-app-debug.md).
