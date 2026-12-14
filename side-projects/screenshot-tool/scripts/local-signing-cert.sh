#!/usr/bin/env bash
# local-signing-cert.sh — Create a stable self-signed code signing identity
# in the login keychain, so macOS keeps Screen Recording / Microphone grants
# across rebuilds.
#
# Unlike scripts/create-signing-cert.sh (which is for GitHub Secrets), this one
# is fully non-interactive and only sets up the local machine.
#
# Usage: ./scripts/local-signing-cert.sh
#
# Re-running is safe: it removes an existing certificate with the same name
# first, then recreates it.

set -euo pipefail

CERT_NAME="${1:-ScreenshotTool Self-Signed}"
VALIDITY_DAYS="${2:-3650}"
OUT_DIR="${OUT_DIR:-$(cd "$(dirname "$0")/.." && pwd)/.signing}"
KEYCHAIN="${KEYCHAIN:-$HOME/Library/Keychains/login.keychain-db}"

mkdir -p "$OUT_DIR"
chmod 700 "$OUT_DIR"

info() { printf "▸ %s\n" "$*"; }
ok()   { printf "✔ %s\n" "$*"; }
warn() { printf "⚠ %s\n" "$*" >&2; }

# ---------------------------------------------------------------------------
# Reuse an existing identity if it is already valid
# ---------------------------------------------------------------------------
if security find-identity -v -p codesigning 2>/dev/null | grep -qF "$CERT_NAME"; then
  ok "Signing identity \"$CERT_NAME\" already exists — nothing to do."
  exit 0
fi

# ---------------------------------------------------------------------------
# 1. Generate key + certificate
# ---------------------------------------------------------------------------
info "Generating self-signed certificate \"$CERT_NAME\"…"

cat > "$OUT_DIR/cert.cfg" <<EOF
[ req ]
default_bits       = 2048
distinguished_name = req_dn
prompt             = no
x509_extensions    = codesign

[ req_dn ]
CN = $CERT_NAME
O  = ScreenshotTool

[ codesign ]
basicConstraints = critical, CA:false
keyUsage         = critical, digitalSignature
extendedKeyUsage = critical, codeSigning
EOF

openssl req -x509 -newkey rsa:2048 -nodes -sha256 \
  -keyout "$OUT_DIR/key.pem" \
  -out "$OUT_DIR/cert.pem" \
  -days "$VALIDITY_DAYS" \
  -config "$OUT_DIR/cert.cfg" 2>/dev/null

chmod 600 "$OUT_DIR/key.pem" "$OUT_DIR/cert.pem"
ok "Certificate generated (valid $VALIDITY_DAYS days)"

# ---------------------------------------------------------------------------
# 2. Export as P12 with a random password
# ---------------------------------------------------------------------------
P12_PASSWORD=$(openssl rand -hex 16)
P12_PATH="$OUT_DIR/identity.p12"

openssl pkcs12 -export \
  -out "$P12_PATH" \
  -inkey "$OUT_DIR/key.pem" \
  -in "$OUT_DIR/cert.pem" \
  -name "$CERT_NAME" \
  -passout "pass:$P12_PASSWORD" 2>/dev/null
chmod 600 "$P12_PATH"
printf '%s\n' "$P12_PASSWORD" > "$OUT_DIR/p12-password.txt"
chmod 600 "$OUT_DIR/p12-password.txt"
ok "Exported identity.p12"

# ---------------------------------------------------------------------------
# 3. Import into the login keychain
# ---------------------------------------------------------------------------
info "Importing into login keychain…"

# Remove any stale entries with the same name so re-runs stay clean.
while read -r hash; do
  [[ -n "$hash" ]] || continue
  security delete-identity -Z "$hash" "$KEYCHAIN" >/dev/null 2>&1 || true
done < <(security find-certificate -a -Z -c "$CERT_NAME" "$KEYCHAIN" 2>/dev/null \
           | awk '/SHA-1 hash:/ {print $3}')

security import "$P12_PATH" \
  -k "$KEYCHAIN" \
  -P "$P12_PASSWORD" \
  -T /usr/bin/codesign \
  -T /usr/bin/security \
  --quiet 2>/dev/null || security import "$P12_PATH" -k "$KEYCHAIN" -P "$P12_PASSWORD" -T /usr/bin/codesign
ok "Imported into login keychain"

# ---------------------------------------------------------------------------
# 4. Trust it for code signing (user domain, no sudo)
# ---------------------------------------------------------------------------
info "Trusting certificate for code signing…"
if security add-trusted-cert -r trustRoot -p codeSign -k "$KEYCHAIN" "$OUT_DIR/cert.pem" 2>/dev/null; then
  ok "Trusted for code signing"
else
  warn "Could not set trust automatically."
  warn "Open Keychain Access → \"$CERT_NAME\" → Trust → Code Signing: Always Trust"
fi

# ---------------------------------------------------------------------------
# 5. Verify
# ---------------------------------------------------------------------------
echo
if security find-identity -v -p codesigning 2>/dev/null | grep -qF "$CERT_NAME"; then
  security find-identity -v -p codesigning | grep -F "$CERT_NAME"
  echo
  ok "Ready. The app can now be signed with: codesign -s \"$CERT_NAME\""
else
  warn "Identity is not listed as valid yet."
  echo "  Available code signing identities:"
  security find-identity -v -p codesigning 2>/dev/null | sed 's/^/    /'
  exit 1
fi
