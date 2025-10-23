import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from fastapi.testclient import TestClient

# Ensure project root is on sys.path when executed as a file
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

load_dotenv()

from backend.app import app  # noqa: E402

client = TestClient(app)

def main():
    # Health
    r = client.get("/health")
    print("GET /health:", r.status_code, r.json())

    # Local desejado
    r = client.get("/config/local_desejado")
    print("GET /config/local_desejado:", r.status_code, r.json())

    # Lista imoveis
    r = client.get("/imoveis")
    print("GET /imoveis:", r.status_code, r.json())

if __name__ == "__main__":
    main()
