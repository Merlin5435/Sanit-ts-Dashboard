"""Start:  python -m dashboard            (Testversion mit simulierten Daten, öffnet den Browser)
        python -m dashboard --kein-browser
        python -m dashboard abgleich   (einmal abgleichen und Ergebnis ausgeben)
"""
from __future__ import annotations

import logging
import os
import sys
import threading
import webbrowser
from datetime import date

from werkzeug.serving import make_server

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from dashboard.app.config import lade_config, lade_env_datei  # noqa: E402

lade_env_datei(os.path.join(ROOT, "dashboard", ".env"))

from dashboard.app.dienst import Dienst  # noqa: E402
from dashboard.app.speicher import Speicher  # noqa: E402
from dashboard.app.web import create_app  # noqa: E402
from topm_gateway.config import GraphConfig, San6Config  # noqa: E402
from topm_gateway.graph_client import GraphClient  # noqa: E402
from topm_gateway.san6_client import San6Client  # noqa: E402


def _im_hintergrund(app) -> str:
    srv = make_server("127.0.0.1", 0, app, threaded=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{srv.server_port}"


def baue_dienst_echt(cfg, db_pfad: str | None = None) -> Dienst:
    """Vollversion: echtes san6 und Microsoft 365, Zugangsdaten aus dashboard/.env."""
    e = lambda n, d="": os.environ.get(n, d).strip()  # noqa: E731
    fehlt = [n for n in ("SAN6_BASE_URL", "SAN6_COMPANY", "SAN6_PRODUCT", "SAN6_MANDANT", "SAN6_SYS", "SAN6_PASSWORD",
                         "GRAPH_TENANT_ID", "GRAPH_CLIENT_ID", "GRAPH_CLIENT_SECRET", "CHEF_POSTFACH", "DASHBOARD_PASSWORT")
             if not e(n)]
    if fehlt:
        raise SystemExit("In dashboard/.env fehlen: " + ", ".join(fehlt))
    san6 = San6Client(San6Config(base_url=e("SAN6_BASE_URL"), company=e("SAN6_COMPANY"), product=e("SAN6_PRODUCT"),
                                 mandant=e("SAN6_MANDANT"), sys=e("SAN6_SYS"), password=e("SAN6_PASSWORD"),
                                 auth_mode=e("SAN6_AUTH_MODE", "md5"), md5_basis=e("SAN6_MD5_BASIS", "ohne_api"),
                                 verify_tls=e("SAN6_VERIFY_TLS", "true").lower() != "false"))
    graph = GraphClient(GraphConfig(tenant_id=e("GRAPH_TENANT_ID"), client_id=e("GRAPH_CLIENT_ID"),
                                    client_secret=e("GRAPH_CLIENT_SECRET")))
    return Dienst(cfg, san6, graph, Speicher(db_pfad or cfg.db_pfad), zusatz_url=cfg.zusatz_url)


def zertifikat(ordner: str) -> tuple[str, str]:
    """Erzeugt beim ersten Start ein eigenes (selbst signiertes) Zertifikat für HTTPS."""
    import datetime as dt
    import socket as so
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID
    os.makedirs(ordner, exist_ok=True)
    crt, key = os.path.join(ordner, "dashboard.crt"), os.path.join(ordner, "dashboard.key")
    if os.path.exists(crt) and os.path.exists(key):
        return crt, key
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    import ipaddress
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, so.gethostname())])
    ips = {"127.0.0.1"}
    try:
        ips.update(so.gethostbyname_ex(so.gethostname())[2])
    except OSError:
        pass
    ips.update(x for x in os.environ.get("DASHBOARD_ADRESSE", "").split(",") if x.strip())
    namen = [x509.DNSName(so.gethostname()), x509.DNSName("localhost")]
    for ip in sorted(ips):
        try:
            namen.append(x509.IPAddress(ipaddress.ip_address(ip.strip())))
        except ValueError:
            namen.append(x509.DNSName(ip.strip()))
    jetzt = dt.datetime.now(dt.timezone.utc)
    c = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(k.public_key())
         .serial_number(x509.random_serial_number()).not_valid_before(jetzt).not_valid_after(jetzt + dt.timedelta(days=3650))
         .add_extension(x509.SubjectAlternativeName(namen), False)
         .sign(k, hashes.SHA256()))
    open(crt, "wb").write(c.public_bytes(serialization.Encoding.PEM))
    open(key, "wb").write(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL,
                                          serialization.NoEncryption()))
    return crt, key


