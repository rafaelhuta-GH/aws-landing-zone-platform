"""CloudFormation template generation service"""

import json
import yaml
from typing import Dict, Any, List
from jinja2 import Template


class TemplateService:
    """Service for generating CloudFormation templates"""

    @staticmethod
    def generate_organization_template(config: Dict[str, Any]) -> str:
        """Generate AWS Organizations template"""
        org_name = config.get("organization_name", "MyOrg")
        ous = config.get("organizational_units", [])

        template = {
            "AWSTemplateFormatVersion": "2010-09-09",
            "Description": f"AWS Organization: {org_name}",
            "Resources": {
                "Organization": {
                    "Type": "AWS::Organizations::Organization",
                    "Properties": {"FeatureSet": "ALL"},
                }
            },
            "Outputs": {
                "OrganizationId": {
                    "Value": {"Ref": "Organization"},
                    "Export": {"Name": "OrganizationId"},
                }
            },
        }

        # Add OUs
        for ou in ous:
            ou_name = ou.replace(" ", "")
            template["Resources"][f"{ou_name}OU"] = {
                "Type": "AWS::Organizations::OrganizationalUnit",
                "Properties": {
                    "Name": ou,
                    "ParentId": {"Fn::GetAtt": ["Organization", "RootId"]},
                },
            }

        return yaml.dump(template, default_flow_style=False)

    @staticmethod
    def generate_account_template(account: Dict[str, Any]) -> str:
        """Generate account creation template"""
        template = {
            "AWSTemplateFormatVersion": "2010-09-09",
            "Description": f"Account: {account.get('name')}",
            "Resources": {
                "AWSAccount": {
                    "Type": "AWS::Organizations::Account",
                    "Properties": {
                        "AccountName": account.get("name"),
                        "Email": account.get("email"),
                        "Tags": [
                            {"Key": "Name", "Value": account.get("name")},
                            {"Key": "Environment", "Value": account.get("organizational_unit")},
                            {"Key": "ManagedBy", "Value": "LandingZone"},
                        ],
                    },
                }
            },
            "Outputs": {
                "AccountId": {
                    "Value": {"Ref": "AWSAccount"},
                    "Export": {"Name": f"{account.get('name')}AccountId"},
                }
            },
        }

        return yaml.dump(template, default_flow_style=False)

    @staticmethod
    def generate_network_template(account: Dict[str, Any]) -> str:
        """Generate VPC and networking template"""
        vpc_cidr = account.get("vpc", {}).get("cidr", "10.0.0.0/16")
        subnets = account.get("subnets", [])

        template = {
            "AWSTemplateFormatVersion": "2010-09-09",
            "Description": f"Networking: {account.get('name')}",
            "Resources": {
                "VPC": {
                    "Type": "AWS::EC2::VPC",
                    "Properties": {
                        "CidrBlock": vpc_cidr,
                        "EnableDnsHostnames": True,
                        "EnableDnsSupport": True,
                        "Tags": [{"Key": "Name", "Value": f"{account.get('name')}-vpc"}],
                    },
                },
                "IGW": {
                    "Type": "AWS::EC2::InternetGateway",
                    "Properties": {"Tags": [{"Key": "Name", "Value": f"{account.get('name')}-igw"}]},
                },
                "IGWAttach": {
                    "Type": "AWS::EC2::VPCGatewayAttachment",
                    "Properties": {
                        "VpcId": {"Ref": "VPC"},
                        "InternetGatewayId": {"Ref": "IGW"},
                    },
                },
            },
            "Outputs": {
                "VPCId": {
                    "Value": {"Ref": "VPC"},
                    "Export": {"Name": f"{account.get('name')}VPCId"},
                }
            },
        }

        # Add subnets
        for i, subnet in enumerate(subnets):
            subnet_name = f"Subnet{i+1}{subnet.get('availability_zone', 'a').upper()}"
            template["Resources"][subnet_name] = {
                "Type": "AWS::EC2::Subnet",
                "Properties": {
                    "VpcId": {"Ref": "VPC"},
                    "CidrBlock": subnet.get("cidr", f"10.0.{i}.0/24"),
                    "AvailabilityZone": {
                        "Fn::Sub": f"${{AWS::Region}}{subnet.get('availability_zone', 'a')}"
                    },
                    "Tags": [{"Key": "Name", "Value": subnet.get("name", f"subnet-{i+1}")}],
                },
            }

        return yaml.dump(template, default_flow_style=False)

    @staticmethod
    def generate_scp_template(scps: Dict[str, bool]) -> str:
        """Generate Service Control Policies template"""
        template = {
            "AWSTemplateFormatVersion": "2010-09-09",
            "Description": "Service Control Policies",
            "Resources": {},
        }

        if scps.get("deny_leave_org"):
            template["Resources"]["SCPDenyLeaveOrg"] = {
                "Type": "AWS::Organizations::Policy",
                "Properties": {
                    "Name": "DenyLeaveOrganization",
                    "Type": "SERVICE_CONTROL_POLICY",
                    "Content": json.dumps(
                        {
                            "Version": "2012-10-17",
                            "Statement": [
                                {
                                    "Effect": "Deny",
                                    "Action": ["organizations:LeaveOrganization"],
                                    "Resource": "*",
                                }
                            ],
                        }
                    ),
                },
            }

        return yaml.dump(template, default_flow_style=False)

    @staticmethod
    def generate_readme(config: Dict[str, Any]) -> str:
        """Generate README documentation"""
        org_name = config.get("organization_name", "MyOrg")
        accounts_count = len(config.get("accounts", []))

        readme = f"""# AWS Landing Zone - {org_name}

## Overview

This is an AWS Landing Zone configuration generated by the AWS Landing Zone Platform.

**Organization**: {org_name}
**Accounts**: {accounts_count}
**Primary Region**: {config.get('primary_region', 'us-east-1')}

## Contents

- `01-organization.yaml` - AWS Organizations setup
- `00-scps.yaml` - Service Control Policies
- `02-account-*.yaml` - Account creation templates
- `03-network-*.yaml` - VPC and networking templates

## Deployment

1. Review all templates
2. Deploy using AWS CloudFormation console or CLI
3. Follow the deployment guide in RUNBOOK.md

## Support

For issues or questions, refer to the documentation or contact your AWS team.
"""
        return readme

    @staticmethod
    def generate_runbook(config: Dict[str, Any]) -> str:
        """Generate deployment runbook"""
        runbook = """# AWS Landing Zone Deployment Runbook

## Prerequisites

- AWS Organizations enabled
- Appropriate IAM permissions
- AWS CLI configured

## Deployment Steps

1. **Deploy Organization Template**
   ```bash
   aws cloudformation create-stack \\
     --stack-name lz-organization \\
     --template-body file://01-organization.yaml
   ```

2. **Deploy SCPs**
   ```bash
   aws cloudformation create-stack \\
     --stack-name lz-scps \\
     --template-body file://00-scps.yaml
   ```

3. **Deploy Accounts**
   ```bash
   aws cloudformation create-stack \\
     --stack-name lz-accounts \\
     --template-body file://02-account-*.yaml
   ```

4. **Deploy Networking**
   ```bash
   aws cloudformation create-stack \\
     --stack-name lz-networking \\
     --template-body file://03-network-*.yaml
   ```

## Verification

- Check CloudFormation stack status
- Verify accounts in AWS Organizations
- Validate VPCs and subnets in each account

## Rollback

If needed, delete stacks in reverse order.
"""
        return runbook
