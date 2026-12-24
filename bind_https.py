#!/usr/bin/env python3
"""Bind the Let's Encrypt certificate to the OSS custom domain.

certbot writes the cert to ~/<CERTS_DIR>/config/live/<name>/; this uploads
it to OSS as the custom domain's certificate, which makes
https://<CUSTOM_DOMAIN>/ work.

Usage:
    python3 bind_https.py
"""
import json
import os

import oss2
from oss2.models import CertInfo, PutBucketCnameRequest

CRED_FILE = os.path.expanduser("~/<OSS_CREDENTIALS>")
CERT_DIR = os.path.expanduser("~/<CERTS_DIR>/config/live/seoul-<DOMAIN>")

BUCKET = "<OSS_BUCKET>"
SIGN_REGION = "cn-hongkong"
ENDPOINT = "oss-cn-hongkong.aliyuncs.com"
CNAME = "<CUSTOM_DOMAIN>"


def main():
    with open(CRED_FILE, "r", encoding="utf-8") as fh:
        d = json.load(fh)

    cert = open(os.path.join(CERT_DIR, "fullchain.pem"), "r", encoding="utf-8").read()
    key = open(os.path.join(CERT_DIR, "privkey.pem"), "r", encoding="utf-8").read()

    auth = oss2.AuthV4(d["ak"], d["sk"])
    bucket = oss2.Bucket(auth, ENDPOINT, BUCKET, region=SIGN_REGION)

    bucket.put_bucket_cname(
        PutBucketCnameRequest(
            CNAME,
            cert=CertInfo(certificate=cert, private_key=key, force=True),
        )
    )
    print(f"certificate bound to {CNAME}")

    for c in bucket.list_bucket_cname().cname:
        print(f"  domain={c.domain} status={c.status} cert={c.cert}")


if __name__ == "__main__":
    main()
