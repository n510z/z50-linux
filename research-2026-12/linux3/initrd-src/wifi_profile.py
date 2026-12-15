"""One opt-in WPA2 profile. Always run as desktop, never as root."""
import json, hashlib, os, socket, sys, tempfile
from pathlib import Path

PROFILE = Path.home() / ".config/z50-wifi.json"

def load():
    try:
        data = json.loads(PROFILE.read_text())
        net, key = data["networkid"], data["password"]
        if 1 <= len(bytes.fromhex(net)) <= 32 and len(bytes.fromhex(key)) == 32 and len(key)==64:
            return dict(networkid=net, password=key, action="join")
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return {}

def save(args):
    raw = args.get("networkid") or args["ssid"].encode().hex()
    secret = args["password"]
    if len(secret) != 64:
        secret = hashlib.pbkdf2_hmac("sha1", secret.encode(), bytes.fromhex(raw), 4096, 32).hex()
    if not 1 <= len(bytes.fromhex(raw)) <= 32 or len(bytes.fromhex(secret)) != 32:
        raise ValueError("profile")
    PROFILE.parent.mkdir(mode=0o700, exist_ok=True)
    with tempfile.NamedTemporaryFile("w",dir=PROFILE.parent,delete=False) as out:
        json.dump(dict(networkid=raw,password=secret),out)
        out.flush()
        os.fsync(out.fileno())
    os.replace(out.name, PROFILE)

def send(args):
    with socket.socket(socket.AF_UNIX) as conn:
        conn.settimeout(100)
        conn.connect("/run/z50-control/socket")
        conn.sendall(json.dumps(args).encode() + b"\n")
        return json.loads(conn.makefile("rb").readline(32768))

if __name__ == "__main__":
    if os.getuid() != 1000:
        sys.exit(2)
    if sys.argv[1:] == ["--import"]:
        fields = dict(s.strip().split("=",1) for s in sys.stdin if "=" in s)
        save(dict(networkid=fields["ssid"],password=fields["psk"]))
        assert load().get("password")==fields["psk"]
        print("PROFILE-SAVED")
    elif sys.argv[1:] == ["--connect"]:
        args = load()
        if args:
            ok = send(args).get("message","").startswith("Wi-Fi connected")
            print("stage=wifi.reconnect", "connected" if ok else "failed")
            sys.exit(0 if ok else 1)
