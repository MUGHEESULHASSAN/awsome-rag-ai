"""
Guardrails system to detect out-of-scope questions.

This module ensures that user queries are within the scope of AWS Cloud Infrastructure
and Architecture Design. Out-of-scope queries are detected and appropriate responses
are provided to guide users back to relevant topics.

Scope:
  - AWS Services (EC2, RDS, Lambda, S3, etc.)
  - Cloud Architecture Design & Patterns
  - AWS Best Practices
  - Cost Optimization
  - Security in AWS
  - Infrastructure as Code (Terraform, CloudFormation)

Out of Scope:
  - General Programming (Python, JavaScript, databases not related to AWS)
  - Web Frameworks (React, Next.js, Vue, Angular)
  - Personal advice, politics, philosophy
  - Medical, legal, financial (non-AWS)
  - Unrelated technical domains
"""

from typing import Tuple

# =========================================================================
# KEYWORD-BASED SCOPE DETECTION (Fast)
# =========================================================================

IN_SCOPE_KEYWORDS = {
    # AWS Services
    "ec2", "rds", "s3", "lambda", "dynamodb", "sqs", "sns", "api gateway",
    "cloudfront", "route 53", "elb", "alb", "nlb", "aurora", "elasticache",
    "redshift", "emr", "kinesis", "firehose", "iam", "sts", "cognito",
    "kms", "secrets manager", "acm", "cloudwatch", "x-ray", "cloudtrail",
    "config", "trusted advisor", "service quotas", "vpc", "subnet", "nat",
    "vpn", "direct connect", "transit gateway", "efs", "ebs", "glacier",
    "backup", "disaster recovery", "rpo", "rto", "multi-region", "multi-az",
    "high availability", "scalability", "elasticity", "fault tolerance",
    "cloudformation", "terraform", "cdk", "sam", "infrastructure as code",
    "iac", "devops", "cicd", "pipeline", "codepipeline", "codebuild",
    "codedeploy", "codestar", "cost optimization", "reserved instances",
    "spot instances", "savings plan", "rightsizing", "autoscaling",
    "load balancing", "cross-region", "failover", "redundancy",
    "aws", "amazon", "cloud", "infrastructure", "architecture", "design",
    "pattern", "best practice", "well-architected", "pillar", "framework",
    "migration", "lift and shift", "6r", "6rs", "edge", "wavelength",
    "outposts", "snowball", "storage gateway", "batch", "parallel cluster",
    "iot", "greengrass", "sagemaker", "ml", "machine learning", "ai",
    "api", "compute", "network", "database", "storage", "analytics", "big data",
    "server", "client", "app", "application", "web", "mobile", "frontend", "backend",
    "fullstack", "3-tier", "three-tier", "n-tier", "microservices", "monolith",
    "docker", "container", "kubernetes", "k8s", "serverless", "function",
    "mongodb", "postgresql", "mysql", "redis", "mariadb", "sql", "nosql",
    "next.js", "nextjs", "react", "node.js", "nodejs", "express", "javascript", "typescript",
}

OUT_OF_SCOPE_KEYWORDS = {
    # Non-technical / Unrelated domains
    "medical", "healthcare", "doctor", "patient", "hospital", "medicine",
    "legal", "lawyer", "law", "contract", "litigation", "financial",
    "stock", "crypto", "bitcoin", "ethereum", "trading", "invest",
    "politics", "government", "election", "policy",
    "philosophy", "religion", "theology", "ethics", "metaphysics",
    "recipe", "cooking", "food", "sports", "games", "entertainment",
    "movie", "music", "book", "novel", "poem",
    "advice", "personal", "relationship", "dating", "love", "hate",
}

NEUTRAL_KEYWORDS = {
    "help", "what", "how", "why", "when", "where", "which", "who",
    "question", "issue", "problem", "error", "bug", "fix", "example",
    "tutorial", "guide", "documentation", "docs", "wiki", "explain",
}


def get_keyword_score(query: str) -> Tuple[float, str]:
    """
    Score a query based on keyword matching.
    
    Returns:
        Tuple of (confidence_score: float [0-1], classification: str)
        - confidence_score: 0.0 = definitely out-of-scope, 1.0 = definitely in-scope
        - classification: "in_scope", "out_of_scope", or "uncertain"
    """
    query_lower = query.lower().strip()
    
    # Reject very short or generic queries
    if len(query_lower) < 5:
        return (0.1, "out_of_scope")  # Too short, likely not about AWS
    
    # Give neutral score to greetings and short helpful words
    generic_words = {"hello", "hi", "hey", "test", "okay", "ok", "yes", "no", "thanks", "thank", "bye", "goodbye", "help"}
    if query_lower in generic_words:
        return (0.5, "uncertain")  # Let LLM or default logic handle greetings
    
    if len(query_lower.split()) == 1 and query_lower not in IN_SCOPE_KEYWORDS:
        return (0.2, "out_of_scope")  # One-word non-AWS word
    
    # Count keyword matches
    in_scope_count = sum(1 for kw in IN_SCOPE_KEYWORDS if kw in query_lower)
    out_of_scope_count = sum(1 for kw in OUT_OF_SCOPE_KEYWORDS if kw in query_lower)
    neutral_count = sum(1 for kw in NEUTRAL_KEYWORDS if kw in query_lower)
    
    # Simple scoring logic
    if in_scope_count > out_of_scope_count:
        # More in-scope keywords - definitely in scope
        confidence = min(1.0, 0.7 + (in_scope_count * 0.1))
        return (confidence, "in_scope")
    elif out_of_scope_count > in_scope_count:
        # More out-of-scope keywords - definitely out of scope
        confidence = min(1.0, 0.3 - (out_of_scope_count * 0.1))
        return (confidence, "out_of_scope")
    elif in_scope_count > 0:
        # Has some AWS keywords - lean towards in scope
        confidence = 0.75 + (in_scope_count * 0.05)
        return (confidence, "in_scope")
    elif out_of_scope_count > 0:
        # Has out-of-scope keywords - lean towards out of scope
        confidence = 0.25 - (out_of_scope_count * 0.05)
        return (confidence, "out_of_scope")
    elif neutral_count > 0:
        # Only neutral keywords - uncertain
        return (0.5, "uncertain")
    else:
        # No keywords matched at all - uncertain (let LLM decide if possible)
        return (0.4, "uncertain")


