"""First-run setup and start of the local network edition (used by start.bat)."""
import getpass
import os
import secrets
import socket
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SETTINGS = ROOT / ".env.local"


def ask_new_settings() -> dict[str, str]:
    database = Path(os.environ.get("UMRAH_DB") or ROOT / "umrah.db")
    print("\n=== Premiere installation ===")
    if database.exists():
        print("Une base de donnees existe : collez son UMRAH_SECRET (obligatoire).")
        secret = input("UMRAH_SECRET: ").strip()
    else:
        print("Ancienne cle UMRAH_SECRET ? Collez-la. Sinon appuyez sur Entree.")
        secret = input("UMRAH_SECRET: ").strip() or secrets.token_urlsafe(48)
    if len(secret) < 32:
        sys.exit("La cle doit contenir au moins 32 caracteres.")
    print("Choisissez le mot de passe (12 caracteres minimum, invisible pendant la saisie).")
    password = getpass.getpass("Mot de passe: ")
    if len(password) < 12 or password != getpass.getpass("Repetez: "):
        sys.exit("Mot de passe trop court ou different. Relancez.")
    return {"UMRAH_SECRET": secret, "UMRAH_ADMIN_PASSWORD": password}


def load_settings() -> None:
    if not SETTINGS.exists():
        values = ask_new_settings()
        SETTINGS.write_text("".join(f"{k}={v}\n" for k, v in values.items()), encoding="utf-8")
        print(f"Enregistre dans {SETTINGS.name}. Copiez ce fichier en lieu sur (cle USB).")
    for line in SETTINGS.read_text(encoding="utf-8-sig").splitlines():
        key, separator, value = line.partition("=")
        if separator:
            os.environ[key.strip()] = value
    os.environ["UMRAH_LOGIN"] = "1"


def lan_address() -> str:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            # No packet is sent; this only selects the outgoing interface.
            probe.connect(("10.255.255.255", 1))
            return probe.getsockname()[0]
        except OSError:
            return "127.0.0.1"


if __name__ == "__main__":
    load_settings()
    port = os.environ.get("UMRAH_PORT") or "8000"
    print("\n" + "=" * 56)
    print(f"  Sur ce PC          : http://127.0.0.1:{port}")
    print(f"  Sur le reseau local: http://{lan_address()}:{port}")
    print("  Gardez cette fenetre ouverte. Ctrl+C pour arreter.")
    print("=" * 56 + "\n", flush=True)
    from local.run import main
    main()
