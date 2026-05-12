"""
AWS Service Registry - Maps AWS service names to their ReactFlow node properties.
Used by the architecture generator to produce correctly-formatted ReactFlow JSON.
"""

# Standard node dimensions
SERVICE_WIDTH = 130
SERVICE_HEIGHT = 83
GROUP_DEFAULT_WIDTH = 400
GROUP_DEFAULT_HEIGHT = 250

# AWS service category colors
CATEGORY_COLORS = {
    "Compute": "#FF9900",
    "Storage": "#569A31",
    "Database": "#3B48CC",
    "Networking": "#8C4FFF",
    "Security": "#DD344C",
    "Application Integration": "#FF4F8B",
    "Management": "#E7157B",
    "Analytics": "#8C4FFF",
    "Machine Learning": "#01A88D",
    "Containers": "#FF9900",
    "Developer Tools": "#437F97",
}

# Group node color
GROUP_COLOR = "#EF4444"

# Complete AWS service definitions
# key = lowercase identifier used to match user prompt
AWS_SERVICES = {
    # --- Compute ---
    "ec2": {
        "label": "EC2",
        "type": "Instance",
        "category": "Compute",
        "color": "#FF9900",
    },
    "lambda": {
        "label": "Lambda",
        "type": "Serverless Function",
        "category": "Compute",
        "color": "#FF9900",
    },
    "auto scaling": {
        "label": "Auto Scaling",
        "type": "Auto Scaling Group",
        "category": "Compute",
        "color": "#FF9900",
    },
    "elastic beanstalk": {
        "label": "Elastic Beanstalk",
        "type": "PaaS",
        "category": "Compute",
        "color": "#FF9900",
    },
    "lightsail": {
        "label": "Lightsail",
        "type": "Virtual Server",
        "category": "Compute",
        "color": "#FF9900",
    },
    "node.js": {
        "label": "Node.js App",
        "type": "Application",
        "category": "Compute",
        "color": "#FF9900",
    },
    "nodejs": {
        "label": "Node.js App",
        "type": "Application",
        "category": "Compute",
        "color": "#FF9900",
    },
    "next.js": {
        "label": "Next.js App",
        "type": "Web Application",
        "category": "Compute",
        "color": "#FF9900",
    },
    "nextjs": {
        "label": "Next.js App",
        "type": "Web Application",
        "category": "Compute",
        "color": "#FF9900",
    },
    "express": {
        "label": "Express.js",
        "type": "Backend API",
        "category": "Compute",
        "color": "#FF9900",
    },

    # --- Containers ---
    "ecs": {
        "label": "ECS",
        "type": "Container Service",
        "category": "Containers",
        "color": "#FF9900",
    },
    "eks": {
        "label": "EKS",
        "type": "Kubernetes Service",
        "category": "Containers",
        "color": "#FF9900",
    },
    "fargate": {
        "label": "Fargate",
        "type": "Serverless Containers",
        "category": "Containers",
        "color": "#FF9900",
    },
    "ecr": {
        "label": "ECR",
        "type": "Container Registry",
        "category": "Containers",
        "color": "#FF9900",
    },

    # --- Networking ---
    "vpc": {
        "label": "VPC",
        "type": "Virtual Network",
        "category": "Networking",
        "color": "#8C4FFF",
    },
    "subnet": {
        "label": "Subnet",
        "type": "Subnet",
        "category": "Networking",
        "color": "#8C4FFF",
    },
    "alb": {
        "label": "ALB",
        "type": "Application Load Balancer",
        "category": "Networking",
        "color": "#8C4FFF",
    },
    "nlb": {
        "label": "NLB",
        "type": "Network Load Balancer",
        "category": "Networking",
        "color": "#8C4FFF",
    },
    "elb": {
        "label": "ELB",
        "type": "Load Balancer",
        "category": "Networking",
        "color": "#8C4FFF",
    },
    "cloudfront": {
        "label": "CloudFront",
        "type": "CDN",
        "category": "Networking",
        "color": "#8C4FFF",
    },
    "route 53": {
        "label": "Route 53",
        "type": "DNS",
        "category": "Networking",
        "color": "#8C4FFF",
    },
    "route53": {
        "label": "Route 53",
        "type": "DNS",
        "category": "Networking",
        "color": "#8C4FFF",
    },
    "api gateway": {
        "label": "API Gateway",
        "type": "API Management",
        "category": "Networking",
        "color": "#8C4FFF",
    },
    "nat gateway": {
        "label": "NAT Gateway",
        "type": "NAT",
        "category": "Networking",
        "color": "#8C4FFF",
    },
    "internet gateway": {
        "label": "Internet Gateway",
        "type": "IGW",
        "category": "Networking",
        "color": "#8C4FFF",
    },
    "igw": {
        "label": "Internet Gateway",
        "type": "IGW",
        "category": "Networking",
        "color": "#8C4FFF",
    },
    "transit gateway": {
        "label": "Transit Gateway",
        "type": "Transit Gateway",
        "category": "Networking",
        "color": "#8C4FFF",
    },
    "direct connect": {
        "label": "Direct Connect",
        "type": "Dedicated Connection",
        "category": "Networking",
        "color": "#8C4FFF",
    },

    # --- Storage ---
    "s3": {
        "label": "S3",
        "type": "Object Storage",
        "category": "Storage",
        "color": "#569A31",
    },
    "ebs": {
        "label": "EBS",
        "type": "Block Storage",
        "category": "Storage",
        "color": "#569A31",
    },
    "efs": {
        "label": "EFS",
        "type": "File Storage",
        "category": "Storage",
        "color": "#569A31",
    },
    "glacier": {
        "label": "S3 Glacier",
        "type": "Archive Storage",
        "category": "Storage",
        "color": "#569A31",
    },

    # --- Database ---
    "rds": {
        "label": "RDS",
        "type": "Relational Database",
        "category": "Database",
        "color": "#3B48CC",
    },
    "aurora": {
        "label": "Aurora",
        "type": "Relational Database",
        "category": "Database",
        "color": "#3B48CC",
    },
    "dynamodb": {
        "label": "DynamoDB",
        "type": "NoSQL Database",
        "category": "Database",
        "color": "#3B48CC",
    },
    "elasticache": {
        "label": "ElastiCache",
        "type": "In-Memory Cache",
        "category": "Database",
        "color": "#3B48CC",
    },
    "redshift": {
        "label": "Redshift",
        "type": "Data Warehouse",
        "category": "Database",
        "color": "#3B48CC",
    },
    "documentdb": {
        "label": "DocumentDB",
        "type": "Document Database",
        "category": "Database",
        "color": "#3B48CC",
    },
    "mongodb": {
        "label": "MongoDB (DocumentDB)",
        "type": "Document Database",
        "category": "Database",
        "color": "#3B48CC",
    },

    # --- Application Integration ---
    "sqs": {
        "label": "SQS",
        "type": "Message Queue",
        "category": "Application Integration",
        "color": "#FF4F8B",
    },
    "sns": {
        "label": "SNS",
        "type": "Notification Service",
        "category": "Application Integration",
        "color": "#FF4F8B",
    },
    "eventbridge": {
        "label": "EventBridge",
        "type": "Event Bus",
        "category": "Application Integration",
        "color": "#FF4F8B",
    },
    "step functions": {
        "label": "Step Functions",
        "type": "Workflow Orchestration",
        "category": "Application Integration",
        "color": "#FF4F8B",
    },
    "kinesis": {
        "label": "Kinesis",
        "type": "Data Streaming",
        "category": "Application Integration",
        "color": "#FF4F8B",
    },

    # --- Security ---
    "iam": {
        "label": "IAM",
        "type": "Identity Management",
        "category": "Security",
        "color": "#DD344C",
    },
    "cognito": {
        "label": "Cognito",
        "type": "User Authentication",
        "category": "Security",
        "color": "#DD344C",
    },
    "waf": {
        "label": "WAF",
        "type": "Web Application Firewall",
        "category": "Security",
        "color": "#DD344C",
    },
    "shield": {
        "label": "Shield",
        "type": "DDoS Protection",
        "category": "Security",
        "color": "#DD344C",
    },
    "kms": {
        "label": "KMS",
        "type": "Key Management",
        "category": "Security",
        "color": "#DD344C",
    },
    "secrets manager": {
        "label": "Secrets Manager",
        "type": "Secrets Management",
        "category": "Security",
        "color": "#DD344C",
    },
    "security group": {
        "label": "Security Group",
        "type": "Firewall",
        "category": "Security",
        "color": "#DD344C",
    },
    "nacl": {
        "label": "NACL",
        "type": "Network ACL",
        "category": "Security",
        "color": "#DD344C",
    },

    # --- Management & Monitoring ---
    "cloudwatch": {
        "label": "CloudWatch",
        "type": "Monitoring",
        "category": "Management",
        "color": "#E7157B",
    },
    "cloudtrail": {
        "label": "CloudTrail",
        "type": "Audit",
        "category": "Management",
        "color": "#E7157B",
    },
    "cloudformation": {
        "label": "CloudFormation",
        "type": "IaC",
        "category": "Management",
        "color": "#E7157B",
    },
    "systems manager": {
        "label": "Systems Manager",
        "type": "Operations Management",
        "category": "Management",
        "color": "#E7157B",
    },
    "config": {
        "label": "AWS Config",
        "type": "Compliance",
        "category": "Management",
        "color": "#E7157B",
    },

    # --- Machine Learning ---
    "sagemaker": {
        "label": "SageMaker",
        "type": "ML Platform",
        "category": "Machine Learning",
        "color": "#01A88D",
    },
    "bedrock": {
        "label": "Bedrock",
        "type": "Foundation Models",
        "category": "Machine Learning",
        "color": "#01A88D",
    },

    # --- Analytics ---
    "athena": {
        "label": "Athena",
        "type": "Query Service",
        "category": "Analytics",
        "color": "#8C4FFF",
    },
    "glue": {
        "label": "Glue",
        "type": "ETL Service",
        "category": "Analytics",
        "color": "#8C4FFF",
    },
    "emr": {
        "label": "EMR",
        "type": "Big Data",
        "category": "Analytics",
        "color": "#8C4FFF",
    },
}


def lookup_service(name: str) -> dict | None:
    """Look up a service definition by name (case-insensitive)."""
    key = name.strip().lower()
    if key in AWS_SERVICES:
        return AWS_SERVICES[key]
    # Try partial match
    for k, v in AWS_SERVICES.items():
        if key in k or k in key:
            return v
        if v["label"].lower() == key:
            return v
    return None


def get_service_list_summary() -> str:
    """Return a compact summary of all registered services for prompt injection."""
    lines = []
    by_category: dict[str, list] = {}
    for svc in AWS_SERVICES.values():
        cat = svc["category"]
        if cat not in by_category:
            by_category[cat] = []
        label = svc["label"]
        if label not in [s["label"] for s in by_category[cat]]:
            by_category[cat].append(svc)

    for cat, services in sorted(by_category.items()):
        labels = ", ".join(s["label"] for s in services)
        color = services[0]["color"]
        lines.append(f"- {cat} ({color}): {labels}")
    return "\n".join(lines)
