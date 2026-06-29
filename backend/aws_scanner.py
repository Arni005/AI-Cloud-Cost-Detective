"""AWS Scanner Module - Fetches AWS resources using Boto3"""
from dotenv import load_dotenv
load_dotenv() 

import boto3
from typing import Dict, List, Any
from botocore.exceptions import NoCredentialsError, EndpointResolutionError, ClientError


class AWSScanner:
    """Scanner for AWS resources across multiple services"""

    def __init__(self):
        self.errors = []

    def get_regions(self) -> List[str]:
        """Get all enabled AWS regions"""
        try:
            ec2_client = boto3.client("ec2", region_name="us-east-1")
            response = ec2_client.describe_regions()
            regions = [region["RegionName"] for region in response["Regions"]]
            return sorted(regions)
        except NoCredentialsError:
            self.errors.append("Missing AWS credentials")
            return []
        except Exception as e:
            self.errors.append(f"Error fetching regions: {str(e)}")
            return []

    def scan_region(self, region: str) -> Dict[str, List[Dict[str, Any]]]:
        """Scan all AWS resources in a specified region"""
        self.errors = []
        resources = {
            "ec2_instances": [],
            "ebs_volumes": [],
            "elastic_ips": [],
            "rds_instances": [],
            "s3_buckets": [],
        }

        try:
            # EC2 Instances
            resources["ec2_instances"] = self._scan_ec2_instances(region)
        except Exception as e:
            self.errors.append(f"EC2 scan error: {str(e)}")

        try:
            # EBS Volumes (unattached)
            resources["ebs_volumes"] = self._scan_ebs_volumes(region)
        except Exception as e:
            self.errors.append(f"EBS scan error: {str(e)}")

        try:
            # Elastic IPs (unallocated)
            resources["elastic_ips"] = self._scan_elastic_ips(region)
        except Exception as e:
            self.errors.append(f"Elastic IP scan error: {str(e)}")

        try:
            # RDS Instances
            resources["rds_instances"] = self._scan_rds_instances(region)
        except Exception as e:
            self.errors.append(f"RDS scan error: {str(e)}")

        try:
            # S3 Buckets (global, not per-region)
            resources["s3_buckets"] = self._scan_s3_buckets()
        except Exception as e:
            self.errors.append(f"S3 scan error: {str(e)}")

        return resources

    def _scan_ec2_instances(self, region: str) -> List[Dict[str, Any]]:
        """Scan EC2 instances in a region"""
        instances = []
        ec2_client = boto3.client("ec2", region_name=region)

        try:
            response = ec2_client.describe_instances()
            for reservation in response.get("Reservations", []):
                for instance in reservation.get("Instances", []):
                    instances.append(
                        {
                            "type": "EC2",
                            "id": instance.get("InstanceId"),
                            "name": self._get_tag_value(
                                instance.get("Tags", []), "Name"
                            ),
                            "instance_type": instance.get("InstanceType"),
                            "state": instance.get("State", {}).get("Name"),
                            "region": region,
                            "tags": instance.get("Tags", []),
                            "launch_time": instance.get("LaunchTime"),
                            "cpu_count": instance.get("CpuOptions", {}).get("CoreCount"),
                        }
                    )
        except (EndpointResolutionError, ClientError) as e:
            self.errors.append(f"EC2 access error in {region}: {str(e)}")

        return instances

    def _scan_ebs_volumes(self, region: str) -> List[Dict[str, Any]]:
        """Scan unattached EBS volumes"""
        volumes = []
        ec2_client = boto3.client("ec2", region_name=region)

        try:
            response = ec2_client.describe_volumes(
                Filters=[{"Name": "status", "Values": ["available"]}]
            )
            for volume in response.get("Volumes", []):
                volumes.append(
                    {
                        "type": "EBS",
                        "id": volume.get("VolumeId"),
                        "name": self._get_tag_value(volume.get("Tags", []), "Name"),
                        "size_gb": volume.get("Size"),
                        "volume_type": volume.get("VolumeType"),
                        "state": volume.get("State"),
                        "region": region,
                        "tags": volume.get("Tags", []),
                        "create_time": volume.get("CreateTime"),
                    }
                )
        except (EndpointResolutionError, ClientError) as e:
            self.errors.append(f"EBS access error in {region}: {str(e)}")

        return volumes

    def _scan_elastic_ips(self, region: str) -> List[Dict[str, Any]]:
        """Scan unallocated Elastic IPs"""
        elastic_ips = []
        ec2_client = boto3.client("ec2", region_name=region)

        try:
            response = ec2_client.describe_addresses()
            for address in response.get("Addresses", []):
                # Only include unassociated IPs (not associated with an instance)
                if "InstanceId" not in address or not address["InstanceId"]:
                    elastic_ips.append(
                        {
                            "type": "ElasticIP",
                            "id": address.get("AllocationId"),
                            "public_ip": address.get("PublicIp"),
                            "associated_instance": address.get("InstanceId"),
                            "domain": address.get("Domain"),
                            "region": region,
                            "tags": address.get("Tags", []),
                        }
                    )
        except (EndpointResolutionError, ClientError) as e:
            self.errors.append(f"Elastic IP access error in {region}: {str(e)}")

        return elastic_ips

    def _scan_rds_instances(self, region: str) -> List[Dict[str, Any]]:
        """Scan RDS instances"""
        rds_instances = []
        rds_client = boto3.client("rds", region_name=region)

        try:
            response = rds_client.describe_db_instances()
            for db_instance in response.get("DBInstances", []):
                rds_instances.append(
                    {
                        "type": "RDS",
                        "id": db_instance.get("DBInstanceIdentifier"),
                        "name": db_instance.get("DBInstanceIdentifier"),
                        "engine": db_instance.get("Engine"),
                        "instance_class": db_instance.get("DBInstanceClass"),
                        "allocated_storage_gb": db_instance.get("AllocatedStorage"),
                        "status": db_instance.get("DBInstanceStatus"),
                        "multi_az": db_instance.get("MultiAZ"),
                        "region": region,
                        "tags": db_instance.get("TagList", []),
                    }
                )
        except (EndpointResolutionError, ClientError) as e:
            self.errors.append(f"RDS access error in {region}: {str(e)}")

        return rds_instances

    def _scan_s3_buckets(self) -> List[Dict[str, Any]]:
        """Scan S3 buckets (global, not per-region)"""
        s3_buckets = []
        s3_client = boto3.client("s3")

        try:
            response = s3_client.list_buckets()
            for bucket in response.get("Buckets", []):
                s3_buckets.append(
                    {
                        "type": "S3",
                        "id": bucket.get("Name"),
                        "name": bucket.get("Name"),
                        "region": "global",
                        "creation_date": bucket.get("CreationDate"),
                    }
                )
        except (NoCredentialsError, ClientError) as e:
            self.errors.append(f"S3 access error: {str(e)}")

        return s3_buckets

    @staticmethod
    def _get_tag_value(tags: List[Dict[str, str]], key: str) -> str:
        """Extract tag value by key"""
        for tag in tags:
            if tag.get("Key") == key:
                return tag.get("Value")
        return "N/A"
