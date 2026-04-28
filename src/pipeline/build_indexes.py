import sys
from src.ingest.local_ingest import load_local_documents
from src.ingest.web_ingest import load_web_documents
from src.chunking.chunker import chunk_documents
from src.store.vector_store import add_documents_to_store


def build_local_index() -> None:
    print("\n" + "="*60)
    print("BUILDING LOCAL INDEX")
    print("="*60)
    docs = load_local_documents()
    if not docs:
        print("⚠️  No local documents found in data/local_docs/")
        return
    print(f"✓ Loaded {len(docs)} documents")
    chunks = chunk_documents(docs)
    print(f"✓ Created {len(chunks)} chunks")
    add_documents_to_store(chunks, source="local")
    print(f"✓ Indexed {len(chunks)} local chunks.\n")


def build_web_index(urls: list[str]) -> None:
    print("="*60)
    print("BUILDING WEB INDEX")
    print("="*60)
    if not urls:
        print("No web URLs provided.")
        return
    docs = load_web_documents(urls)
    if not docs:
        print("⚠️  No web documents fetched.")
        return
    print(f"✓ Loaded {len(docs)} documents")
    chunks = chunk_documents(docs)
    print(f"✓ Created {len(chunks)} chunks")
    add_documents_to_store(chunks, source="web")
    print(f"✓ Indexed {len(chunks)} web chunks.\n")


if __name__ == "__main__":
    urls = [
    # AWS Core Services Documentation
    "https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html",  # EC2 Overview
    "https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html",  # EC2 Instance Types
    "https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html",  # VPC Overview
    "https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Subnets.html",  # VPC Subnets
    "https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html",  # IAM Introduction
    "https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html",  # IAM Best Practices
    "https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html",  # S3 Overview
    "https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html",  # RDS Overview
    "https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html",  # DynamoDB

    # Compute & Containers
    "https://docs.aws.amazon.com/lambda/latest/dg/welcome.html",  # Lambda Overview
    "https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html",  # ECS Overview
    "https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html",  # EKS Overview

    # Networking & Content Delivery
    "https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html",  # ALB
    "https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html",  # NLB
    "https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html",  # CloudFront
    "https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/Welcome.html",  # Route 53
    "https://docs.aws.amazon.com/apigateway/latest/developerguide/welcome.html",  # API Gateway

    # Application Integration
    "https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/welcome.html",  # SQS
    "https://docs.aws.amazon.com/sns/latest/dg/welcome.html",  # SNS

    # Monitoring & Management
    "https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html",  # CloudWatch
    "https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html",  # CloudTrail

    # Infrastructure as Code
    "https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html",  # CloudFormation
    "https://developer.hashicorp.com/terraform/tutorials/aws-get-started",  # Terraform AWS
    "https://registry.terraform.io/providers/hashicorp/aws/latest/docs",  # Terraform AWS Provider

    # Architecture & Best Practices
    "https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html",  # Well-Architected
    "https://aws.amazon.com/architecture/",  # AWS Architecture Center
    "https://aws.amazon.com/solutions/",  # AWS Solutions Library
]
    
    # Parse command line args
    skip_web = "--skip-web" in sys.argv
    
    build_local_index()
    
    if not skip_web:
        build_web_index(urls)
    else:
        print("Web indexing skipped (use --skip-web to skip)\n")
    
    print("="*60)
    print("INDEX BUILDING COMPLETE")
    print("="*60)