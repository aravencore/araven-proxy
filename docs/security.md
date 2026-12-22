# Security

Araven Proxy can see HTTP and HTTPS traffic that you route through it. Use it only on devices and apps you own or are authorized to test.

## Run it locally

- Keep the computer and the test device on a network you control
- Do not forward the proxy or UI ports to the public internet. Defaults are 8888 and 9090
- Sign in to the UI. If `ARAVEN_PROXY_PASSWORD` is set in `.env`, start does not print the password value. If Araven generates a password, start prints it
- The UI redacts common secrets before display. Treat captured traffic as sensitive anyway

## Certificate

Each install creates its own Araven Proxy CA, named `Araven Proxy CA` and issued by `Induva Labs Pvt Ltd`. The CA under `.state/` can decrypt HTTPS for any client that trusts it. Do not copy `.state/` into git, chat, or a shared drive. Delete the user CA from the phone when testing is finished.

Araven Proxy Community is Apache-2.0 open source.

## Reporting a problem in Araven Proxy

Report product defects through GitHub issues on https://github.com/aravencore/araven-proxy. Do not attach captured traffic that contains personal data or credentials.
