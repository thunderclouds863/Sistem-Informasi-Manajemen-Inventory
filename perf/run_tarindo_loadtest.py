"""
PT Tarindo Inventory - Multi-Role Authenticated Load Runner (JMeter-Compatible .jtl)
Executes the exact same flow as perf/tarindo_inventory_loadtest.jmx:
1. GET /users/login/ -> Cookie Jar + Regex Correlation (csrfmiddlewaretoken)
2. POST /users/login/ -> Parameterized multi-role accounts (admin, supplier, buyer)
3. GET / (Dashboard KPI)
4. GET /SI/order-list/
5. GET /SI/product-list/
6. GET /SI/delivery-list/
"""
import csv
import http.cookiejar
import os
import random
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = "http://127.0.0.1:8000"
VUS = int(sys.argv[1]) if len(sys.argv) > 1 else 15
DURATION_SEC = int(sys.argv[2]) if len(sys.argv) > 2 else 25
RUN_NAME = sys.argv[3] if len(sys.argv) > 3 else "baseline"
RAMP_SEC = 5

PERF_DIR = os.path.dirname(__file__)
ACCOUNTS_CSV = os.path.join(PERF_DIR, "accounts.csv")
OUT_JTL = os.path.join(PERF_DIR, "results", f"{RUN_NAME}.jtl")
os.makedirs(os.path.dirname(OUT_JTL), exist_ok=True)

with open(ACCOUNTS_CSV, encoding="utf-8") as f:
    ACCOUNTS = list(csv.DictReader(f))

SLA_P95 = {
    "T01_GET_LoginPage": 300,
    "T02_POST_Login": 500,
    "T03_GET_Dashboard": 600,
    "T04_GET_OrderList": 500,
    "T05_GET_ProductList": 500,
    "T06_GET_DeliveryList": 500,
}

results = []
lock = threading.Lock()
stop_time = 0.0


def record(label, ms, code, ok, tname, bytes_len=0, err=""):
    with lock:
        results.append({
            "timeStamp": int(time.time() * 1000),
            "elapsed": round(ms, 1),
            "label": label,
            "responseCode": str(code),
            "success": "true" if ok else "false",
            "threadName": tname,
            "bytes": bytes_len,
            "failureMessage": err,
        })


def req_call(opener, method, path, data=None, headers=None, timeout=15):
    url = BASE_URL + path
    body = urllib.parse.urlencode(data).encode("utf-8") if isinstance(data, dict) else data
    hdrs = {"Referer": BASE_URL + "/users/login/"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=body, headers=hdrs, method=method)
    t0 = time.perf_counter()
    try:
        with opener.open(req, timeout=timeout) as resp:
            raw = resp.read()
            return resp.status, raw.decode("utf-8", errors="ignore"), len(raw), (time.perf_counter() - t0) * 1000
    except urllib.error.HTTPError as e:
        raw = e.read()
        return e.code, raw.decode("utf-8", errors="ignore"), len(raw), (time.perf_counter() - t0) * 1000
    except Exception as e:
        return 0, str(e), 0, (time.perf_counter() - t0) * 1000


def vu_worker(vu_id):
    time.sleep((vu_id / max(VUS, 1)) * RAMP_SEC)
    tname = f"TG_Tarindo-{vu_id+1}"
    acct = ACCOUNTS[vu_id % len(ACCOUNTS)]

    # Each VU maintains its own CookieJar (like JMeter HTTP Cookie Manager)
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

    # 1. Login once per VU session (Correlation: csrfmiddlewaretoken)
    code, html, blen, ms = req_call(opener, "GET", "/users/login/")
    m = re.search(r'name="csrfmiddlewaretoken"\s+value="([^"]+)"', html)
    csrf = m.group(1) if m else ""
    ok = (code == 200) and bool(csrf)
    record("T01_GET_LoginPage", ms, code, ok, tname, blen, "" if ok else "CSRF token missing")

    if ok:
        code, html, blen, ms = req_call(
            opener, "POST", "/users/login/",
            data={"csrfmiddlewaretoken": csrf, "username": acct["username"], "password": acct["password"]},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        ok_login = (code == 200) and ("logout" in html.lower() or "dashboard" in html.lower())
        record("T02_POST_Login", ms, code, ok_login, tname, blen, "" if ok_login else f"Login failed ({acct['username']})")

    # 2. Main authenticated navigation loop
    while time.time() < stop_time:
        for label, path, marker in [
            ("T03_GET_Dashboard", "/", "dashboard"),
            ("T04_GET_OrderList", "/SI/order-list/", "order"),
            ("T05_GET_ProductList", "/SI/product-list/", "product"),
            ("T06_GET_DeliveryList", "/SI/delivery-list/", "delivery"),
        ]:
            if time.time() >= stop_time:
                break
            code, html, blen, ms = req_call(opener, "GET", path)
            ok = (code == 200) and (marker in html.lower()) and ("login" not in html[:1200].lower())
            record(label, ms, code, ok, tname, blen, "" if ok else f"HTTP {code} or auth redirect")
            time.sleep(random.uniform(0.2, 0.45))


def pct(vals, p):
    if not vals:
        return 0.0
    return vals[int(round((p / 100.0) * (len(vals) - 1)))]


def main():
    global stop_time
    print(f"[Tarindo PerfTest] Starting {RUN_NAME}: {VUS} VUs, {RAMP_SEC}s ramp-up, {DURATION_SEC}s duration...")
    t0 = time.time()
    stop_time = t0 + DURATION_SEC
    threads = [threading.Thread(target=vu_worker, args=(i,), daemon=True) for i in range(VUS)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    dur = max(time.time() - t0, 0.1)

    with open(OUT_JTL, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["timeStamp", "elapsed", "label", "responseCode", "success", "threadName", "bytes", "failureMessage"])
        w.writeheader()
        w.writerows(results)

    by_lbl = {}
    for r in results:
        by_lbl.setdefault(r["label"], []).append(r)

    print(f"\n=== PT TARINDO INVENTORY — AGGREGATE REPORT ({RUN_NAME}) ===")
    print(f"{'Label':<22} {'Samples':>7} {'Avg(ms)':>8} {'p95(ms)':>8} {'Max(ms)':>8} {'AvgKB':>7} {'Err%':>6} {'TPS':>6} {'SLA':>10}")
    print("-" * 92)
    tot_err = sum(1 for r in results if r["success"] != "true")
    for lbl in sorted(by_lbl.keys()):
        rows = by_lbl[lbl]
        vals = sorted(r["elapsed"] for r in rows)
        avg = sum(vals) / len(vals)
        p95 = pct(vals, 95)
        mx = max(vals)
        avg_kb = (sum(r["bytes"] for r in rows) / len(rows)) / 1024.0
        err_pct = (sum(1 for r in rows if r["success"] != "true") / len(rows)) * 100
        tps = len(rows) / dur
        sla = SLA_P95.get(lbl, 500)
        st = "PASS" if (p95 <= sla and err_pct <= 1.0) else "FAIL (SLA)"
        print(f"{lbl:<22} {len(rows):>7} {avg:>8.1f} {p95:>8.1f} {mx:>8.1f} {avg_kb:>7.1f} {err_pct:>5.1f}% {tps:>6.1f} {st:>10}")
    print("-" * 92)
    print(f"TOTAL: {len(results)} samples | {len(results)/dur:.1f} TPS | Error: {(tot_err/max(len(results),1))*100:.2f}% | Saved: {OUT_JTL}")


if __name__ == "__main__":
    main()
