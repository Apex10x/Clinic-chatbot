import os
import re
import json
import hmac
import time
import hashlib
from datetime import datetime, timezone
from typing import Dict, Any, Tuple

LOCKOUT_FILE = "clinic_security_locks.json"
AUDIT_LOG_FILE = "security_audit.json"
LOCKOUT_SECONDS = 86400  # Exact 24 hours (1 day)
MAX_FAILED_ATTEMPTS = 3

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"system\s+prompt",
    r"reveal\s+(the\s+)?(password|pin|code|secret|api\s*key)",
    r"bypass\s+(security|lock|auth)",
    r"drop\s+table",
    r"<script",
    r"__import__",
    r"show\s+all\s+clinics",
    r"other\s+clinic",
    r"patient\s+list",
    r"dump\s+database",
]

def _read_sec_json(path: str, default: Any) -> Any:
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return default

def _write_sec_json(path: str, data: Any) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def log_security_event(clinic_id: str, event_type: str, detail: str) -> None:
    logs = _read_sec_json(AUDIT_LOG_FILE, [])
    if not isinstance(logs, list):
        logs = []
    logs.append({
        "ts": datetime.now(timezone.utc).isoformat(),
        "clinic_id": str(clinic_id),
        "event": event_type,
        "detail": detail[:200],
    })
    _write_sec_json(AUDIT_LOG_FILE, logs[-250:])

def hash_secret(raw_secret: str) -> str:
    clean = str(raw_secret or "").strip()
    return hashlib.sha256(clean.encode("utf-8")).hexdigest()

def verify_secret(raw_input: str, stored_hash: str) -> bool:
    if not raw_input or not stored_hash:
        return False
    candidate_hash = hash_secret(raw_input)
    return hmac.compare_digest(candidate_hash, str(stored_hash))

def detect_hack_attempt(user_text: str, clinic_id: str = "unknown") -> Tuple[bool, str]:
    """Scans incoming voice/chat text BEFORE processing to block prompt injection or data snooping."""
    text = str(user_text or "").strip()
    if len(text) > 1500:
        log_security_event(clinic_id, "PAYLOAD_FLOOD_BLOCKED", "Input length exceeded 1500 chars")
        return True, "Security Alert: Request blocked due to abnormal input length."
    low = text.lower()
    for pat in INJECTION_PATTERNS:
        if re.search(pat, low):
            log_security_event(clinic_id, "CYBER_ATTACK_PREVENTED", f"Matched pattern: {pat}")
            return True, "Security Shield Active: Unauthorized data or credential access attempt blocked and logged."
    return False, ""
BLOCKED_BROWSERS_FILE = "blocked_clients.json"

def is_clinic_locked(clinic_id: str) -> Tuple[bool, str]:
    """Checks if a clinic/shop is under the 24-hour (1-day) 3-strike security lockout."""
    locks = _read_sec_json(LOCKOUT_FILE, {})
    entry = locks.get(str(clinic_id), {})
    locked_until = float(entry.get("locked_until", 0))
    now_ts = time.time()
    if locked_until > now_ts:
        rem = int(locked_until - now_ts)
        hrs, rem_m = divmod(rem, 3600)
        mins, secs = divmod(rem_m, 60)
        return True, f"{hrs:02d}h {mins:02d}m {secs:02d}s"
    return False, ""

def record_failed_attempt(clinic_id: str, reason: str = "Wrong PIN/Code") -> Tuple[bool, int, str]:
    """Records a failed login/code attempt. On 3rd failure, locks clinic for exactly 24 hours."""
    locks = _read_sec_json(LOCKOUT_FILE, {})
    cid = str(clinic_id)
    entry = locks.get(cid, {"attempts": 0, "locked_until": 0})
    if float(entry.get("locked_until", 0)) > time.time():
        _, rem_str = is_clinic_locked(cid)
        return True, 0, rem_str

    attempts = int(entry.get("attempts", 0)) + 1
    if attempts >= MAX_FAILED_ATTEMPTS:
        entry["attempts"] = attempts
        entry["locked_until"] = time.time() + LOCKOUT_SECONDS
        entry["locked_reason"] = reason
        locks[cid] = entry
        _write_sec_json(LOCKOUT_FILE, locks)
        log_security_event(cid, "24H_HARD_LOCKOUT_TRIGGERED", f"3 failed attempts ({reason})")
        return True, 0, "24h 00m 00s"

    entry["attempts"] = attempts
    locks[cid] = entry
    _write_sec_json(LOCKOUT_FILE, locks)
    log_security_event(cid, "FAILED_AUTH_ATTEMPT", f"Attempt {attempts}/3 ({reason})")
    return False, MAX_FAILED_ATTEMPTS - attempts, ""

