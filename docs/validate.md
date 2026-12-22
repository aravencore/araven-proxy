# Validate Araven Proxy

Use the sample backend and Android debug app to prove the inspector sees login, logout, products, product detail, and a product image.

The sample backend wraps public DummyJSON APIs. DummyJSON has no logout, so logout is local.

## Start the sample backend

```bash
cd tools/araven-proxy/examples/sample-backend
./start
```

Check [http://127.0.0.1:8095/health](http://127.0.0.1:8095/health).

Stop later with `./stop`.

## Start Araven Proxy

```bash
cd tools/araven-proxy
./araven-proxy start
```

Sign in to the UI printed in the terminal.

## Laptop curl check

```bash
export HTTP_PROXY=http://127.0.0.1:8888
TOKEN=$(curl -s -X POST http://127.0.0.1:8095/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"emilys","password":"emilyspass"}' | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])')
curl -s http://127.0.0.1:8095/me -H "Authorization: Bearer $TOKEN"
curl -s http://127.0.0.1:8095/products
curl -s http://127.0.0.1:8095/products/1
curl -s -o /tmp/product-1.jpg http://127.0.0.1:8095/products/1/image
curl -s -X POST http://127.0.0.1:8095/logout -H "Authorization: Bearer $TOKEN"
```

These calls go to the sample backend. To send them through Araven Proxy as well:

```bash
curl -s -x http://127.0.0.1:8888 -X POST http://127.0.0.1:8095/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"emilys","password":"emilyspass"}'
```

## Android phone

1. Build and install the **debug** sample: [`examples/sample-android`](../examples/sample-android/README.md)
2. Phone and laptop on the same Wi-Fi. Turn mobile data off.
3. Install the Araven Proxy CA and set Wi-Fi proxy to `LAN:8888`. See [Android](android.md).
4. In the sample app, set the backend URL to `http://<laptop-lan-ip>:8095`. If the phone times out, allow TCP 8095 on the laptop firewall. USB fallback: `adb reverse tcp:8095 tcp:8095` and use `http://127.0.0.1:8095`.
5. Login with `emilys` / `emilyspass`.
6. Open a product, then Logout.

Emulator: backend URL `http://10.0.2.2:8095`, proxy `10.0.2.2:8888`. See [Android emulator](android-emulator.md).

## Expected rows in the UI

| Call | What to check |
|---|---|
| `POST /login` | Password in the JSON body is `[REDACTED]` |
| `GET /me` | `Authorization` is `[REDACTED]` |
| `GET /products` | Product list JSON |
| `GET /products/1` | Product detail JSON |
| `GET /products/1/image` | Image request appears. Body preview may be bounded or empty |
| `POST /logout` | `Authorization` is `[REDACTED]` |

After logout, `GET /me` without a token should fail.

## Pass

- The six calls appear in the Araven Proxy UI
- Secrets are redacted
- The Android debug app can complete login → products → detail/image → logout
