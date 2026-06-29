"""AI Analyzer Module - Uses Gemini to analyze AWS resources for cost optimization"""

import os
import json
from typing import Dict, List, Any
from google import genai


class AIAnalyzer:
    """Analyzes AWS resources using Gemini for cost optimization opportunities"""

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY environment variable not set. "
                "Set GEMINI_API_KEY or OPENAI_API_KEY."
            )
        self.client = genai.Client(api_key=api_key)
        

    def analyze_resources(self, resources: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Analyze AWS resources and return cost optimization recommendations"""

        try:
            prompt = self._build_analysis_prompt(resources)
            response = self.client.models.generate_content(
                model="gemini-1.5-flash-8b",
                contents=prompt
            )

            analysis_text = getattr(response, "text", str(response))

            # Parse the response into structured format
            analysis = self._parse_analysis(analysis_text, resources)
            return analysis

        except Exception as e:
            return {
                "status": "error",
                "message": f"AI API error: {str(e)}",
                "summary": None,
                "issues": [],
                "estimated_savings": "Unable to calculate",
            }

    def _build_analysis_prompt(self, resources: Dict[str, List[Dict[str, Any]]]) -> str:
        """Build the prompt for Gemini analysis"""

        resources_summary = self._summarize_resources(resources)

        prompt = f"""You are an AWS cost optimization expert. Analyze the following AWS resources and identify cost optimization opportunities.

AWS Resources Summary:
{resources_summary}

Please analyze these resources and provide:
1. A brief summary of the current infrastructure
2. A list of specific issues found, each with:
   - Resource ID and name
   - Issue type (e.g., over-provisioned, unused, misconfigured)
   - Severity (high/medium/low)
   - Explanation of the issue
   - Estimated monthly savings if fixed
   - AWS CLI command to fix the issue

3. Total estimated monthly savings potential

Focus on:
- EC2 instances with large instance types running at low utilization (over-provisioned)
- Unattached EBS volumes (paying for nothing)
- Unallocated Elastic IPs (charged when idle)
- RDS instances not in Multi-AZ when unnecessary or oversized
- S3 buckets without lifecycle policies
- Resources missing Name or Environment tags (untracked spend)

Return the response in JSON format with the following structure:
{{
    "summary": "Brief overview of infrastructure and recommendations",
    "resources_scanned": self._count_resources(resources),
    "issues": [
        {{
            "resource_id": "resource-id",
            "resource_name": "resource-name",
            "issue_type": "over-provisioned|unused|misconfigured",
            "severity": "high|medium|low",
            "explanation": "Detailed explanation",
            "estimated_monthly_savings": "$XXX",
            "fix_command": "aws cli command or boto3 code"
        }}
    ],
    "total_estimated_monthly_savings": "$XXX",
    "recommendations": ["recommendation 1", "recommendation 2"]
}}"""

        return prompt

    def _summarize_resources(self, resources: Dict[str, List[Dict[str, Any]]]) -> str:
        """Create a summary of resources for the prompt"""
        summary = []

        ec2_count = len(resources.get("ec2_instances", []))
        if ec2_count > 0:
            instances = resources["ec2_instances"]
            summary.append(
                f"EC2 Instances: {ec2_count} total. "
                f"Instance types: {self._get_instance_types(instances)}"
            )

        ebs_count = len(resources.get("ebs_volumes", []))
        if ebs_count > 0:
            volumes = resources["ebs_volumes"]
            total_size = sum(v.get("size_gb", 0) for v in volumes)
            summary.append(f"Unattached EBS Volumes: {ebs_count} total, {total_size}GB")

        eip_count = len(resources.get("elastic_ips", []))
        if eip_count > 0:
            summary.append(f"Unallocated Elastic IPs: {eip_count} total")

        rds_count = len(resources.get("rds_instances", []))
        if rds_count > 0:
            instances = resources["rds_instances"]
            summary.append(
                f"RDS Instances: {rds_count} total. "
                f"Instance classes: {self._get_rds_instance_classes(instances)}"
            )

        s3_count = len(resources.get("s3_buckets", []))
        if s3_count > 0:
            summary.append(f"S3 Buckets: {s3_count} total")

        return "\n".join(summary) if summary else "No resources found."

    def _parse_analysis(
        self, analysis_text: str, resources: Dict[str, List[Dict[str, Any]]]
    ) -> Dict[str, Any]:
        """Parse Gemini response into structured format"""
        try:
            # Try to extract JSON from the response
            import re

            json_match = re.search(r"\{.*\}", analysis_text, re.DOTALL)
            if json_match:
                analysis = json.loads(json_match.group())
            else:
                # Fallback if JSON not found
                analysis = {
                    "summary": analysis_text,
                    "resources_scanned": self._count_resources(resources),
                    "issues": [],
                    "total_estimated_monthly_savings": "Unable to calculate",
                }

            return {
                "status": "success",
                **analysis,
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to parse analysis: {str(e)}",
                "summary": analysis_text,
                "resources_scanned": self._count_resources(resources),
                "issues": [],
                "total_estimated_monthly_savings": "Unable to calculate",
            }

    @staticmethod
    def _count_resources(resources: Dict[str, List[Dict[str, Any]]]) -> int:
        """Count total resources"""
        count = 0
        for resource_list in resources.values():
            count += len(resource_list)
        return count

    @staticmethod
    def _get_instance_types(instances: List[Dict[str, Any]]) -> str:
        """Get unique instance types"""
        types = set()
        for instance in instances:
            instance_type = instance.get("instance_type")
            if instance_type:
                types.add(instance_type)
        return ", ".join(sorted(types)) if types else "None"

    @staticmethod
    def _get_rds_instance_classes(instances: List[Dict[str, Any]]) -> str:
        """Get unique RDS instance classes"""
        classes = set()
        for instance in instances:
            instance_class = instance.get("instance_class")
            if instance_class:
                classes.add(instance_class)
        return ", ".join(sorted(classes)) if classes else "None"
