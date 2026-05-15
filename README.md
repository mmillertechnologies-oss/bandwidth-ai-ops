# 🔧 AI-Powered IT Operations Platform

A production-grade AI platform embedded into infrastructure and DevOps workflows. Built specifically to demonstrate the skills required for the Bandwidth Applied AI Engineer role.

**[🔴 Live Demo](https://your-app.streamlit.app)**

---

## What It Does

| Module | Description | Bandwidth Requirement |
|---|---|---|
| **Log Anomaly Detection** | AI analyzes Kubernetes/AWS/Docker logs, detects anomalies, identifies root causes, estimates blast radius, generates remediation commands | "anomaly detection in infrastructure logs" |
| **AI IT Troubleshooter** | LangChain agent with 5 tools: runbook search, kubectl generator, Terraform snippets, error analysis, blast radius estimation | "AI-assisted IT troubleshooting" + "agentic frameworks such as LangChain" |
| **IaC Generator** | Natural language → production-ready Terraform, Ansible, Dockerfile, Kubernetes YAML | "Terraform and Ansible expertise" + "Docker and Kubernetes expertise" |

---

## Architecture

```
Infrastructure logs / IT question
        ↓
┌─────────────────────────────────────────┐
│  AI Ops Platform                        │
│                                         │
│  Log Analyzer:                          │
│  logs → GPT-4o-mini → anomaly report   │
│         root cause + remediation cmds   │
│                                         │
│  Troubleshooter Agent (LangChain):      │
│  question → AgentExecutor →             │
│    tool: search_runbook                 │
│    tool: generate_kubectl_command       │
│    tool: generate_terraform_snippet     │
│    tool: analyze_error_message          │
│    tool: estimate_blast_radius          │
│  → answer with specific commands        │
│                                         │
│  IaC Generator:                         │
│  description → Terraform/Ansible/       │
│    Dockerfile/Kubernetes YAML           │
└─────────────────────────────────────────┘
```

---

## Technologies Demonstrated

- **LangChain** — AgentExecutor with OpenAI function calling tools
- **Docker** — Dockerfile generation with multi-stage builds and security best practices
- **Kubernetes** — Log analysis, manifest generation (deployments, HPA, services)
- **AWS** — EKS, Lambda, ECS, IAM, VPC — all in Terraform generation and log analysis
- **Terraform** — Production HCL generation with proper modules, tags, and IAM
- **Ansible** — Idempotent playbook generation with handlers and error handling
- **GPT-4o-mini** — LLM-as-judge for log analysis and code generation
- **MLOps patterns** — Model serving, inference optimization patterns

---

## Run Locally

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
# Add OPENAI_API_KEY to .env
streamlit run streamlit_app.py
```

---

## Key Interview Talking Points

> "I built an AI-powered IT operations platform that directly maps to the Bandwidth engineering stack. The log anomaly detector uses GPT-4o-mini to analyze Kubernetes, AWS, and Docker logs — it detects anomalies, identifies root cause candidates, estimates blast radius, and generates specific remediation commands. The troubleshooter is a LangChain AgentExecutor with five tools including a runbook KB, kubectl command generator, and Terraform snippet generator. The IaC module generates production-ready Terraform, Ansible, Dockerfiles, and Kubernetes manifests from natural language — all with security best practices built in."
