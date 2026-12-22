# Android debug trust

A `network_security_config.xml` file changes trust for **that app only**. It does not make every app on the phone visible to Araven Proxy.

Put user-CA trust in the **debug** source set, for example `src/debug/res/xml/network_security_config.xml`:

```xml
<?xml version="1.0" encoding="utf-8"?>
<network-security-config>
    <debug-overrides>
        <trust-anchors>
            <certificates src="user" />
            <certificates src="system" />
        </trust-anchors>
    </debug-overrides>
</network-security-config>
```

Reference that file from the debug manifest with `android:networkSecurityConfig`.

Release builds should keep trusting system certificates only. Do not ship user-CA trust in a Play Store build.

This file still does not help if the app:

- ignores the system or Wi-Fi proxy
- pins certificates
- is running on cellular while the proxy is a Wi-Fi setting

Rebuild the debug app after changing the config.
