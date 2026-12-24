#!/usr/bin/env python3
"""certbot DNS-01 hook for Aliyun DNS (alidns).

Auth hook:     adds the _acme-challenge TXT record, waits for it to resolve.
Cleanup hook:  removes the record.

certbot calls this with CERTBOT_DOMAIN / CERTBOT_VALIDATION in the
environment. Credentials come from ~/<OSS_CREDENTIALS>.
"""
import json
import os
import subprocess
import sys
import time

from aliyunsdkcore.client import AcsClient
from aliyunsdkalidns.request.v20150109.AddDomainRecordRequest import (
    AddDomainRecordRequest,
)
from aliyunsdkalidns.request.v20150109.DeleteDomainRecordRequest import (
    DeleteDomainRecordRequest,
)
from aliyunsdkalidns.request.v20150109.DescribeDomainRecordsRequest import (
    DescribeDomainRecordsRequest,
)

CRED_FILE = os.path.expanduser("~/<OSS_CREDENTIALS>")
BASE_DOMAIN = "<ROOT_DOMAIN>"


def creds():
    with open(CRED_FILE, "r", encoding="utf-8") as fh:
        d = json.load(fh)
    return d["ak"], d["sk"]


def client():
    ak, sk = creds()
    return AcsClient(ak, sk, "cn-hangzhou")


def split_domain(host):
    """<CUSTOM_DOMAIN> -> ('seoul', '<ROOT_DOMAIN>')"""
    labels = host.split(".")
    for i in range(1, len(labels) - 1):
        if ".".join(labels[i:]) == BASE_DOMAIN:
            return ".".join(labels[:i]), BASE_DOMAIN
    raise SystemExit(f"{host} is not under {BASE_DOMAIN}")


def resolve_txt(name, expected):
    """Ask a public resolver; the local one may hold a stale negative cache."""
    for resolver in ("223.5.5.5", "8.8.8.8", ""):
        cmd = ["dig", "+short"]
        if resolver:
            cmd.append(f"@{resolver}")
        cmd += ["TXT", name]
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout
        joined = out.replace('"', "").replace("\n", "")
        if expected in joined:
            return True
    return False


def main():
    host = os.environ["CERTBOT_DOMAIN"]
    value = os.environ["CERTBOT_VALIDATION"]
    cleanup = "--cleanup" in sys.argv

    rr, domain = split_domain(host)
    record = f"_acme-challenge.{rr}"
    dns = client()

    if cleanup:
        req = DescribeDomainRecordsRequest()
        req.set_DomainName(domain)
        req.set_RRKeyWord(record)
        resp = json.loads(dns.do_action_with_exception(req))
        for rec in resp.get("DomainRecords", {}).get("Record", []):
            if rec["RR"] == record and rec["Value"].strip('"') == value:
                d = DeleteDomainRecordRequest()
                d.set_RecordId(rec["RecordId"])
                dns.do_action_with_exception(d)
                print(f"removed TXT {record}")
        return

    # drop any stale value left by a previous failed run
    req = DescribeDomainRecordsRequest()
    req.set_DomainName(domain)
    req.set_RRKeyWord(record)
    resp = json.loads(dns.do_action_with_exception(req))
    for rec in resp.get("DomainRecords", {}).get("Record", []):
        if rec["RR"] == record:
            d = DeleteDomainRecordRequest()
            d.set_RecordId(rec["RecordId"])
            dns.do_action_with_exception(d)

    add = AddDomainRecordRequest()
    add.set_DomainName(domain)
    add.set_RR(record)
    add.set_Type("TXT")
    add.set_Value(value)
    dns.do_action_with_exception(add)
    print(f"added TXT {record} -> {value}")

    fqdn = f"{record}.{domain}"
    for attempt in range(1, 31):
        if resolve_txt(fqdn, value):
            print(f"TXT visible after {attempt * 5}s")
            return
        time.sleep(5)
    raise SystemExit(f"TXT {fqdn} did not propagate in time")


if __name__ == "__main__":
    main()
