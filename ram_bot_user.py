#!/usr/bin/env python3
"""Create a least-privilege RAM user for the deploy/renew pipeline.

The broad `<RAM_USER>` user (PowerUserAccess) was only needed to bootstrap
the bucket. This creates `<RAM_USER>` restricted to the one OSS bucket
and the one DNS zone, writes its AccessKey to ~/<OSS_CREDENTIALS>,
and removes the broad user.

Usage:
    python3 ram_bot_user.py            # create bot, switch credentials, drop old user
    python3 ram_bot_user.py --keep-old # create bot but keep <RAM_USER>
"""
import json
import os
import sys

from aliyunsdkcore.client import AcsClient
from aliyunsdkram.request.v20150501.AttachPolicyToUserRequest import (
    AttachPolicyToUserRequest,
)
from aliyunsdkram.request.v20150501.CreateAccessKeyRequest import (
    CreateAccessKeyRequest,
)
from aliyunsdkram.request.v20150501.CreatePolicyRequest import CreatePolicyRequest
from aliyunsdkram.request.v20150501.CreateUserRequest import CreateUserRequest
from aliyunsdkram.request.v20150501.DeleteAccessKeyRequest import (
    DeleteAccessKeyRequest,
)
from aliyunsdkram.request.v20150501.DeleteUserRequest import DeleteUserRequest
from aliyunsdkram.request.v20150501.ListUsersRequest import ListUsersRequest

CRED_FILE = os.path.expanduser("~/<OSS_CREDENTIALS>")
BOT_USER = "<RAM_USER>"
OLD_USER = "<RAM_USER>"
POLICY_NAME = "<OSS_POLICY>"
BUCKET = "<OSS_BUCKET>"
DOMAIN = "<ROOT_DOMAIN>"
UID = "<ALIYUN_UID>"   # 阿里云账号 UID（RAM 策略 Resource 段需要）

POLICY = {
    "Version": "1",
    "Statement": [
        {
            "Sid": "BucketObjects",
            "Effect": "Allow",
            "Action": [
                "oss:PutObject",
                "oss:GetObject",
                "oss:DeleteObject",
                "oss:ListObjects",
                "oss:PutBucketWebsite",
                "oss:GetBucketWebsite",
                "oss:PutBucketAcl",
                "oss:GetBucketAcl",
                "oss:PutBucketPublicAccessBlock",
                "oss:GetBucketInfo",
                "oss:ListBuckets",
                "oss:PutBucketCname",
                "oss:GetBucketCname",
                "oss:ListBucketCname",
                "oss:CreateBucketCnameToken",
                "oss:GetBucketCnameToken",
            ],
            "Resource": [
                f"acs:oss:*:{BUCKET}",
                f"acs:oss:*:{BUCKET}/*",
            ],
        },
        {
            "Sid": "DnsZone",
            "Effect": "Allow",
            "Action": [
                "alidns:AddDomainRecord",
                "alidns:UpdateDomainRecord",
                "alidns:DeleteDomainRecord",
                "alidns:DescribeDomainRecords",
                "alidns:DescribeDomains",
            ],
            "Resource": [f"acs:alidns:*:{UID}:domain/{DOMAIN}"],
        },
    ],
}


def creds():
    with open(CRED_FILE, "r", encoding="utf-8") as fh:
        return json.load(fh)


def main():
    d = creds()
    client = AcsClient(d["ak"], d["sk"], "cn-hangzhou")

    # 1. the bot user
    req = CreateUserRequest()
    req.set_UserName(BOT_USER)
    req.set_DisplayName("Seoul guide deploy bot")
    req.set_Comments("Least-privilege user for the <CUSTOM_DOMAIN> guide")
    try:
        client.do_action_with_exception(req)
        print(f"created user {BOT_USER}")
    except Exception as exc:
        if "EntityAlreadyExists" not in str(exc):
            raise
        print(f"user {BOT_USER} already exists")

    # 2. the policy
    req = CreatePolicyRequest()
    req.set_PolicyName(POLICY_NAME)
    req.set_PolicyType("Custom")
    req.set_PolicyDocument(json.dumps(POLICY))
    req.set_Description("OSS bucket + DNS zone access for the Seoul guide deploy bot")
    try:
        client.do_action_with_exception(req)
        print(f"created policy {POLICY_NAME}")
    except Exception as exc:
        if "EntityAlreadyExists" not in str(exc):
            raise
        print(f"policy {POLICY_NAME} already exists")

    # 3. attach
    req = AttachPolicyToUserRequest()
    req.set_PolicyType("Custom")
    req.set_PolicyName(POLICY_NAME)
    req.set_UserName(BOT_USER)
    try:
        client.do_action_with_exception(req)
        print(f"attached {POLICY_NAME} to {BOT_USER}")
    except Exception as exc:
        if "LimitExceeded" not in str(exc) and "EntityAlreadyExists" not in str(exc):
            raise
        print("policy already attached")

    # 4. access key
    req = CreateAccessKeyRequest()
    req.set_UserName(BOT_USER)
    ak = json.loads(client.do_action_with_exception(req))
    print(f"created access key for {BOT_USER}")

    with open(CRED_FILE, "w", encoding="utf-8") as fh:
        json.dump(
            {
                "ak": ak["AccessKey"]["AccessKeyId"],
                "sk": ak["AccessKey"]["AccessKeySecret"],
                "ram_user": BOT_USER,
                "created_at": ak.get("CreatedDate", ""),
            },
            fh,
            ensure_ascii=False,
            indent=2,
        )
    os.chmod(CRED_FILE, 0o600)
    print(f"credentials written to {CRED_FILE}")

    if "--keep-old" in sys.argv:
        print("keeping the broad <RAM_USER> user as requested")
        return

    # 5. drop the broad user
    lst = ListUsersRequest()
    users = json.loads(client.do_action_with_exception(lst)).get("Users", {}).get("User", [])
    for u in users:
        if u["UserName"] != OLD_USER:
            continue
        for k in u.get("AccessKeys", {}).get("AccessKey", []):
            dreq = DeleteAccessKeyRequest()
            dreq.set_UserName(OLD_USER)
            dreq.set_AccessKeyId(k["AccessKeyId"])
            client.do_action_with_exception(dreq)
            print(f"deleted access key of {OLD_USER}")
        r = DeleteUserRequest()
        r.set_UserName(OLD_USER)
        client.do_action_with_exception(r)
        print(f"deleted user {OLD_USER}")


if __name__ == "__main__":
    main()
