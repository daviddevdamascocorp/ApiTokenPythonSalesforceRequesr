# -*- coding: utf-8 -*-
import os, sys, time, json, requests, jwt

# Defaults (puedes dejarlos así o cambiarlos)
LOGIN_URL_DEFAULT = "https://test.salesforce.com"
CLIENT_ID_DEFAULT = "3MVG9qfL8b2cTQHI_VuU7Mfmd_JpQ5b2dnU4V72n9KgHNeqvhi4tp_R.8GaEtjJaoV_gQEvyz.rgGWhDnHSK0"
SF_USERNAME_DEFAULT = "integrador@corporaciondamasco.com.uat"  # tu usuario integrador real
PRIVATE_KEY_PATH_DEFAULT = "private_key.pem"  # ruta local al PEM

def get_cfg():
    """Usa variables de entorno si existen; si no, usa los defaults."""
    login_url = os.getenv("LOGIN_URL", LOGIN_URL_DEFAULT)
    client_id = os.getenv("CLIENT_ID", CLIENT_ID_DEFAULT)
    username  = os.getenv("SF_USERNAME", SF_USERNAME_DEFAULT)
    key_path  = os.getenv("PRIVATE_KEY_PATH", PRIVATE_KEY_PATH_DEFAULT)

    # Validaciones mínimas
    for k, v in [("CLIENT_ID", client_id), ("SF_USERNAME", username), ("PRIVATE_KEY_PATH", key_path)]:
        if not v or not str(v).strip():
            print(f"[ERROR] Falta configuración: {k}", file=sys.stderr)
            sys.exit(1)
    return login_url, client_id, username, key_path

def build_assertion(login_url, client_id, username, pem_path):
    with open(pem_path, "rb") as f:
        key = f.read()
    payload = {
        "iss": client_id,
        "sub": username,
        "aud": login_url,             # Sandbox: https://test.salesforce.com | Prod: https://login.salesforce.com
        "exp": int(time.time()) + 180 # 3 minutos
    }
    # PyJWT 2.x devuelve str (en 1.x bytes). Forzamos str:
    token = jwt.encode(payload, key, algorithm="RS256")
    if isinstance(token, bytes):
        token = token.decode("utf-8")
    return token

def request_org_token(login_url, assertion):
    url = f"{login_url.rstrip('/')}/services/oauth2/token"
    data = {
        "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
        "assertion": assertion
    }
    r = requests.post(url, data=data, timeout=30)
    try:
        body = r.json()
    except Exception:
        body = {"raw": r.text}
    if not r.ok:
        raise SystemExit(f"[HTTP {r.status_code}] {body.get('error_description') or body.get('error') or body}")
    return body

def getToken():
    login_url, client_id, username, key_path = get_cfg()
    assertion = build_assertion(login_url, client_id, username, key_path)
    token = request_org_token(login_url, assertion)
    print(json.dumps(token, indent=2))
    return json.dumps(token, indent=2)
    

def main():
    login_url, client_id, username, key_path = get_cfg()
    assertion = build_assertion(login_url, client_id, username, key_path)
    token = request_org_token(login_url, assertion)
    print(json.dumps(token, indent=2))
    '''
    if token.get("access_token"):
        print(f"\norg_access_token = {token['access_token']}")
    if token.get("instance_url"):
        print(f"org_instance_url = {token['instance_url']}")
    '''
if __name__ == "__main__":
    main()