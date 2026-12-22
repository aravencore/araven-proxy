# Android sample app

Debug client for Araven Proxy validation. It talks to the local sample backend.

## Open and install

1. Open this folder in Android Studio: `tools/araven-proxy/examples/sample-android`
2. Run the **debug** variant on a phone or emulator.
3. On a physical phone, set the backend URL to `http://<laptop-lan-ip>:8095`. Include `http://`.
4. Emulator default is `http://10.0.2.2:8095`.

Or build from this folder:

```bash
./gradlew :app:assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

The debug build trusts user-installed CAs. Do not use a release build for proxy validation.

Demo login: `emilys` / `emilyspass`

## Phone cannot reach port 8095

The laptop firewall can allow ping and the Araven UI on **9090**, and still drop **8095**. Allow the sample backend from the LAN, then retry:

```bash
sudo ufw allow from 192.168.0.0/24 to any port 8095 proto tcp
```

USB debug path, while the phone is plugged in:

```bash
adb reverse tcp:8095 tcp:8095
```

Then set the sample app backend URL to `http://127.0.0.1:8095`.

## Network logs

```bash
adb logcat -s AravenSample
```

Login first calls `/health`, then `/login` and `/me`. Failures also appear on the login screen.
