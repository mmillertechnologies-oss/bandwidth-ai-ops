"""
AI IT Troubleshooting Agent
Uses LangChain tools to diagnose and resolve infrastructure issues.
Directly addresses: "AI-assisted IT troubleshooting"
and "agentic frameworks such as LangChain"
"""

import os
import json
import subprocess
from openai import OpenAI
from langchain.tools import tool
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ── Knowledge base of known issues ───────────────────────────────────────────
RUNBOOK_KB = {
    "OOMKilled": {
        "cause": "Container exceeded memory limit",
        "immediate": "kubectl rollout restart deployment/<name>",
        "fix": "Increase memory limits in deployment spec or optimize application memory usage",
        "monitor": "kubectl top pods --sort-by=memory"
    },
    "CrashLoopBackOff": {
        "cause": "Container repeatedly crashing on startup",
        "immediate": "kubectl logs <pod> --previous",
        "fix": "Check application logs, verify environment variables and config maps",
        "monitor": "kubectl describe pod <pod>"
    },
    "ImagePullBackOff": {
        "cause": "Cannot pull container image from registry",
        "immediate": "kubectl describe pod <pod> | grep -A5 Events",
        "fix": "Verify image name/tag, check registry credentials, confirm network access",
        "monitor": "kubectl get events --sort-by=.metadata.creationTimestamp"
    },
    "ConnectionPoolExhausted": {
        "cause": "Database connection pool full — too many concurrent connections",
        "immediate": "Check active connections: SHOW PROCESSLIST;",
        "fix": "Increase pool size, implement connection pooling (PgBouncer), optimize query performance",
        "monitor": "SELECT count(*) FROM pg_stat_activity;"
    },
    "DiskPressure": {
        "cause": "Node running out of disk space",
        "immediate": "df -h && docker system prune -a",
        "fix": "Increase disk size, implement log rotation, clean up unused images",
        "monitor": "kubectl describe node <node> | grep -A5 Conditions"
    },
    "HighCPU": {
        "cause": "CPU utilization exceeding threshold",
        "immediate": "kubectl top nodes && kubectl top pods",
        "fix": "Scale horizontally with HPA, optimize CPU-intensive workloads",
        "monitor": "kubectl get hpa --all-namespaces"
    },
    "LambdaTimeout": {
        "cause": "Lambda function exceeding execution time limit",
        "immediate": "Check CloudWatch logs for slow operations",
        "fix": "Optimize DB queries, add caching, increase timeout limit, use async patterns",
        "monitor": "aws cloudwatch get-metric-statistics --metric-name Duration"
    }
}


def get_client():
    try:
        if hasattr(st, 'secrets') and "OPENAI_API_KEY" in st.secrets:
            os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]
    except Exception:
        pass
    return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def get_llm():
    try:
        if hasattr(st, 'secrets') and "OPENAI_API_KEY" in st.secrets:
            os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]
    except Exception:
        pass
    return ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.1,
        openai_api_key=os.getenv("OPENAI_API_KEY")
    )


@tool
def search_runbook(issue_keyword: str) -> str:
    """
    Search the internal runbook for known issues and their solutions.
    Input: keyword like 'OOMKilled', 'CrashLoopBackOff', 'DiskPressure'
    """
    results = []
    for key, data in RUNBOOK_KB.items():
        if issue_keyword.lower() in key.lower() or any(
            issue_keyword.lower() in v.lower()
            for v in data.values() if isinstance(v, str)
        ):
            results.append(f"""
Issue: {key}
Cause: {data['cause']}
Immediate action: {data['immediate']}
Fix: {data['fix']}
Monitor: {data['monitor']}""")
    return "\n".join(results) if results else f"No runbook entry found for '{issue_keyword}'. Recommend escalation."


