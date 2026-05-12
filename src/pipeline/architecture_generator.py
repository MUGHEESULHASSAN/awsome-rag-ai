"""
Architecture Generator — takes a natural language prompt and produces
ReactFlow-compatible JSON for an AWS infrastructure diagram.

Flow:
  1. Retrieve relevant AWS docs from the vector store (RAG context).
  2. Build a system prompt that teaches the LLM the exact JSON schema.
  3. Send to Groq and parse the JSON from the response.
  4. Post-process: fill in missing fields, fix IDs, compute layout positions.
"""

import json
import re
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from langchain_groq import ChatGroq
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate

from src.config import GROQ_MODEL, TOP_K
from src.retrieve.retriever import get_retriever
from src.services.guardrails import check_query_scope, get_out_of_scope_message
from src.services.aws_registry import (
    AWS_SERVICES,
    GROUP_COLOR,
    GROUP_DEFAULT_HEIGHT,
    GROUP_DEFAULT_WIDTH,
    SERVICE_HEIGHT,
    SERVICE_WIDTH,
    get_service_list_summary,
    lookup_service,
)

# ---------------------------------------------------------------------------
# 1. RAG Retrieval
# ---------------------------------------------------------------------------

def retrieve_context(query: str, source: str = "local") -> Tuple[str, List[Document]]:
    """Retrieve relevant AWS docs for the user's architecture prompt."""
    if source == "both":
        k_each = max(1, TOP_K // 2)
        local_docs = get_retriever("local").invoke(query)[:k_each]
        web_docs = get_retriever("web").invoke(query)[:k_each]
        docs = local_docs + web_docs
    else:
        docs = get_retriever(source).invoke(query)

    context = "\n\n".join(d.page_content for d in docs)
    return context, docs


# ---------------------------------------------------------------------------
# 2. Prompt Template
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are an AWS architecture diagram generator. Your ONLY job is to output valid JSON that represents an AWS infrastructure diagram compatible with ReactFlow.

AVAILABLE AWS SERVICES (use these exact labels and categories):
{service_list}

OUTPUT FORMAT — you must produce a JSON object with this EXACT structure:
{{
  "nodes": [ ... ],
  "edges": [ ... ]
}}

NODE RULES:
1. Every service node MUST have these fields:
   - "id": "<category_lowercase>-<label_lowercase>-<unique_number>"  (e.g. "compute-ec2-001")
   - "data": {{ "label": "<ServiceName>", "type": "<ServiceType>", "category": "<Category>", "color": "<hex>" }}
   - "type": "service"
   - "parentNode": "<vpc_group_id>" or null (if not inside a VPC)

2. If any services belong inside a VPC, create a GROUP node:
   - "id": "vpc-group-<number>"
   - "data": {{ "label": "VPC", "color": "#EF4444" }}
   - "type": "group"
   - "style": {{ "width": <width>, "height": <height> }}
   Then set the child nodes' "parentNode" to this group's id.

3. Group nodes MUST appear BEFORE their children in the nodes array.

EDGE RULES:
- "source": "<source_node_id>"
- "target": "<target_node_id>"
- "sourceHandle": "top" | "bottom" | "left" | "right"
- "targetHandle": "top" | "bottom" | "left" | "right"
- "type": "smoothstep"
- "animated": true
- "markerEnd": {{ "type": "arrowclosed" }}
- "id": "reactflow__edge-<source_id><sourceHandle>-<target_id><targetHandle>"

IMPORTANT:
- Output ONLY the JSON object. No explanations, no markdown, no code fences.
- Use the exact service labels from the list above.
- Connect services logically (e.g. Route 53 → CloudFront → ALB → EC2 → RDS).
- Services inside a VPC: EC2, RDS, Aurora, ECS, EKS, Lambda (VPC-connected), ALB, NLB, ElastiCache, Redshift, NAT Gateway, Subnet.
- Services outside a VPC: Route 53, CloudFront, S3, IAM, CloudWatch, API Gateway, SQS, SNS, DynamoDB, Cognito, WAF.

AWS REFERENCE CONTEXT:
{context}"""


USER_PROMPT = """Generate a ReactFlow JSON architecture diagram for the following prompt:

"{user_prompt}"

Output ONLY valid JSON with "nodes" and "edges" arrays. No other text."""


# ---------------------------------------------------------------------------
# 3. LLM Call
# ---------------------------------------------------------------------------

def call_llm(user_prompt: str, context: str) -> str:
    """Send the prompt to the LLM and return the raw response text."""
    service_list = get_service_list_summary()

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", USER_PROMPT),
    ])

    llm = ChatGroq(
        model_name=GROQ_MODEL,
        temperature=0.1,       # Low temperature for structured output
        max_tokens=4096,       # Allow long JSON output
    )

    messages = prompt.format_messages(
        service_list=service_list,
        context=context,
        user_prompt=user_prompt,
    )

    response = llm.invoke(messages)
    return response.content


# ---------------------------------------------------------------------------
# 4. JSON Extraction & Parsing
# ---------------------------------------------------------------------------

def extract_json(raw: str) -> Optional[Dict]:
    """Extract the JSON object from the LLM response (handles code fences, extra text)."""
    # 1. Try the entire string as JSON
    try:
        return json.loads(raw.strip())
    except json.JSONDecodeError:
        pass

    # 2. Try to find JSON inside code fences
    fence_match = re.search(r"```(?:json)?\s*(\{[\s\S]*?\})\s*```", raw)
    if fence_match:
        try:
            return json.loads(fence_match.group(1))
        except json.JSONDecodeError:
            pass

    # 3. Find the first { ... } block using brace matching
    start = raw.find("{")
    if start == -1:
        return None

    depth = 0
    for i in range(start, len(raw)):
        if raw[i] == "{":
            depth += 1
        elif raw[i] == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(raw[start : i + 1])
                except json.JSONDecodeError:
                    return None
    return None


# ---------------------------------------------------------------------------
# 5. Layout Engine — auto-position nodes
# ---------------------------------------------------------------------------

HORIZONTAL_GAP = 200
VERTICAL_GAP = 160
GROUP_PADDING = 40
GROUP_INTERNAL_GAP = 20

def _compute_layout(nodes: List[Dict], edges: List[Dict]) -> List[Dict]:
    """Compute x/y positions for all nodes using a simple layered layout."""
    # Separate groups from service nodes
    groups = [n for n in nodes if n.get("type") == "group"]
    services = [n for n in nodes if n.get("type") != "group"]

    # Build adjacency for topological ordering
    node_ids = {n["id"] for n in nodes}
    children_of: Dict[str, List[Dict]] = {}  # group_id -> [child_nodes]
    standalone: List[Dict] = []

    for s in services:
        parent = s.get("parentNode")
        if parent and parent in node_ids:
            children_of.setdefault(parent, []).append(s)
        else:
            standalone.append(s)

    # Position standalone service nodes in a horizontal row
    x_cursor = 50
    y_standalone = 400   # Below the groups
    for node in standalone:
        node["position"] = {"x": round(x_cursor, 2), "y": round(y_standalone, 2)}
        x_cursor += SERVICE_WIDTH + HORIZONTAL_GAP

    # Position groups and their children
    gx_cursor = 50
    for grp in groups:
        kids = children_of.get(grp["id"], [])
        cols = max(len(kids), 1)
        grp_w = max(
            grp.get("style", {}).get("width", GROUP_DEFAULT_WIDTH),
            cols * (SERVICE_WIDTH + GROUP_INTERNAL_GAP) + GROUP_PADDING * 2,
        )
        grp_h = max(
            grp.get("style", {}).get("height", GROUP_DEFAULT_HEIGHT),
            SERVICE_HEIGHT + GROUP_PADDING * 2 + 40,  # +40 for group label
        )
        grp["position"] = {"x": round(gx_cursor, 2), "y": 50}
        grp.setdefault("style", {})
        grp["style"]["width"] = round(grp_w)
        grp["style"]["height"] = round(grp_h)

        # Position children inside the group (relative coords)
        cx = GROUP_PADDING
        cy = GROUP_PADDING + 30  # offset for group label
        for kid in kids:
            kid["position"] = {"x": round(cx, 2), "y": round(cy, 2)}
            cx += SERVICE_WIDTH + GROUP_INTERNAL_GAP

        gx_cursor += grp_w + HORIZONTAL_GAP

    return nodes


# ---------------------------------------------------------------------------
# 6. Post-Processor — fill in missing ReactFlow fields
# ---------------------------------------------------------------------------

def _generate_id() -> str:
    return str(int(time.time() * 1000))


def post_process(data: Dict) -> Dict:
    """Ensure every node/edge has all required ReactFlow fields."""
    nodes = data.get("nodes", [])
    edges = data.get("edges", [])

    # First pass — normalise node fields
    seen_ids = set()
    for node in nodes:
        # Ensure unique id
        if "id" not in node or node["id"] in seen_ids:
            node["id"] = f"{node.get('data', {}).get('category', 'svc').lower()}-{_generate_id()}"
        seen_ids.add(node["id"])

        # Enrich service data from registry
        label = node.get("data", {}).get("label", "")
        svc = lookup_service(label)
        if svc and node.get("type") != "group":
            node["data"].setdefault("type", svc["type"])
            node["data"].setdefault("category", svc["category"])
            node["data"].setdefault("color", svc["color"])

        if node.get("type") == "group":
            node["data"].setdefault("color", GROUP_COLOR)
            node.setdefault("style", {"width": GROUP_DEFAULT_WIDTH, "height": GROUP_DEFAULT_HEIGHT})
            node["width"] = node["style"]["width"]
            node["height"] = node["style"]["height"]
        else:
            node.setdefault("type", "service")
            node.setdefault("width", SERVICE_WIDTH)
            node.setdefault("height", SERVICE_HEIGHT)

        node.setdefault("parentNode", None)
        node.setdefault("selected", False)
        node.setdefault("dragging", False)

    # Layout
    nodes = _compute_layout(nodes, edges)

    # Second pass — compute positionAbsolute
    node_map = {n["id"]: n for n in nodes}
    for node in nodes:
        parent_id = node.get("parentNode")
        pos = node.get("position", {"x": 0, "y": 0})
        if parent_id and parent_id in node_map:
            parent_pos = node_map[parent_id].get("position", {"x": 0, "y": 0})
            node["positionAbsolute"] = {
                "x": round(parent_pos["x"] + pos["x"], 2),
                "y": round(parent_pos["y"] + pos["y"], 2),
            }
        else:
            node["positionAbsolute"] = {"x": pos["x"], "y": pos["y"]}

    # Ensure group nodes come before their children
    groups_list = [n for n in nodes if n.get("type") == "group"]
    non_groups = [n for n in nodes if n.get("type") != "group"]
    nodes = groups_list + non_groups

    # Process edges
    valid_ids = {n["id"] for n in nodes}
    clean_edges = []
    for edge in edges:
        src = edge.get("source", "")
        tgt = edge.get("target", "")
        if src not in valid_ids or tgt not in valid_ids:
            continue  # skip broken edges

        edge.setdefault("sourceHandle", "bottom")
        edge.setdefault("targetHandle", "top")
        edge.setdefault("type", "smoothstep")
        edge.setdefault("animated", True)
        edge.setdefault("markerEnd", {"type": "arrowclosed"})
        edge.setdefault("interactionWidth", 20)
        edge.setdefault("reconnectable", True)

        sh = edge["sourceHandle"]
        th = edge["targetHandle"]
        edge.setdefault("id", f"reactflow__edge-{src}{sh}-{tgt}{th}")
        clean_edges.append(edge)

    return {
        "nodes": nodes,
        "edges": clean_edges,
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
    }


# ---------------------------------------------------------------------------
# 7. Public API
# ---------------------------------------------------------------------------

def generate_architecture(prompt: str, source: str = "local") -> Dict:
    """
    End-to-end: prompt → RAG retrieval → LLM → JSON → post-process → output.
    Returns the final ReactFlow-compatible dict.
    """
    # Guardrail check — ensure prompt is about AWS architecture
    # Use keyword-based detection (fast) by default, LLM only if uncertain
    is_in_scope, reason = check_query_scope(prompt, use_llm=True)
    if not is_in_scope:
        # Return an error response indicating the query is out of scope
        return {
            "error": "OUT_OF_SCOPE",
            "message": get_out_of_scope_message(prompt),
            "nodes": [],
            "edges": [],
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        }
    
    print(f"\n{'='*60}")
    print("AWS ARCHITECTURE GENERATOR")
    print(f"{'='*60}")

    # Step 1 — Retrieve context
    print(f"\n[1/4] Retrieving AWS context from {source} index...")
    context, docs = retrieve_context(prompt, source)
    if not docs:
        print("  ⚠️  No relevant documents found. Generating without context...")
        context = "No specific context available. Use general AWS knowledge."
    else:
        print(f"  ✓ Retrieved {len(docs)} relevant chunks")

    # Step 2 — Call LLM
    print(f"\n[2/4] Generating architecture with {GROQ_MODEL}...")
    print(f"  Prompt: \"{prompt}\"")
    raw_response = call_llm(prompt, context)
    print(f"  ✓ Got LLM response ({len(raw_response)} chars)")

    # Step 3 — Parse JSON
    print(f"\n[3/4] Parsing JSON...")
    parsed = extract_json(raw_response)
    if parsed is None:
        print("  ❌ Failed to parse JSON from LLM response.")
        print(f"  Raw response:\n{raw_response[:500]}")
        print("\n  Falling back to prompt-based generation...")
        parsed = _fallback_generate(prompt)

    node_count = len(parsed.get("nodes", []))
    edge_count = len(parsed.get("edges", []))
    print(f"  ✓ Parsed {node_count} nodes, {edge_count} edges")

    # Step 4 — Post-process
    print(f"\n[4/4] Post-processing (layout, fields, validation)...")
    result = post_process(parsed)
    print(f"  ✓ Final: {len(result['nodes'])} nodes, {len(result['edges'])} edges")
    print(f"{'='*60}\n")

    return result


# ---------------------------------------------------------------------------
# 8. Fallback — keyword-based generation when LLM fails
# ---------------------------------------------------------------------------

# Common architecture keywords to look for
_KEYWORD_MAP = {
    "ec2": "ec2", "instance": "ec2", "server": "ec2", "compute": "ec2",
    "vpc": "vpc", "virtual private cloud": "vpc", "network": "vpc",
    "s3": "s3", "bucket": "s3", "storage": "s3", "object storage": "s3",
    "rds": "rds", "database": "rds", "mysql": "rds", "postgres": "rds", "sql": "rds",
    "dynamodb": "dynamodb", "nosql": "dynamodb",
    "lambda": "lambda", "serverless": "lambda", "function": "lambda",
    "ecs": "ecs", "container": "ecs", "docker": "ecs",
    "eks": "eks", "kubernetes": "eks", "k8s": "eks",
    "alb": "alb", "load balancer": "alb", "elb": "alb",
    "cloudfront": "cloudfront", "cdn": "cloudfront",
    "route 53": "route53", "route53": "route53", "dns": "route53",
    "api gateway": "api gateway", "api": "api gateway",
    "sqs": "sqs", "queue": "sqs", "message queue": "sqs",
    "sns": "sns", "notification": "sns",
    "cloudwatch": "cloudwatch", "monitoring": "cloudwatch",
    "iam": "iam", "security": "iam", "identity": "iam",
    "cognito": "cognito", "auth": "cognito", "authentication": "cognito",
    "waf": "waf", "firewall": "waf",
    "nat gateway": "nat gateway", "nat": "nat gateway",
    "elasticache": "elasticache", "redis": "elasticache", "cache": "elasticache",
    "aurora": "aurora",
    "fargate": "fargate",
    "ecr": "ecr", "registry": "ecr",
    "eventbridge": "eventbridge", "events": "eventbridge",
    "kinesis": "kinesis", "streaming": "kinesis",
    "sagemaker": "sagemaker", "ml": "sagemaker", "machine learning": "sagemaker",
}

# Services that live inside a VPC
_VPC_INTERNAL = {"ec2", "rds", "aurora", "ecs", "eks", "alb", "nlb", "elb",
                  "elasticache", "redshift", "nat gateway", "fargate", "subnet"}

# Standard flow connections (from → to)
_FLOW_ORDER = [
    "route53", "cloudfront", "waf", "api gateway", "alb", "nlb", "elb",
    "ec2", "ecs", "eks", "fargate", "lambda",
    "sqs", "sns", "eventbridge", "kinesis",
    "rds", "aurora", "dynamodb", "elasticache", "redshift", "s3",
    "cloudwatch", "cloudtrail", "iam", "cognito",
]


def _fallback_generate(prompt: str) -> Dict:
    """Generate architecture from keyword extraction when LLM JSON parsing fails."""
    prompt_lower = prompt.lower()
    found_services: list[str] = []

    # Extract services from prompt
    for keyword, svc_key in _KEYWORD_MAP.items():
        if keyword in prompt_lower and svc_key not in found_services:
            found_services.append(svc_key)

    if not found_services:
        # Minimal default
        found_services = ["vpc", "ec2"]

    # Determine if we need a VPC group
    need_vpc_group = any(s in _VPC_INTERNAL for s in found_services)
    vpc_children = [s for s in found_services if s in _VPC_INTERNAL]
    standalone = [s for s in found_services if s not in _VPC_INTERNAL and s != "vpc"]

    nodes = []
    node_ids: Dict[str, str] = {}  # svc_key → node_id

    # Create VPC group if needed
    vpc_group_id = None
    if need_vpc_group:
        vpc_group_id = f"vpc-group-{_generate_id()}"
        nodes.append({
            "id": vpc_group_id,
            "data": {"label": "VPC", "color": GROUP_COLOR},
            "type": "group",
            "style": {"width": GROUP_DEFAULT_WIDTH, "height": GROUP_DEFAULT_HEIGHT},
        })

    # Create service nodes
    for svc_key in found_services:
        if svc_key == "vpc" and need_vpc_group:
            continue  # Already covered by group node

        svc = lookup_service(svc_key)
        if not svc:
            continue

        ts = _generate_id()
        cat_lower = svc["category"].lower().replace(" ", "-")
        node_id = f"{cat_lower}-{svc['label'].lower().replace(' ', '-')}-{ts}"
        node_ids[svc_key] = node_id

        node = {
            "id": node_id,
            "data": {
                "label": svc["label"],
                "type": svc["type"],
                "category": svc["category"],
                "color": svc["color"],
            },
            "type": "service",
            "parentNode": vpc_group_id if svc_key in _VPC_INTERNAL else None,
        }
        nodes.append(node)

    # Create edges based on flow order
    ordered_found = [s for s in _FLOW_ORDER if s in node_ids]
    edges = []
    for i in range(len(ordered_found) - 1):
        src_key = ordered_found[i]
        tgt_key = ordered_found[i + 1]
        src_id = node_ids[src_key]
        tgt_id = node_ids[tgt_key]
        edges.append({
            "source": src_id,
            "target": tgt_id,
        })

    return {"nodes": nodes, "edges": edges}