def baue_dienst(cfg, db_pfad: str | None = None, heute: date | None = None) -> Dienst:
    if cfg.modus == "echt":
        return baue_dienst_echt(cfg, db_pfad)
    from dashboard.testwelt import anbieter_sim, graph_sim, san6_sim
    from dashboard.testwelt.welt import Welt
    welt = Welt(heute=heute or date.today())
    s6_url = _im_hintergrund(san6_sim.create_app(welt, "TEST")) + "/inhouse.top"
    gr_url = _im_hintergrund(graph_sim.create_app(welt))
    zu_url = _im_hintergrund(anbieter_sim.create_app(welt))
    san6 = San6Client(San6Config(base_url=s6_url, company="Testwelt", product="san6Test", mandant="Test", sys="50",
                                 password="TEST", auth_mode="md5"))
    graph = GraphClient(GraphConfig(tenant_id="test", client_id="test", client_secret="test",
                                    authority=gr_url, base_url=gr_url + "/v1.0"))
    return Dienst(cfg, san6, graph, Speicher(db_pfad or cfg.db_pfad), heute=lambda: welt.heute, welt=welt, zusatz_url=zu_url)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    cfg = lade_config()
    args = sys.argv[1:]
    if args and args[0] == "abgleich":
        b = baue_dienst(cfg, db_pfad=":memory:").abgleich()
        print(("OHNE KI" if b["ohne_ki"] else f"KI: {b['modell']}") + f" – {b['zusammenfassung']}")
        for i, p in enumerate(b["punkte"], 1):
            print(f"{i}. [{p['dringlichkeit']}] {p['titel']} – {p['begruendung']}")
        for f in b["fehler"]:
            print("Fehler:", f)
        return
    echt = cfg.modus == "echt"
    schema = "https" if cfg.https else "http"
    url = f"{schema}://127.0.0.1:{cfg.port}"
    # Läuft das Dashboard schon (z. B. in einem anderen Fenster)? Dann nur den Browser öffnen.
    import socket
    with socket.socket() as sock:
        if sock.connect_ex(("127.0.0.1", cfg.port)) == 0:
            print(f"\n  Das Dashboard läuft bereits: {url}\n  Der Browser wird geöffnet. Dieses Fenster kann geschlossen werden.\n")
            if "--kein-browser" not in args:
                webbrowser.open(url)
            return
    if echt and not cfg.passwort:
        raise SystemExit("Vollversion: DASHBOARD_PASSWORT in dashboard/.env setzen.")
    if not echt:  # Testversion: jeder Start beginnt mit einer frischen Testwelt
        db = cfg.db_pfad
        if os.path.exists(db):
            try:
                os.remove(db)
            except OSError:
                print("  Hinweis: Alte Testdaten sind noch gesperrt, sie werden weiterverwendet.")
    dienst = baue_dienst(cfg)
    dienst.starte_zeitplan()
    app = create_app(dienst)
    ssl = zertifikat(os.path.join(os.path.dirname(os.path.abspath(cfg.db_pfad)), "zertifikat")) if cfg.https else None
    print(f"\n  KI-Dashboard ({'Vollversion' if echt else 'Testversion'}) läuft: {schema}://{cfg.host}:{cfg.port}")
    print("  KI: " + ("verbunden (" + cfg.modell + ")" if cfg.ki_aktiv else "NICHT verbunden – ANTHROPIC_API_KEY in dashboard/.env eintragen"))
    print("  Beenden mit Strg+C\n")
    if "--kein-browser" not in args:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    make_server(cfg.host, cfg.port, app, threaded=True, ssl_context=ssl).serve_forever()


if __name__ == "__main__":
    main()