@tool
def generate_kubectl_command(task: str) -> str:
    """
    Generate the correct kubectl command for a given Kubernetes task.
    Input: description of what you want to do
    """
    client = get_client()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{
            "role": "user",
            "content": f"""Generate the correct kubectl command for this task: {task}
Return ONLY the command and a one-line explanation.
Format: COMMAND: <command>
EXPLANATION: <explanation>"""
        }],
        temperature=0,
        max_tokens=200
    )
    return response.choices[0].message.content


@tool
def generate_terraform_snippet(resource_description: str) -> str:
    """
    Generate a Terraform HCL snippet for a described AWS resource.
    Input: description of the infrastructure resource needed
    """
    client = get_client()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{
            "role": "user",
            "content": f"""Generate a production-ready Terraform HCL snippet for: {resource_description}
Include proper tags, security best practices, and comments.
Return only the Terraform code."""
        }],
        temperature=0,
        max_tokens=600
    )
    return response.choices[0].message.content


@tool
def analyze_error_message(error: str) -> str:
    """
    Analyze a specific error message and provide diagnosis and fix.
    Input: the exact error message or log line
    """
    client = get_client()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{
            "role": "user",
            "content": f"""As a senior SRE, analyze this error and provide:
1. Root cause
2. Immediate mitigation
3. Permanent fix
4. Prevention measures

Error: {error}

Be specific and technical."""
        }],
        temperature=0,
        max_tokens=500
    )
    return response.choices[0].message.content


@tool
def estimate_blast_radius(incident_description: str) -> str:
    """
    Estimate the blast radius and business impact of an incident.
    Input: description of the current incident or failure
    """
    client = get_client()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{
            "role": "user",
            "content": f"""As an incident commander, estimate the blast radius for:
{incident_description}

Provide:
- Affected systems (specific)
- Affected users (estimate)
- Business impact (revenue/SLA implications)
- Incident severity (P1/P2/P3/P4)
- Recommended incident commander actions"""
        }],
        temperature=0,
        max_tokens=400
    )
    return response.choices[0].message.content


ALL_TOOLS = [
    search_runbook,
    generate_kubectl_command,
    generate_terraform_snippet,
    analyze_error_message,
    estimate_blast_radius
]

AGENT_SYSTEM = """You are an expert AI infrastructure engineer and IT troubleshooter at a global communications company.

You have deep expertise in:
- Kubernetes, Docker, AWS (EC2, ECS/EKS, Lambda, RDS, S3)
- Terraform and Ansible infrastructure as code
- Log analysis and anomaly detection
- Incident response and runbook execution
- MLOps and AI workload deployment

When given an infrastructure problem:
1. Use search_runbook to check for known solutions first
2. Use analyze_error_message for specific errors
3. Use generate_kubectl_command for Kubernetes tasks
4. Use estimate_blast_radius for incidents
5. Use generate_terraform_snippet when IaC is needed

Always provide specific, actionable commands. Never give vague advice.
Reference real AWS service names, kubectl syntax, and Terraform resource types."""


def run_troubleshooting_agent(question: str, history: list = None) -> dict:
    """Run the IT troubleshooting agent"""
    from langchain_core.messages import HumanMessage, AIMessage
    import time

    llm = get_llm()
    prompt = ChatPromptTemplate.from_messages([
        ("system", AGENT_SYSTEM),
        MessagesPlaceholder(variable_name="chat_history", optional=True),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad")
    ])

    agent = create_openai_tools_agent(llm, ALL_TOOLS, prompt)
    executor = AgentExecutor(
        agent=agent,
        tools=ALL_TOOLS,
        verbose=False,
        max_iterations=6,
        handle_parsing_errors=True
    )

    chat_history = []
    if history:
        for msg in history[-4:]:
            if msg["role"] == "user":
                chat_history.append(HumanMessage(content=msg["content"]))
            else:
                chat_history.append(AIMessage(content=msg["content"]))

    start = time.time()
    result = executor.invoke({"input": question, "chat_history": chat_history})
    latency = round(time.time() - start, 1)

    return {
        "answer": result["output"],
        "latency": latency
    }
