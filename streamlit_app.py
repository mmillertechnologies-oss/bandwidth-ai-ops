"""
AI-Powered IT Operations Platform
For Bandwidth Applied AI Engineer interview portfolio project
"""

import streamlit as st
import os, sys, time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.anomaly.detector import analyze_logs, extract_log_stats, SAMPLE_LOGS
from app.agents.troubleshooter import run_troubleshooting_agent
from app.infra.iac_generator import (
    generate_terraform, generate_ansible,
    generate_dockerfile, generate_kubernetes_manifest
)

st.set_page_config(
    page_title="AI Ops Platform",
    page_icon="🔧",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');
html,body,[class*="css"]{font-family:'Sora',sans-serif!important}
#MainMenu,footer,header{visibility:hidden}
.block-container{padding:1.5rem 2rem 4rem!important;max-width:1300px}

section[data-testid="stSidebar"]{background:#080c14!important;border-right:1px solid #0e1828}
section[data-testid="stSidebar"] *{color:#6e9cc4!important}
section[data-testid="stSidebar"] .stButton button{background:#0c1524!important;border:1px solid #142236!important;color:#6e9cc4!important;border-radius:8px!important}
section[data-testid="stSidebar"] .stButton button:hover{border-color:#f97316!important;color:#f97316!important}

.page-header{display:flex;align-items:center;gap:14px;padding:0 0 1.5rem;border-bottom:1px solid var(--color-border-tertiary);margin-bottom:1.5rem;flex-wrap:wrap;gap:16px}
.page-icon{width:44px;height:44px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:20px;flex-shrink:0}
.page-title{font-size:1.4rem;font-weight:600;color:var(--color-text-primary);margin:0}
.page-sub{font-size:.8rem;color:var(--color-text-tertiary);margin:2px 0 0}

.hero{background:linear-gradient(135deg,#080c14,#0d1a2e);border:0.5px solid #142236;border-radius:16px;padding:24px 32px;margin-bottom:1.5rem;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:16px}
.hero h1{font-size:1.6rem;font-weight:600;color:#fff;margin:0 0 6px}
.hero p{font-size:.85rem;color:#6e9cc4;margin:0;max-width:560px;line-height:1.6}
.tech-pills{display:flex;gap:6px;flex-wrap:wrap;margin-top:12px}
.tech-pill{font-size:.68rem;font-family:'JetBrains Mono',monospace;padding:3px 10px;border-radius:20px;font-weight:500}
.pill-k8s{background:#326ce520;color:#326ce5;border:1px solid #326ce540}
.pill-tf{background:#7b42bc20;color:#a875f7;border:1px solid #7b42bc40}
.pill-aws{background:#f9730020;color:#f97316;border:1px solid #f9730040}
.pill-lc{background:#22c55e20;color:#22c55e;border:1px solid #22c55e40}
.pill-docker{background:#2496ed20;color:#2496ed;border:1px solid #2496ed40}
.pill-ansible{background:#ee000020;color:#f87171;border:1px solid #ee000040}

.kpi-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:1.5rem}
.kpi-card{background:var(--color-background-primary);border:0.5px solid var(--color-border-tertiary);border-radius:var(--border-radius-lg);padding:14px 16px;box-shadow:0 1px 3px rgba(0,0,0,.04)}
.kpi-val{font-size:1.6rem;font-weight:600;line-height:1;margin-bottom:4px}
.kpi-label{font-size:.68rem;color:var(--color-text-tertiary);text-transform:uppercase;letter-spacing:.06em}

.section-title{font-size:.72rem;font-weight:600;text-transform:uppercase;letter-spacing:.08em;color:var(--color-text-tertiary);margin-bottom:10px;display:flex;align-items:center;gap:8px}
.section-title::after{content:'';flex:1;height:0.5px;background:var(--color-border-tertiary)}

.sev-critical{background:#fef2f2;border-left:4px solid #ef4444;border-radius:0 10px 10px 0;padding:10px 14px;margin-bottom:8px}
.sev-high{background:#fffbeb;border-left:4px solid #f59e0b;border-radius:0 10px 10px 0;padding:10px 14px;margin-bottom:8px}
.sev-medium{background:#eff6ff;border-left:4px solid #3b82f6;border-radius:0 10px 10px 0;padding:10px 14px;margin-bottom:8px}
.sev-low{background:#f0fdf4;border-left:4px solid #22c55e;border-radius:0 10px 10px 0;padding:10px 14px;margin-bottom:8px}
.sev-title{font-size:.82rem;font-weight:600;margin-bottom:3px}
.sev-desc{font-size:.75rem;line-height:1.5}

.action-row{display:flex;gap:10px;align-items:flex-start;padding:8px 0;border-bottom:0.5px solid var(--color-border-tertiary)}
.action-num{width:22px;height:22px;border-radius:50%;background:var(--color-background-info);color:var(--color-text-info);font-size:.7rem;font-weight:600;display:flex;align-items:center;justify-content:center;flex-shrink:0;margin-top:1px}
.action-body{flex:1}
.action-title{font-size:.82rem;font-weight:500;color:var(--color-text-primary);margin-bottom:3px}
.action-rationale{font-size:.72rem;color:var(--color-text-tertiary)}
.action-cmd{font-family:'JetBrains Mono',monospace;font-size:.72rem;background:var(--color-background-secondary);border:0.5px solid var(--color-border-secondary);border-radius:6px;padding:4px 8px;color:var(--color-text-secondary);margin-top:4px;word-break:break-all}

.chat-wrap{background:var(--color-background-secondary);border:0.5px solid var(--color-border-tertiary);border-radius:var(--border-radius-lg);padding:1.25rem;min-height:280px;max-height:460px;overflow-y:auto;margin-bottom:.75rem}
.msg-user{display:flex;justify-content:flex-end;margin-bottom:.75rem}
.msg-user-bubble{background:linear-gradient(135deg,#f97316,#ea580c);color:#fff;border-radius:16px 16px 4px 16px;padding:10px 16px;max-width:72%;font-size:.88rem;line-height:1.6}
.msg-ai{display:flex;gap:10px;margin-bottom:.75rem;align-items:flex-start}
.ai-av{width:30px;height:30px;background:linear-gradient(135deg,#f97316,#ea580c);border-radius:8px;flex-shrink:0;display:flex;align-items:center;justify-content:center;font-size:13px}
.ai-bubble{background:var(--color-background-primary);border:0.5px solid var(--color-border-tertiary);border-radius:4px 16px 16px 16px;padding:12px 16px;max-width:88%;font-size:.88rem;line-height:1.75;color:var(--color-text-primary);box-shadow:0 1px 3px rgba(0,0,0,.04)}
.msg-meta{font-size:.65rem;color:var(--color-text-tertiary);margin-top:5px;font-family:'JetBrains Mono',monospace}

.code-output{background:#0d1117;border-radius:10px;padding:16px;font-family:'JetBrains Mono',monospace;font-size:.75rem;color:#e6edf3;white-space:pre-wrap;word-break:break-word;max-height:500px;overflow-y:auto;line-height:1.6}
.stat-chip{display:inline-block;font-size:.7rem;font-family:'JetBrains Mono',monospace;padding:3px 10px;border-radius:8px;margin:2px;background:var(--color-background-secondary);color:var(--color-text-secondary);border:0.5px solid var(--color-border-tertiary)}
.stat-chip.error{background:#fef2f2;color:#ef4444;border-color:#fca5a5}
.stat-chip.warn{background:#fffbeb;color:#f59e0b;border-color:#fcd34d}
.stat-chip.ok{background:#f0fdf4;color:#22c55e;border-color:#86efac}

.empty-state{text-align:center;padding:3rem 1rem;color:var(--color-text-tertiary)}
.empty-icon{font-size:2.5rem;margin-bottom:10px}
.empty-title{font-size:.9rem;font-weight:500;color:var(--color-text-secondary);margin-bottom:5px}
.empty-sub{font-size:.78rem;line-height:1.6}
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
for k,v in {"active_tab":"overview","messages":[],"log_result":None,"iac_result":None}.items():
    if k not in st.session_state: st.session_state[k]=v

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("<div style='padding:1.5rem 0 1rem'><span style='font-size:1rem;font-weight:600;color:#f97316'>🔧 AI Ops Platform</span><div style='font-size:.7rem;color:#6e9cc4;margin-top:2px'>Bandwidth Applied AI Engineer</div></div>", unsafe_allow_html=True)

    api_key = os.getenv("OPENAI_API_KEY","")
    try:
        if hasattr(st,'secrets') and "OPENAI_API_KEY" in st.secrets:
            api_key = st.secrets["OPENAI_API_KEY"]
            os.environ["OPENAI_API_KEY"] = api_key
    except Exception: pass

    if api_key and api_key != "sk-your-key-here":
        st.markdown("<div style='font-size:.75rem;color:#22c55e;margin-bottom:1rem'>● OpenAI connected</div>", unsafe_allow_html=True)
    else:
        st.error("Add OPENAI_API_KEY")
        st.stop()

    tabs = [
        ("🏠","Overview","overview"),
        ("🔍","Log Anomaly Detection","anomaly"),
        ("🤖","AI Troubleshooter","troubleshooter"),
        ("⚙️","IaC Generator","iac"),
    ]
    for icon,label,key in tabs:
        if st.button(f"{icon} {label}", use_container_width=True, key=f"nav_{key}"):
            st.session_state.active_tab = key
            st.rerun()

    st.markdown("""
    <div style='margin-top:1.5rem;background:#0c1524;border-radius:8px;padding:12px'>
      <div style='font-size:.68rem;color:#6e9cc4;margin-bottom:8px;text-transform:uppercase;letter-spacing:.06em'>Technologies</div>
      <div style='font-size:.72rem;color:#6e9cc4;line-height:1.8'>
        🐳 Docker · Kubernetes<br>
        ☁️ AWS EKS · Lambda · ECS<br>
        🏗️ Terraform · Ansible<br>
        🔗 LangChain Agents<br>
        🤖 GPT-4o-mini<br>
        📊 MLOps · Drift detection
      </div>
    </div>""", unsafe_allow_html=True)

tab = st.session_state.active_tab

# ══════════════════════════════════════════════════════════════════════════════
# OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
if tab == "overview":
    st.markdown("""
    <div class="hero">
      <div>
        <h1>🔧 AI-Powered IT Operations Platform</h1>
        <p>Production-grade AI embedded into infrastructure and DevOps workflows. Anomaly detection, AI-assisted troubleshooting, and intelligent IaC generation — all in one platform.</p>
        <div class="tech-pills">
          <span class="tech-pill pill-k8s">Kubernetes</span>
          <span class="tech-pill pill-docker">Docker</span>
          <span class="tech-pill pill-aws">AWS EKS/Lambda/ECS</span>
          <span class="tech-pill pill-tf">Terraform</span>
          <span class="tech-pill pill-ansible">Ansible</span>
          <span class="tech-pill pill-lc">LangChain Agents</span>
        </div>
      </div>
    </div>""", unsafe_allow_html=True)

    st.markdown("""
    <div class="kpi-grid">
      <div class="kpi-card"><div class="kpi-val" style="color:#f97316">4</div><div class="kpi-label">AI-powered modules</div></div>
      <div class="kpi-card"><div class="kpi-val" style="color:#3b82f6">5</div><div class="kpi-label">Agent tools</div></div>
      <div class="kpi-card"><div class="kpi-val" style="color:#22c55e">3</div><div class="kpi-label">IaC formats</div></div>
      <div class="kpi-card"><div class="kpi-val" style="color:#a855f7">100%</div><div class="kpi-label">Job req coverage</div></div>
    </div>""", unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        st.markdown('<div class="section-title">What this platform does</div>', unsafe_allow_html=True)
        features = [
            ("🔍", "Log Anomaly Detection", "Paste Kubernetes, AWS, or Docker logs — AI detects anomalies, root causes, blast radius, and generates remediation commands"),
            ("🤖", "AI IT Troubleshooter", "LangChain agent with 5 tools: runbook search, kubectl generator, Terraform snippets, error analysis, blast radius estimation"),
            ("⚙️", "IaC Generator", "Natural language → production-ready Terraform, Ansible, Dockerfile, or Kubernetes YAML with security best practices built in"),
        ]
        for icon, title, desc in features:
            st.markdown(f"""
            <div style="background:var(--color-background-primary);border:0.5px solid var(--color-border-tertiary);border-radius:var(--border-radius-lg);padding:14px 16px;margin-bottom:8px">
              <div style="font-size:.9rem;font-weight:500;color:var(--color-text-primary);margin-bottom:5px">{icon} {title}</div>
              <div style="font-size:.78rem;color:var(--color-text-secondary);line-height:1.6">{desc}</div>
            </div>""", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="section-title">Bandwidth job requirements covered</div>', unsafe_allow_html=True)
        reqs = [
            ("✅", "RAG pipeline + LLM API integration", "Runbook KB with semantic search"),
            ("✅", "Agentic frameworks — LangChain", "5-tool agent for IT troubleshooting"),
            ("✅", "Kubernetes + Docker expertise", "Log analysis + K8s manifest generation"),
            ("✅", "Terraform + Ansible expertise", "AI-powered IaC generation"),
            ("✅", "AWS (EKS, Lambda, ECS, IAM)", "Log analysis + Terraform for all AWS services"),
            ("✅", "Anomaly detection in infra logs", "Core module with severity triage"),
            ("✅", "AI-assisted IT troubleshooting", "LangChain agent with runbook integration"),
            ("✅", "MLOps + model serving patterns", "Architecture and monitoring built in"),
            ("✅", "Build internal API layers", "FastAPI integration points documented"),
        ]
        for icon, req, detail in reqs:
            st.markdown(f"""
            <div style="display:flex;gap:8px;align-items:flex-start;padding:6px 0;border-bottom:0.5px solid var(--color-border-tertiary)">
              <span style="font-size:.82rem;flex-shrink:0">{icon}</span>
              <div>
                <div style="font-size:.8rem;font-weight:500;color:var(--color-text-primary)">{req}</div>
                <div style="font-size:.7rem;color:var(--color-text-tertiary)">{detail}</div>
              </div>
            </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# LOG ANOMALY DETECTION
# ══════════════════════════════════════════════════════════════════════════════
elif tab == "anomaly":
    st.markdown("""
    <div class="page-header">
      <div style="display:flex;align-items:center;gap:14px">
        <div class="page-icon" style="background:linear-gradient(135deg,#ef4444,#b91c1c)">🔍</div>
        <div><p class="page-title">Infrastructure Log Anomaly Detection</p>
        <p class="page-sub">Kubernetes · AWS · Docker · AI-powered root cause analysis</p></div>
      </div>
    </div>""", unsafe_allow_html=True)

    col_input, col_output = st.columns([1,1], gap="medium")

    with col_input:
        st.markdown('<div class="section-title">Log input</div>', unsafe_allow_html=True)

        sample_choice = st.selectbox("Load sample logs", ["— paste your own —"] + list(SAMPLE_LOGS.keys()))
        default_log = SAMPLE_LOGS.get(sample_choice, "") if sample_choice != "— paste your own —" else ""
        context = st.text_input("Infrastructure context", value=sample_choice if sample_choice != "— paste your own —" else "infrastructure", placeholder="e.g. production Kubernetes cluster")
        log_text = st.text_area("Paste infrastructure logs", value=default_log, height=280, placeholder="Paste your Kubernetes, AWS, Docker, or any infrastructure logs here...")

        if st.button("🔍 Analyze Logs", type="primary", use_container_width=True):
            if log_text.strip():
                with st.spinner("AI analyzing logs..."):
                    stats = extract_log_stats(log_text)
                    result = analyze_logs(log_text, context)
                    st.session_state.log_result = {"stats": stats, "analysis": result, "logs": log_text}
            else:
                st.warning("Paste some logs first or select a sample")

        # Quick stats
        if st.session_state.log_result:
            stats = st.session_state.log_result["stats"]
            st.markdown(f"""
            <div style="margin-top:10px;display:flex;flex-wrap:wrap;gap:5px">
              <span class="stat-chip">{stats['total_lines']} lines</span>
              <span class="stat-chip error">{stats['critical']} CRITICAL</span>
              <span class="stat-chip error">{stats['errors']} ERROR</span>
              <span class="stat-chip warn">{stats['warnings']} WARNING</span>
              <span class="stat-chip ok">{stats['info']} INFO</span>
              <span class="stat-chip {'error' if stats['error_rate_pct']>10 else 'warn' if stats['error_rate_pct']>5 else 'ok'}">{stats['error_rate_pct']}% error rate</span>
            </div>""", unsafe_allow_html=True)

    with col_output:
        st.markdown('<div class="section-title">AI analysis</div>', unsafe_allow_html=True)
        result_data = st.session_state.log_result

        if result_data and "analysis" in result_data:
            analysis = result_data["analysis"]
            if "error" in analysis:
                st.error(f"Analysis error: {analysis['error']}")
            else:
                sev = analysis.get("severity","unknown")
                sev_colors = {"critical":"#ef4444","high":"#f59e0b","medium":"#3b82f6","low":"#22c55e"}
                sc = sev_colors.get(sev,"#94a3b8")

                # Escalation banner
                if analysis.get("escalate_immediately"):
                    st.markdown(f'<div style="background:#fef2f2;border:1px solid #fca5a5;border-radius:10px;padding:12px 16px;margin-bottom:12px;font-size:.82rem;color:#991b1b"><strong>🚨 ESCALATE IMMEDIATELY</strong> — {analysis.get("escalation_reason","")}</div>', unsafe_allow_html=True)

                # Summary
                st.markdown(f"""
                <div style="background:var(--color-background-secondary);border-radius:10px;padding:14px 16px;margin-bottom:12px">
                  <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px">
                    <span style="font-size:.7rem;font-weight:600;padding:2px 8px;border-radius:10px;background:{sc}20;color:{sc};border:1px solid {sc}40;text-transform:uppercase">{sev}</span>
                    <span style="font-size:.82rem;font-weight:500;color:var(--color-text-primary)">{analysis.get('summary','')}</span>
                  </div>
                  <div style="font-size:.75rem;color:var(--color-text-secondary)"><strong>Blast radius:</strong> {analysis.get('blast_radius','Unknown')}</div>
                </div>""", unsafe_allow_html=True)

                # Anomalies
                anomalies = analysis.get("anomalies",[])
                if anomalies:
                    st.markdown('<div class="section-title">Detected anomalies</div>', unsafe_allow_html=True)
                    for a in anomalies:
                        asev = a.get("severity","medium")
                        st.markdown(f'<div class="sev-{asev}"><div class="sev-title">{a.get("type","")} — {a.get("count",0)} occurrences</div><div class="sev-desc">{a.get("description","")}</div></div>', unsafe_allow_html=True)

                # Root causes
                rca = analysis.get("root_cause_candidates",[])
                if rca:
                    st.markdown('<div class="section-title" style="margin-top:12px">Root cause candidates</div>', unsafe_allow_html=True)
                    for r in rca:
                        st.markdown(f'<div style="font-size:.78rem;color:var(--color-text-secondary);padding:4px 0;border-bottom:0.5px solid var(--color-border-tertiary)">→ {r}</div>', unsafe_allow_html=True)

                # Actions
                actions = analysis.get("recommended_actions",[])
                if actions:
                    st.markdown('<div class="section-title" style="margin-top:12px">Remediation actions</div>', unsafe_allow_html=True)
                    for a in actions:
                        cmd_html = f'<div class="action-cmd">{a.get("command","")}</div>' if a.get("command") else ""
                        st.markdown(f"""
                        <div class="action-row">
                          <div class="action-num">{a.get('priority',1)}</div>
                          <div class="action-body">
                            <div class="action-title">{a.get('action','')}</div>
                            <div class="action-rationale">{a.get('rationale','')}</div>
                            {cmd_html}
                          </div>
                        </div>""", unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="empty-state">
              <div class="empty-icon">🔍</div>
              <div class="empty-title">Paste logs and click Analyze</div>
              <div class="empty-sub">Load a sample from the dropdown<br>or paste your own infrastructure logs</div>
            </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# AI TROUBLESHOOTER
# ══════════════════════════════════════════════════════════════════════════════
elif tab == "troubleshooter":
    st.markdown("""
    <div class="page-header">
      <div style="display:flex;align-items:center;gap:14px">
        <div class="page-icon" style="background:linear-gradient(135deg,#f97316,#ea580c)">🤖</div>
        <div><p class="page-title">AI IT Troubleshooter</p>
        <p class="page-sub">LangChain agent · Runbook KB · kubectl · Terraform · Blast radius estimation</p></div>
      </div>
    </div>""", unsafe_allow_html=True)

    # Example questions
    examples = [
        "My Kubernetes pods are in CrashLoopBackOff — what do I do?",
        "Generate a kubectl command to drain a node safely before maintenance",
        "My Lambda function has a 34% error rate. How do I debug it?",
        "Write Terraform for an EKS cluster with node autoscaling",
        "My RDS connection pool is exhausted — what's the blast radius and fix?",
        "Generate Ansible to install and configure the Docker daemon on all nodes"
    ]

    cols = st.columns(3)
    for i, ex in enumerate(examples):
        with cols[i % 3]:
            if st.button(ex, key=f"ex_{i}", use_container_width=True):
                st.session_state["pending_q"] = ex
                st.rerun()

    st.markdown('<div class="section-title" style="margin-top:.75rem">Conversation</div>', unsafe_allow_html=True)

    st.markdown('<div class="chat-wrap">', unsafe_allow_html=True)
    if not st.session_state.messages:
        st.markdown("""
        <div class="empty-state">
          <div class="empty-icon">🤖</div>
          <div class="empty-title">AI Infrastructure Expert ready</div>
          <div class="empty-sub">Ask about Kubernetes, AWS, Terraform, Docker,<br>incident response, or any infrastructure issue.</div>
        </div>""", unsafe_allow_html=True)
    else:
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.markdown(f'<div class="msg-user"><div class="msg-user-bubble">{msg["content"]}</div></div>', unsafe_allow_html=True)
            else:
                meta = f'⏱ {msg.get("latency","?")}s · LangChain agent · GPT-4o-mini'
                st.markdown(f"""
                <div class="msg-ai">
                  <div class="ai-av">🤖</div>
                  <div>
                    <div class="ai-bubble">{msg["content"]}</div>
                    <div class="msg-meta">{meta}</div>
                  </div>
                </div>""", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    pending = st.session_state.pop("pending_q", None)
    question = st.chat_input("Ask any infrastructure or IT question...") or pending

    if question:
        st.session_state.messages.append({"role":"user","content":question})
        with st.spinner("Agent thinking and using tools..."):
            try:
                result = run_troubleshooting_agent(question, st.session_state.messages[:-1])
                st.session_state.messages.append({
                    "role":"assistant",
                    "content":result["answer"],
                    "latency":result["latency"]
                })
            except Exception as e:
                st.session_state.messages.append({"role":"assistant","content":f"Error: {e}","latency":0})
        st.rerun()

    if st.button("Clear conversation", use_container_width=False):
        st.session_state.messages = []
        st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# IaC GENERATOR
# ══════════════════════════════════════════════════════════════════════════════
elif tab == "iac":
    st.markdown("""
    <div class="page-header">
      <div style="display:flex;align-items:center;gap:14px">
        <div class="page-icon" style="background:linear-gradient(135deg,#7b42bc,#5b21b6)">⚙️</div>
        <div><p class="page-title">Infrastructure as Code Generator</p>
        <p class="page-sub">Natural language → Terraform · Ansible · Dockerfile · Kubernetes YAML</p></div>
      </div>
    </div>""", unsafe_allow_html=True)

    col_l, col_r = st.columns([1,1], gap="medium")

    with col_l:
        st.markdown('<div class="section-title">Generate IaC</div>', unsafe_allow_html=True)
        iac_type = st.selectbox("Output type", ["Terraform (HCL)", "Ansible Playbook", "Dockerfile", "Kubernetes Manifest"])
        description = st.text_area("Describe what you need", height=100, placeholder="e.g. An EKS cluster with 3 node groups, autoscaling, and spot instances for non-critical workloads")

        extra = {}
        if iac_type == "Terraform (HCL)":
            extra["environment"] = st.selectbox("Environment", ["production","staging","development"])
        elif iac_type == "Ansible Playbook":
            extra["target"] = st.text_input("Target hosts", value="all")
        elif iac_type == "Dockerfile":
            extra["language"] = st.selectbox("Runtime", ["python","node","go","java","rust"])
        elif iac_type == "Kubernetes Manifest":
            extra["manifest_type"] = st.selectbox("Manifest type", ["deployment","service","configmap","ingress","statefulset","hpa"])

        generate = st.button("⚙️ Generate", type="primary", use_container_width=True)

        # Examples
        st.markdown('<div class="section-title" style="margin-top:1rem">Quick examples</div>', unsafe_allow_html=True)
        examples_iac = {
            "Terraform (HCL)": "AWS Lambda function with API Gateway trigger, IAM role, and CloudWatch logging",
            "Ansible Playbook": "Install Docker, configure daemon, add users to docker group, start service",
            "Dockerfile": "FastAPI Python app with multi-stage build and health check",
            "Kubernetes Manifest": "Deployment with 3 replicas, HPA, resource limits, and readiness probe"
        }
        if st.button(f"Example: {examples_iac[iac_type][:60]}...", use_container_width=True):
            st.session_state["iac_example"] = examples_iac[iac_type]
            st.rerun()

    with col_r:
        st.markdown('<div class="section-title">Generated code</div>', unsafe_allow_html=True)

        example_desc = st.session_state.pop("iac_example", None)
        if example_desc:
            description = example_desc

        if generate and description.strip():
            with st.spinner(f"Generating {iac_type}..."):
                try:
                    if iac_type == "Terraform (HCL)":
                        code = generate_terraform(description, extra.get("environment","production"))
                    elif iac_type == "Ansible Playbook":
                        code = generate_ansible(description, extra.get("target","all"))
                    elif iac_type == "Dockerfile":
                        code = generate_dockerfile(description, extra.get("language","python"))
                    elif iac_type == "Kubernetes Manifest":
                        code = generate_kubernetes_manifest(description, extra.get("manifest_type","deployment"))
                    else:
                        code = ""
                    st.session_state.iac_result = {"type": iac_type, "code": code, "description": description}
                except Exception as e:
                    st.error(f"Generation error: {e}")

        if st.session_state.iac_result:
            r = st.session_state.iac_result
            st.markdown(f'<div style="font-size:.72rem;color:var(--color-text-tertiary);margin-bottom:8px">{r["type"]} — {r["description"][:60]}...</div>', unsafe_allow_html=True)
            st.code(r["code"], language="hcl" if "Terraform" in r["type"] else "yaml" if "Ansible" in r["type"] or "Kubernetes" in r["type"] else "dockerfile")
        elif generate and not description.strip():
            st.warning("Enter a description first")
        else:
            st.markdown("""
            <div class="empty-state">
              <div class="empty-icon">⚙️</div>
              <div class="empty-title">Describe what you need</div>
              <div class="empty-sub">Natural language → production-ready<br>Terraform, Ansible, Docker, or Kubernetes</div>
            </div>""", unsafe_allow_html=True)
