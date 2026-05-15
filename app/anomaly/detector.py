"""
Infrastructure Log Anomaly Detector
Analyzes infrastructure logs using AI to detect anomalies,
predict failures, and recommend remediation actions.
Directly addresses: "anomaly detection in infrastructure logs"
"""

import os
import json
import re
from datetime import datetime
from openai import OpenAI
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ── Sample log patterns for demo ─────────────────────────────────────────────
SAMPLE_LOGS = {
    "Kubernetes cluster": """
2024-01-15 09:00:01 INFO  kubelet Node node-01 ready
2024-01-15 09:00:15 INFO  kubelet Node node-02 ready
2024-01-15 09:01:02 WARNING scheduler Pod pending: insufficient CPU resources
2024-01-15 09:01:45 ERROR  kubelet Failed to pull image: connection timeout
2024-01-15 09:02:03 WARNING kubelet Node node-03 disk pressure detected
2024-01-15 09:02:55 ERROR  etcd Leader election failed, retrying...
2024-01-15 09:03:10 CRITICAL kubelet Node node-03 NotReady: DiskPressure
2024-01-15 09:03:45 ERROR  kube-proxy iptables sync failed
2024-01-15 09:04:01 WARNING scheduler 15 pods pending, cluster CPU at 94%
2024-01-15 09:04:30 ERROR  kubelet Evicting pod due to disk pressure
""",
    "AWS Lambda + API Gateway": """
2024-01-15 10:00:01 INFO  lambda Function cold start: 450ms
2024-01-15 10:00:15 INFO  api-gateway GET /api/users 200 45ms
2024-01-15 10:01:02 INFO  lambda Function execution: 120ms
2024-01-15 10:01:45 WARNING lambda Timeout approaching: 2800ms/3000ms
2024-01-15 10:02:03 ERROR  lambda Task timed out after 3.00 seconds
2024-01-15 10:02:15 ERROR  api-gateway 504 Gateway Timeout /api/orders
2024-01-15 10:02:55 ERROR  lambda Rate limit exceeded: 429
2024-01-15 10:03:10 WARNING rds Connection pool exhausted: 98/100
2024-01-15 10:03:45 ERROR  rds Deadlock detected, transaction rolled back
2024-01-15 10:04:01 CRITICAL lambda Function error rate: 34% (threshold: 5%)
""",
    "Docker Swarm": """
2024-01-15 11:00:01 INFO  swarm Service web-api scaled to 3 replicas
2024-01-15 11:00:15 INFO  overlay Network connectivity healthy
2024-01-15 11:01:02 WARNING swarm Container memory at 87% limit
2024-01-15 11:01:45 ERROR  container OOMKilled: container exceeded memory limit
2024-01-15 11:02:03 WARNING swarm Service web-api: 1/3 replicas running
2024-01-15 11:02:55 ERROR  overlay Network partition detected between nodes
2024-01-15 11:03:10 ERROR  registry Failed to pull image: unauthorized
2024-01-15 11:03:45 CRITICAL swarm Service web-api health check failing
2024-01-15 11:04:01 ERROR  volume Mount failed: device busy
2024-01-15 11:04:30 WARNING swarm Manager node quorum at risk
"""
}


def get_client():
    try:
        if hasattr(st, 'secrets') and "OPENAI_API_KEY" in st.secrets:
            os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]
    except Exception:
        pass
    return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def analyze_logs(log_text: str, context: str = "infrastructure") -> dict:
    """
    AI-powered log analysis that:
    1. Detects anomalies and patterns
    2. Assesses severity and blast radius
    3. Identifies root cause candidates
    4. Recommends remediation steps
    """
    client = get_client()

    prompt = f"""You are a senior DevOps / SRE engineer analyzing infrastructure logs.
Analyze these logs and return a JSON response with this exact structure:

{{
  "severity": "critical|high|medium|low",
  "summary": "One sentence summary of what is happening",
  "anomalies": [
    {{"type": "string", "description": "string", "severity": "critical|high|medium|low", "count": number}}
  ],
  "root_cause_candidates": ["string", "string"],
  "blast_radius": "string describing what systems/users are affected",
  "recommended_actions": [
    {{"priority": 1, "action": "string", "command": "optional kubectl/aws/docker command", "rationale": "string"}}
  ],
  "escalate_immediately": true|false,
  "escalation_reason": "string if escalate_immediately is true"
}}

Infrastructure context: {context}

Logs to analyze:
{log_text[:3000]}

Return ONLY the JSON object, no markdown, no explanation."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=1500
        )
        raw = response.choices[0].message.content.strip()
        raw = raw.replace("```json", "").replace("```", "").strip()
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "severity": "unknown",
            "summary": "Could not parse log analysis",
            "anomalies": [],
            "root_cause_candidates": [],
            "blast_radius": "Unknown",
            "recommended_actions": [],
            "escalate_immediately": False,
            "escalation_reason": ""
        }
    except Exception as e:
        return {"error": str(e)}


def extract_log_stats(log_text: str) -> dict:
    """Quick stats about a log file"""
    lines = log_text.strip().split("\n")
    levels = {"ERROR": 0, "WARNING": 0, "CRITICAL": 0, "INFO": 0}
    for line in lines:
        for level in levels:
            if level in line:
                levels[level] += 1
    return {
        "total_lines": len(lines),
        "errors": levels["ERROR"],
        "warnings": levels["WARNING"],
        "critical": levels["CRITICAL"],
        "info": levels["INFO"],
        "error_rate_pct": round((levels["ERROR"] + levels["CRITICAL"]) / max(len(lines), 1) * 100, 1)
    }
