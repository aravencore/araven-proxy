# Sample backend

Local API used to validate Araven Proxy. It wraps public DummyJSON endpoints.

DummyJSON has no logout. This backend stores the DummyJSON access token in memory and drops it on `POST /logout`.

## Start

```bash
cd tools/araven-proxy/examples/sample-backend
./start
```

The first run creates `.venv` and installs `requirements.txt`.

Health: [http://127.0.0.1:8095/health](http://127.0.0.1:8095/health)

On a phone, use `http://<laptop-lan-ip>:8095`. `./start` prints that URL.

## Stop

```bash
cd tools/araven-proxy/examples/sample-backend
./stop
```

## Demo login

Public DummyJSON sample user:

- username: `emilys`
- password: `emilyspass`

## Endpoints

| Method | Path | Auth |
|---|---|---|
| POST | `/login` | no |
| POST | `/logout` | Bearer token |
| GET | `/me` | Bearer token |
| GET | `/products` | no |
| GET | `/products/{id}` | no |
| GET | `/products/{id}/image` | no |

Do not commit `.venv/`.
