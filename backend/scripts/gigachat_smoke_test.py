"""
Minimal standalone smoke test for the official GigaChat Python SDK.

Required environment variables:
- GIGACHAT_CREDENTIALS

Optional environment variables:
- GIGACHAT_SCOPE (default: GIGACHAT_API_PERS)
- GIGACHAT_MODEL
- GIGACHAT_CA_BUNDLE_FILE

Run:
- python scripts/gigachat_smoke_test.py
"""

import os
import sys

from gigachat import GigaChat


def main() -> int:
    credentials = os.getenv("GIGACHAT_CREDENTIALS")
    if not credentials:
        print("Error: GIGACHAT_CREDENTIALS environment variable is required.")
        return 1

    scope = os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")
    model = os.getenv("GIGACHAT_MODEL")
    ca_bundle_file = os.getenv("GIGACHAT_CA_BUNDLE_FILE")

    client_kwargs = {
        "credentials": credentials,
        "scope": scope,
        "verify_ssl_certs": False,
    }

    if model:
        client_kwargs["model"] = model

    if ca_bundle_file:
        client_kwargs["ca_bundle_file"] = ca_bundle_file

    try:
        with GigaChat(**client_kwargs) as client:
            response = client.chat("Обалдеть, это реально ты? Ты работаешь? Ответь короткой фразой")
            print("GigaChat response:")
            print(response.choices[0].message.content)
        return 0
    except Exception as error:
        print(f"GigaChat smoke test failed: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