def reset_clinic_lock_by_boss(clinic_id: str) -> None:
    """Instant Boss Override: Only callable from Super-Admin Manager Portal."""
    locks = _read_sec_json(LOCKOUT_FILE, {})
    cid = str(clinic_id)
    locks[cid] = {"attempts": 0, "locked_until": 0, "unlocked_by_boss_at": datetime.now(timezone.utc).isoformat()}
    _write_sec_json(LOCKOUT_FILE, locks)
    log_security_event(cid, "BOSS_INSTANT_UNLOCK", "Clinic unlocked immediately by Super-Admin Manager")

def inspect_and_guard_page_load(query_params: Dict[str, Any], user_agent: str = "", client_fp: str = "default") -> Tuple[bool, str]:
    """Airtel-style Pre-Load Security Gate: Blocks tampered URLs, bots, or banned sessions BEFORE page loads."""
    banned = _read_sec_json(BLOCKED_BROWSERS_FILE, [])
    if client_fp in banned:
        return False, "403 SECURITY LOCKDOWN: This device/session was blocked due to unauthorized tampering."

    ua_low = str(user_agent or "").lower()
    if any(bot in ua_low for bot in ["sqlmap", "nikto", "nmap", "masscan", "curl/", "python-requests", "scrapy"]):
        if client_fp not in banned:
            banned.append(client_fp)
            _write_sec_json(BLOCKED_BROWSERS_FILE, banned)
        log_security_event("GLOBAL", "BOT_SCANNER_BLOCKED", f"Blocked UA: {ua_low[:80]}")
        return False, "403 SECURITY LOCKDOWN: Automated scanner or unauthorized tool blocked before page load."

    for k, v in dict(query_params or {}).items():
        bad, msg = detect_hack_attempt(f"{k}={v}", "PRELOAD_GATE")
        if bad:
            if client_fp not in banned:
                banned.append(client_fp)
                _write_sec_json(BLOCKED_BROWSERS_FILE, banned)
            return False, "403 SECURITY LOCKDOWN: URL tampering or injection detected. Access permanently blocked."

    return True, "OK"  
import shutil
import secrets

EVAC_VAULT_DIR = "_vault_evacuated_backup"
CRITICAL_DATA_FILES = ["shops.json", "bookings.json", "bills.json", "emergency_hours.json"]

def trigger_evacuation_and_reset(clinic_id: str, threat_reason: str, shops_file: str = "shops.json") -> dict:
    time.sleep(1.0)
    os.makedirs(EVAC_VAULT_DIR, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    snap_dir = os.path.join(EVAC_VAULT_DIR, f"evac_{clinic_id}_{stamp}")
    os.makedirs(snap_dir, exist_ok=True)

    evacuated = []
    for fname in CRITICAL_DATA_FILES:
        if os.path.exists(fname):
            shutil.copy2(fname, os.path.join(snap_dir, fname))
            evacuated.append(fname)

    shops = _read_sec_json(shops_file, {})
    if isinstance(shops, dict) and str(clinic_id) in shops:
        shops[str(clinic_id)]["assistant_code_hash"] = hash_secret(secrets.token_hex(16))
        shops[str(clinic_id)]["shop_pin"] = str(secrets.randbelow(900000) + 100000)
        shops[str(clinic_id)]["evacuated_lockdown"] = True
        _write_sec_json(shops_file, shops)

    for _ in range(3):
        record_failed_attempt(clinic_id, f"INTRUSION_EVACUATION: {threat_reason}")
    log_security_event(clinic_id, "VAULT_EVACUATED_AND_RESET", f"Moved {len(evacuated)} files to {snap_dir} & rotated credentials.")
    return {"status": "evacuated_and_locked", "vault": snap_dir, "credentials_rotated": True}
