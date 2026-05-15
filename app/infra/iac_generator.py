"""
IaC Generator
Generates Terraform and Ansible code from natural language descriptions.
Directly addresses: "Terraform and Ansible expertise"
"""

import os
from openai import OpenAI
import streamlit as st
from dotenv import load_dotenv

load_dotenv()


def get_client():
    try:
        if hasattr(st, 'secrets') and "OPENAI_API_KEY" in st.secrets:
            os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]
    except Exception:
        pass
    return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def generate_terraform(description: str, environment: str = "production") -> str:
    """Generate production-ready Terraform HCL from a description"""
    client = get_client()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{
            "role": "user",
            "content": f"""Generate production-ready Terraform HCL for: {description}
Environment: {environment}

Requirements:
- Use latest AWS provider syntax
- Include all required variables with descriptions
- Add proper tags (Name, Environment, ManagedBy=Terraform, Team)
- Follow security best practices (least privilege IAM, encryption at rest)
- Include outputs block
- Add inline comments explaining key decisions
- Use data sources where appropriate

Return complete, deployable Terraform code only."""
        }],
        temperature=0.1,
        max_tokens=1500
    )
    return response.choices[0].message.content


def generate_ansible(description: str, target: str = "all") -> str:
    """Generate Ansible playbook from a description"""
    client = get_client()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{
            "role": "user",
            "content": f"""Generate a production-ready Ansible playbook for: {description}
Target hosts: {target}

Requirements:
- Idempotent tasks (safe to run multiple times)
- Proper error handling with block/rescue
- Use variables for configurable values
- Include handlers where appropriate
- Add tags to tasks for selective execution
- Follow Ansible best practices
- Include a vars section with sensible defaults

Return complete, deployable Ansible YAML only."""
        }],
        temperature=0.1,
        max_tokens=1500
    )
    return response.choices[0].message.content


def generate_dockerfile(description: str, language: str = "python") -> str:
    """Generate optimized Dockerfile"""
    client = get_client()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{
            "role": "user",
            "content": f"""Generate a production-optimized Dockerfile for: {description}
Language/Runtime: {language}

Requirements:
- Multi-stage build to minimize image size
- Non-root user for security
- Proper layer caching optimization
- Health check instruction
- Environment variables with sensible defaults
- Label metadata (maintainer, version, description)
- .dockerignore considerations noted in comments

Return complete Dockerfile only."""
        }],
        temperature=0.1,
        max_tokens=800
    )
    return response.choices[0].message.content


def generate_kubernetes_manifest(description: str, manifest_type: str = "deployment") -> str:
    """Generate Kubernetes YAML manifest"""
    client = get_client()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{
            "role": "user",
            "content": f"""Generate a production-ready Kubernetes {manifest_type} manifest for: {description}

Requirements:
- Resource requests and limits defined
- Liveness and readiness probes
- Pod disruption budget if applicable
- Proper labels and selectors
- Security context (runAsNonRoot, readOnlyRootFilesystem)
- HorizontalPodAutoscaler if applicable
- ConfigMap/Secret references with comments

Return complete Kubernetes YAML only."""
        }],
        temperature=0.1,
        max_tokens=1200
    )
    return response.choices[0].message.content
