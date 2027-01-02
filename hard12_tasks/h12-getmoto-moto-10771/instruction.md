You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

route53: list_hosted_zones_by_vpc omits zones owned by other accounts and  ignores MaxItems

`list_hosted_zones_by_vpc` only returns private hosted zones owned by the calling account, and it returns every zone regardless of `MaxItems`.

## Expected

According to the API reference, `ListHostedZonesByVPC` lists all private hosted zones associated with the VPC, "regardless of which Amazon Web Services account or Amazon Web Services service owns the hosted zones".
`HostedZoneSummaries[].Owner.OwningAccount` shows the owning account.
When more zones exist than `MaxItems`, the response includes a `NextToken`.

## Actual

- A zone created in another account and associated with the VPC is not listed (the backend only iterates the calling account's zones, and `OwningAccount` is hard-coded to `self.account_id`).
- `MaxItems="1"` still returns all zones, and no `NextToken` is returned.

I understand pagination is documented as not yet implemented (docstring of `Route53Backend.list_hosted_zones_by_vpc`), so please treat that part as a feature request.

## Reproduce

moto does not implement `create_vpc_association_authorization`, so the other account creates its zone with the VPC directly.

```python
import boto3
from moto import mock_aws

REGION = "us-east-1"


@mock_aws
def main():
    ec2 = boto3.client("ec2", region_name=REGION)
    vpc_id = ec2.create_vpc(CidrBlock="10.0.0.0/16")["Vpc"]["VpcId"]
    r53 = boto3.client("route53", region_name=REGION)

    # Three private zones in the default account (123456789012)
    for i in range(3):
        r53.create_hosted_zone(
            Name=f"zone{i}.example.",
            CallerReference=f"ref{i}",
            HostedZoneConfig={"PrivateZone": True},
            VPC={"VPCRegion": REGION, "VPCId": vpc_id},
        )

    # One private zone owned by another account, associated with the same VPC
    creds = boto3.client("sts", region_name=REGION).assume_role(
        RoleArn="arn:aws:iam::222233334444:role/other", RoleSessionName="other"
    )["Credentials"]
    other = boto3.client(
        "route53",
        region_name=REGION,
        aws_access_key_id=creds["AccessKeyId"],
        aws_secret_access_key=creds["SecretAccessKey"],
        aws_session_token=creds["SessionToken"],
    )
    other.create_hosted_zone(
        Name="other.example.",
        CallerReference="ref-other",
        HostedZoneConfig={"PrivateZone": True},
        VPC={"VPCRegion": REGION, "VPCId": vpc_id},
    )

    resp = r53.list_hosted_zones_by_vpc(VPCId=vpc_id, VPCRegion=REGION, MaxItems="1")
    print("count:", len(resp["HostedZoneSummaries"]))
    print("NextToken:", resp.get("NextToken"))
    for z in resp["HostedZoneSummaries"]:
        print(z["Name"], z["Owner"])


main()
```

Output:

```
count: 3
NextToken: None
zone0.example. {'OwningAccount': '123456789012'}
zone1.example. {'OwningAccount': '123456789012'}
zone2.example. {'OwningAccount': '123456789012'}
```

Expected: `other.example.` is included with `{'OwningAccount': '222233334444'}`, and only one zone is returned together with a `NextToken`.

## Versions

- moto 5.2.7 (installed from PyPI), Python mocks (`mock_aws`)
- boto3 1.44.23, botocore 1.44.23
- Python 3.12.14, Linux x86_64
- The same code is still on master (198484c).

