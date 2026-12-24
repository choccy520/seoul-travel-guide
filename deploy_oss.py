#!/usr/bin/env python3
"""Deploy the Seoul trip guide to Aliyun OSS as a static website.

Credentials come from ~/<OSS_CREDENTIALS> (mode 0600), written by
the RAM console page; nothing is hard-coded here.

Usage:
    python3 deploy_oss.py            # create/refresh bucket + upload
    python3 deploy_oss.py --check    # verify an existing deployment only
"""
import json
import os
import sys

import oss2
from oss2.models import BucketWebsite, BucketCreateConfig

CRED_FILE = os.path.expanduser("~/<OSS_CREDENTIALS>")
HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, "publish")

BUCKET = "<OSS_BUCKET>"
LOCATION = "oss-cn-hongkong"          # LocationConstraint sent to OSS
SIGN_REGION = "cn-hongkong"           # region inside the V4 signature scope
ENDPOINT = "oss-cn-hongkong.aliyuncs.com"
CUSTOM_DOMAIN = "<CUSTOM_DOMAIN>"

# index.html is the entry point; the second file is a duplicate kept so the
# page can be saved for offline use on a phone.
FILES = [
    ("index.html", "text/html; charset=utf-8"),
    ("江南三美首尔旅行-手机离线版.html", "text/html; charset=utf-8"),
]


def load_creds():
    with open(CRED_FILE, "r", encoding="utf-8") as fh:
        d = json.load(fh)
    return d["ak"], d["sk"]


def make_bucket(ak, sk):
    # oss2 only uses the V4 signature when a region is supplied, and the
    # region in the scope must be "cn-hongkong", not "oss-cn-hongkong".
    auth = oss2.AuthV4(ak, sk)
    service = oss2.Service(auth, ENDPOINT, region=SIGN_REGION)
    names = [b.name for b in service.list_buckets().buckets]
    bucket = oss2.Bucket(auth, ENDPOINT, BUCKET, region=SIGN_REGION)
    if BUCKET in names:
        print(f"bucket {BUCKET} already exists")
    else:
        bucket.create_bucket(
            permission=oss2.BUCKET_ACL_PUBLIC_READ,
            input=BucketCreateConfig(storage_class=oss2.BUCKET_STORAGE_CLASS_STANDARD),
        )
        print(f"created bucket {BUCKET} in {LOCATION}")

    # A public static site needs public read. New buckets inherit the account
    # level "block public access" switch, which has to be relaxed first.
    try:
        bucket.put_bucket_public_access_block(block_public_access=False)
        print("bucket public-access-block: off")
    except oss2.exceptions.AccessDenied:
        print("bucket public-access-block: unchanged (account level still applies)")
    try:
        bucket.put_bucket_acl("public-read")
        print("acl: public-read")
    except oss2.exceptions.AccessDenied:
        service.put_public_access_block(block_public_access=False)
        print("account public-access-block: off")
        bucket.put_bucket_acl("public-read")
        print("acl: public-read")

    bucket.put_bucket_website(BucketWebsite(index_file="index.html", error_file="index.html"))
    print("static website: index.html / error=index.html")
    return bucket


def upload(bucket):
    for name, ctype in FILES:
        path = os.path.join(PUB, name)
        if not os.path.exists(path):
            print(f"  skip (missing): {name}")
            continue
        bucket.put_object_from_file(
            name,
            path,
            headers={
                "Content-Type": ctype,
                "Cache-Control": "no-cache",
                "Content-Disposition": "inline",
            },
        )
        print(f"  uploaded {name} ({os.path.getsize(path):,} bytes)")


def check(bucket):
    for name, _ in FILES:
        try:
            meta = bucket.head_object(name)
            print(f"  OK {name} {meta.content_length:,} bytes {meta.content_type}")
        except oss2.exceptions.NoSuchKey:
            print(f"  MISSING {name}")


if __name__ == "__main__":
    ak, sk = load_creds()
    bucket = make_bucket(ak, sk)
    if "--check" not in sys.argv:
        upload(bucket)
    check(bucket)
    print(f"\nendpoint: http://{BUCKET}.{ENDPOINT}/")
