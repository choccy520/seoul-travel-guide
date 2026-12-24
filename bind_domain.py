#!/usr/bin/env python3
"""Bind <CUSTOM_DOMAIN> to the OSS bucket.

Aliyun requires two things before a custom domain can serve traffic:
  1. ownership proof - a TXT record at _oss.<domain> carrying the bucket's
     CNAME token;
  2. a CNAME record pointing <subdomain> at the bucket's OSS endpoint.

Both live in Aliyun DNS (same account), so both are created here via API.

Usage:
    python3 bind_domain.py            # bind (idempotent)
    python3 bind_domain.py --status   # show current DNS + binding state
"""
import json
import os
import sys
import time

import oss2
from aliyunsdkcore.client import AcsClient
from aliyunsdkalidns.request.v20150109.AddDomainRecordRequest import AddDomainRecordRequest
from aliyunsdkalidns.request.v20150109.DeleteDomainRecordRequest import (
    DeleteDomainRecordRequest,
)
from aliyunsdkalidns.request.v20150109.DescribeDomainRecordsRequest import (
    DescribeDomainRecordsRequest,
)
from aliyunsdkalidns.request.v20150109.DescribeDomainsRequest import (
    DescribeDomainsRequest,
)
from oss2.models import PutBucketCnameRequest

CRED_FILE = os.path.expanduser("~/<OSS_CREDENTIALS>")

BUCKET = "<OSS_BUCKET>"
SIGN_REGION = "cn-hongkong"
ENDPOINT = "oss-cn-hongkong.aliyuncs.com"
DOMAIN = "<ROOT_DOMAIN>"
SUBDOMAIN = "seoul"
CNAME = f"{SUBDOMAIN}.{DOMAIN}"
CNAME_TARGET = f"{BUCKET}.{ENDPOINT}"


def load_creds():
    with open(CRED_FILE, "r", encoding="utf-8") as fh:
        d = json.load(fh)
    return d["ak"], d["sk"]


def dns_client(ak, sk):
    return AcsClient(ak, sk, "cn-hangzhou")


def domain_id(client):
    req = DescribeDomainsRequest()
    resp = json.loads(client.do_action_with_exception(req))
    for dom in resp["Domains"]["Domain"]:
        if dom["DomainName"] == DOMAIN:
            return dom["DomainId"]
    raise SystemExit(f"domain {DOMAIN} not found in this account")


def records(client, did, rr_keyword=""):
    req = DescribeDomainRecordsRequest()
    req.set_DomainName(DOMAIN)
    req.set_RRKeyWord(rr_keyword)
    req.set_PageSize(500)
    resp = json.loads(client.do_action_with_exception(req))
    return resp.get("DomainRecords", {}).get("Record", [])


def upsert_record(client, did, rr, rtype, value):
    """Create the record, replacing an existing one of the same name+type."""
    for rec in records(client, did, rr):
        if rec["RR"] == rr and rec["Type"] == rtype:
            print(f"  replacing existing {rr} {rtype} -> {rec['RecordId']}")
            del_req = DeleteDomainRecordRequest()
            del_req.set_RecordId(rec["RecordId"])
            client.do_action_with_exception(del_req)
    req = AddDomainRecordRequest()
    req.set_DomainName(DOMAIN)
    req.set_RR(rr)
    req.set_Type(rtype)
    req.set_Value(value)
    resp = json.loads(client.do_action_with_exception(req))
    print(f"  added {rr} {rtype} -> {value}")
    return resp["RecordId"]


def main():
    ak, sk = load_creds()
    dns = dns_client(ak, sk)
    did = domain_id(dns)
    print(f"domain {DOMAIN} id={did}")

    auth = oss2.AuthV4(ak, sk)
    bucket = oss2.Bucket(auth, ENDPOINT, BUCKET, region=SIGN_REGION)

    if "--status" in sys.argv:
        print("DNS records:")
        for rec in records(dns, did):
            print(f"  {rec['RR']:14s} {rec['Type']:6s} {rec['Value']}")
        print("OSS cname bindings:")
        for c in bucket.list_bucket_cname().cname:
            print(f"  {c.domain}  cert={c.cert}")
        return

    # 1. ownership token - OSS expects the TXT at _dnsauth.<domain>
    token = bucket.create_bucket_cname_token(CNAME).token
    print(f"cname token for {CNAME}: {token}")
    upsert_record(dns, did, f"_dnsauth.{SUBDOMAIN}", "TXT", token)
    # drop any stale record from an earlier attempt
    for rec in records(dns, did, f"_oss.{SUBDOMAIN}"):
        del_req = DeleteDomainRecordRequest()
        del_req.set_RecordId(rec["RecordId"])
        dns.do_action_with_exception(del_req)
        print(f"  removed stale {rec['RR']} {rec['Type']}")

    # 2. OSS verifies the TXT record lazily: the bind call fails until the
    #    token is visible, so retry the bind until it succeeds.
    upsert_record(dns, did, SUBDOMAIN, "CNAME", CNAME_TARGET)
    for attempt in range(1, 31):
        try:
            bucket.put_bucket_cname(PutBucketCnameRequest(CNAME))
            print(f"bound {CNAME} -> {CNAME_TARGET} (attempt {attempt})")
            break
        except oss2.exceptions.OssError as exc:
            print(f"  attempt {attempt}: {exc.code} {exc.message}")
            time.sleep(10)
    else:
        raise SystemExit("custom domain binding did not complete in time")

    for c in bucket.list_bucket_cname().cname:
        print(f"  OSS binding: {c.domain} status={c.status}")


if __name__ == "__main__":
    main()