# =========================================================================
# LLM-BASED SCOPE DETECTION (Accurate)
# =========================================================================

SCOPE_CLASSIFIER_PROMPT = """You are a scope classifier for an AWS Architecture and Cloud Infrastructure assistant.

Your task is to classify if a user query is WITHIN SCOPE or OUT OF SCOPE.

SCOPE:
  - Questions about AWS services (EC2, RDS, Lambda, S3, etc.)
  - Cloud architecture design and best practices
  - Infrastructure as Code (Terraform, CloudFormation)
  - AWS cost optimization
  - AWS security practices
  - Cloud migration strategies
  - High availability and disaster recovery in AWS

OUT OF SCOPE:
  - General programming questions (Python, JavaScript, etc.)
  - Web development frameworks (React, Next.js, Angular, etc.)
  - Unrelated technical domains
  - Personal, medical, legal, or financial advice
  - Politics, philosophy, entertainment

Query: {query}

Respond with ONLY:
- "IN_SCOPE" if the query is about AWS and cloud infrastructure
- "OUT_OF_SCOPE" if the query is not related to AWS and cloud infrastructure

Do not explain. Only one word."""


def classify_with_llm(query: str) -> Tuple[bool, str]:
    """
    Use LLM to classify if a query is in-scope.
    
    Returns:
        Tuple of (is_in_scope: bool, reason: str)
    """
    try:
        from langchain_groq import ChatGroq
        from src.config import GROQ_MODEL
        
        llm = ChatGroq(
            model_name=GROQ_MODEL,
            temperature=0.0,  # Deterministic classification
            max_tokens=10,
        )
        
        prompt = SCOPE_CLASSIFIER_PROMPT.format(query=query)
        response = llm.invoke(prompt)
        classification = response.content.strip().upper()
        
        if "IN_SCOPE" in classification:
            return (True, "Query is related to AWS and cloud infrastructure")
        else:
            return (False, "Query is outside the scope of AWS architecture and cloud infrastructure")
    except Exception as e:
        # Fallback to keyword-based if LLM fails
        print(f"[Guardrails] LLM classification failed: {e}. Falling back to keyword-based.")
        confidence, keyword_classification = get_keyword_score(query)
        is_in_scope = keyword_classification == "in_scope"
        return (is_in_scope, "Keyword-based classification (LLM unavailable)")


# =========================================================================
# MAIN GUARDRAIL CHECK
# =========================================================================

def check_query_scope(query: str, use_llm: bool = False) -> Tuple[bool, str]:
    """
    Check if a query is within the scope of this RAG system.
    
    Args:
        query: The user query to check
        use_llm: If True, use LLM-based classification for accuracy (slower).
                If False, use keyword-based classification (faster). DEFAULT: False
    
    Returns:
        Tuple of (is_in_scope: bool, reason: str)
        - is_in_scope: True if query is within scope
        - reason: Explanation message
    """
    if not query.strip():
        return (False, "Please provide a question.")
    
    # Use keyword-based classification first (fast)
    confidence, classification = get_keyword_score(query)
    
    # If high confidence with keyword method, return immediately
    if confidence >= 0.8:  # Very confident in-scope
        return (True, "Query is clearly related to AWS and cloud infrastructure")
    if confidence <= 0.2:  # Very confident out-of-scope
        return (False, "Query is clearly outside the scope of AWS architecture")
    
    # For everything else, or if specifically requested, use LLM
    # We use LLM if it's "uncertain" or has mixed keywords
    if use_llm or (0.3 <= confidence <= 0.7) or classification == "uncertain":
        return classify_with_llm(query)
    
    # Default behavior for when use_llm is False
    if classification == "in_scope" and confidence >= 0.6:
        return (True, "Query appears related to AWS")
    
    return (False, "Query is outside the scope of AWS architecture and cloud infrastructure")


def get_out_of_scope_message(query: str) -> str:
    """
    Generate a helpful message for out-of-scope queries.
    """
    return f"""❌ Out of Scope

Your question appears to be outside the scope of this AWS Architecture & Cloud Infrastructure assistant.

**Your question:** {query}

**What I can help with:**
- AWS Architecture Design (EC2, RDS, Lambda, S3, etc.)
- Cloud Best Practices & Well-Architected Framework
- Infrastructure as Code (Terraform, CloudFormation)
- Cost Optimization & Reserved Instances
- Security & Compliance
- High Availability & Disaster Recovery
- Migration Strategies
- Multi-region & Multi-AZ Design

**Please try asking about:**
- "How do I design a 3-tier architecture with EC2 and RDS?"
- "What are AWS best practices for security?"
- "How can I optimize my AWS costs?"
- "Explain the different AWS database options"

Feel free to rephrase your question to focus on AWS and cloud infrastructure!"""
