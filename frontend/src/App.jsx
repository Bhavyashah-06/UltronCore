import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Activity, ArrowDownLeft, ArrowUpRight, Bot, Check, ChevronDown, CircleHelp,
  Command, Cpu, Database, FileClock, Gauge, Github, History, LayoutDashboard,
  LoaderCircle, MessageSquare, Plus, RefreshCw, Search, Send, Settings2,
  Shield, ShieldAlert, ShieldCheck, Sparkles, Terminal, Trash2, X, Zap
} from "lucide-react";

async function request(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options.headers || {}) }
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
  return data;
}
const dateLabel = value => value ? new Date(value).toLocaleString([], { dateStyle: "medium", timeStyle: "short" }) : "—";
const shortId = value => value ? value.slice(0, 8).toUpperCase() : "NEW SESSION";

export default function App() {
  const [page, setPage] = useState("overview");
  const [health, setHealth] = useState("checking");
  const [provider, setProvider] = useState("auto");
  const [conversations, setConversations] = useState([]);
  const [activeId, setActiveId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [approvals, setApprovals] = useState([]);
  const [draft, setDraft] = useState("");
  const [search, setSearch] = useState("");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [approvalOpen, setApprovalOpen] = useState(false);
  const [actionName, setActionName] = useState("");
  const [actionDescription, setActionDescription] = useState("");

  const refresh = useCallback(async () => {
    try {
      const [status, history, requests] = await Promise.all([
        request("/api/health"), request("/api/conversations"), request("/api/approvals")
      ]);
      setHealth(status.status === "ok" ? "online" : "degraded");
      setConversations(history);
      setApprovals(requests);
      setNotice("");
    } catch (error) {
      setHealth("offline");
      setNotice(error.message + " · Start or connect the ULTRON API to enable live features.");
    }
  }, []);

  useEffect(() => { refresh(); }, [refresh]);
  useEffect(() => {
    if (!activeId) { setMessages([]); return; }
    let cancelled = false;
    request("/api/conversations/" + encodeURIComponent(activeId))
      .then(data => { if (!cancelled) setMessages(data); })
      .catch(error => { if (!cancelled) setNotice(error.message); });
    return () => { cancelled = true; };
  }, [activeId]);

  const pending = useMemo(() => approvals.filter(item => item.status === "pending"), [approvals]);
  const filteredConversations = useMemo(() => conversations.filter(item =>
    (item.conversation_id || "").toLowerCase().includes(search.toLowerCase())
  ), [conversations, search]);

  async function sendMessage(event) {
    event?.preventDefault();
    const content = draft.trim();
    if (!content || busy) return;
    setBusy(true);
    setDraft("");
    const temporaryId = "pending-" + Date.now();
    const temporaryUserId = temporaryId + "-user";
    setMessages(current => [...current, { role: "user", content, id: temporaryUserId }, { role: "assistant", content: "Thinking…", id: temporaryId }]);
    try {
      const result = await request("/api/chat", {
        method: "POST",
        body: JSON.stringify({ message: content, conversation_id: activeId, provider })
      });
      setActiveId(result.conversation_id);
      setMessages(current => [...current.filter(item => item.id !== temporaryId && item.id !== temporaryUserId), { role: "assistant", content: result.reply }]);
      await refresh();
    } catch (error) {
      setMessages(current => current.filter(item => item.id !== temporaryId && item.id !== temporaryUserId));
      setDraft(content);
      setNotice(error.message);
    } finally { setBusy(false); }
  }

  async function submitApproval(event) {
    event.preventDefault();
    try {
      await request("/api/approvals", {
        method: "POST",
        body: JSON.stringify({ action: actionName.trim(), description: actionDescription.trim() })
      });
      setActionName(""); setActionDescription(""); setApprovalOpen(false);
      await refresh();
    } catch (error) { setNotice(error.message); }
  }

  async function decide(id, decision) {
    try {
      await request("/api/approvals/" + encodeURIComponent(id) + "/decision", {
        method: "POST", body: JSON.stringify({ decision })
      });
      await refresh();
    } catch (error) { setNotice(error.message); }
  }

  const navigation = [
    { id: "overview", label: "Overview", icon: LayoutDashboard, group: "COMMAND" },
    { id: "chat", label: "AI Workspace", icon: MessageSquare, group: "COMMAND" },
    { id: "memory", label: "Memory & History", icon: Database, group: "MANAGEMENT" },
    { id: "approvals", label: "Approval Center", icon: ShieldCheck, group: "MANAGEMENT", count: pending.length }
  ];
  const pageTitle = navigation.find(item => item.id === page)?.label || "Overview";

  return <div className="shell">
    <aside className="sidebar">
      <a className="brand" href="#" onClick={event => { event.preventDefault(); setPage("overview"); }}>
        <span className="brand-mark"><Command size={22}/></span>
        <span><strong>ULTRON</strong><small>INTELLIGENCE SYSTEM</small></span>
      </a>
      <div className="side-label">NAVIGATION</div>
      {["COMMAND", "MANAGEMENT"].map(group => <div className="nav-group" key={group}>
        <div className="group-label">{group}</div>
        {navigation.filter(item => item.group === group).map(item => {
          const Icon = item.icon;
          return <button key={item.id} className={"nav-item " + (page === item.id ? "selected" : "")} onClick={() => setPage(item.id)}>
            <Icon size={17}/><span>{item.label}</span>{item.count > 0 && <em>{item.count}</em>}
          </button>;
        })}
      </div>)}
      <div className="sidebar-spacer"/>
      <div className="side-system">
        <div className="system-top"><span className={"status-light " + health}/><span>CORE SYSTEM</span><b>{health.toUpperCase()}</b></div>
        <div className="system-meter"><i style={{ width: health === "online" ? "100%" : "18%" }}/></div>
        <small>{health === "online" ? "API connection established" : health === "checking" ? "Checking API connection…" : "Waiting for API connection"}</small>
      </div>
      <a className="github-link" href="https://github.com/Bhavyashah-06/UltronCore" target="_blank" rel="noreferrer"><Github size={15}/> Repository <ArrowUpRight size={13}/></a>
    </aside>

    <main className="main-area">
      <header className="topbar">
        <div className="breadcrumb"><span>ULTRON</span><i>/</i><b>{pageTitle}</b></div>
        <div className="top-actions"><span className="secure-label"><ShieldCheck size={14}/> HUMAN CONTROL ENABLED</span><button className="icon-button" title="Refresh system status" onClick={refresh}><RefreshCw size={16}/></button><div className="avatar">B</div></div>
      </header>

      {notice && <div className="notice"><CircleHelp size={16}/><span>{notice}</span><button onClick={() => setNotice("")}><X size={15}/></button></div>}

      {page === "overview" && <section className="page-content">
        <div className="hero-panel">
          <div className="hero-copy">
            <div className="eyebrow"><span className="eyebrow-dot"/> PERSONAL AI · COMMAND INTERFACE</div>
            <h1>Your ideas.<br/><span>One intelligence.</span></h1>
            <p>A unified workspace to think, plan, research and move forward — with you in control of every consequential action.</p>
            <div className="hero-actions"><button className="button-primary" onClick={() => { setActiveId(null); setPage("chat"); }}><MessageSquare size={16}/> Start a conversation <ArrowUpRight size={14}/></button><button className="button-ghost" onClick={() => setPage("approvals")}><ShieldCheck size={16}/> Review approvals</button></div>
          </div>
          <div className="hero-visual" aria-hidden="true"><div className="orbit orbit-one"/><div className="orbit orbit-two"/><div className="orbit orbit-three"/><div className="core-glow"/><div className="core-symbol"><Command size={42}/></div><span className="orbit-node node-a"/><span className="orbit-node node-b"/><span className="orbit-node node-c"/><div className="visual-caption">ULTRON CORE <small>HYBRID AI ARCHITECTURE</small></div></div>
          <div className="hero-foot"><span><span className="status-light online"/> SYSTEM READY FOR DEVELOPMENT</span><span>BUILD 0.2 · MVP FOUNDATION</span></div>
        </div>

        <div className="section-heading"><div><div className="eyebrow">LIVE TELEMETRY</div><h2>System overview</h2><p>Current activity from your ULTRON backend.</p></div><button className="button-ghost small" onClick={refresh}><RefreshCw size={14}/> Refresh data</button></div>
        <div className="metric-grid">
          <Metric icon={Activity} label="API CONNECTION" value={health === "online" ? "Online" : health === "checking" ? "Checking" : "Offline"} hint="FastAPI service" tone={health === "online" ? "green" : "amber"}/>
          <Metric icon={MessageSquare} label="CONVERSATIONS" value={conversations.length} hint="Saved in SQLite"/>
          <Metric icon={ShieldCheck} label="PENDING APPROVALS" value={pending.length} hint="Awaiting your decision" tone={pending.length ? "amber" : "green"}/>
          <Metric icon={Cpu} label="AI ROUTING" value={provider === "auto" ? "Hybrid" : provider === "cloud" ? "Cloud" : "Local"} hint="Session preference"/>
        </div>
        <div className="overview-grid">
          <div className="surface recent-panel"><div className="surface-heading"><div><h3>Recent conversations</h3><p>Your latest saved sessions.</p></div><button className="text-action" onClick={() => setPage("memory")}>View history <ArrowUpRight size={14}/></button></div>
            {conversations.slice(0, 5).map(item => <button className="recent-row" key={item.conversation_id} onClick={() => { setActiveId(item.conversation_id); setPage("chat"); }}><span className="recent-icon"><MessageSquare size={16}/></span><span className="recent-info"><b>Session {shortId(item.conversation_id)}</b><small>{item.message_count} messages · {dateLabel(item.updated_at)}</small></span><ArrowUpRight size={15}/></button>)}
            {!conversations.length && <EmptyState icon={History} title="No conversations yet" text="Your conversations will appear here once you start chatting." action="Open AI workspace" onClick={() => setPage("chat")}/>}
          </div>
          <div className="surface safety-panel"><div className="surface-heading"><div><h3>Control is yours</h3><p>Human-in-the-loop by design.</p></div><span className="safety-icon"><ShieldCheck size={19}/></span></div><div className="safety-callout"><div className="safety-check"><Check size={16}/></div><div><b>Explicit approval boundary</b><p>ULTRON records your decision before any future execution layer. This MVP does not perform external actions.</p></div></div><div className="safety-meta"><span>APPROVAL MODE</span><b>Manual confirmation</b></div><button className="text-action" onClick={() => setPage("approvals")}>Open approval center <ArrowUpRight size={14}/></button></div>
        </div>
      </section>}

      {page === "chat" && <section className="page-content">
        <div className="workspace-heading"><div><div className="eyebrow">CONVERSATIONAL INTELLIGENCE</div><h1>AI Workspace</h1><p>Bring a question, a plan or a complex problem. Let's work through it.</p></div><button className="button-ghost" onClick={() => { setActiveId(null); setMessages([]); }}><Plus size={16}/> New conversation</button></div>
        <div className="workspace-layout">
          <div className="chat-panel">
            <div className="chat-toolbar"><div className="assistant-identity"><span className="assistant-avatar"><Bot size={19}/></span><span><b>ULTRON Assistant</b><small><span className={"status-light " + health}/>{health === "online" ? "Backend connected" : "Backend " + health}</small></span></div><label className="provider-select"><span>MODEL ROUTE</span><select value={provider} onChange={event => setProvider(event.target.value)}><option value="auto">Hybrid auto</option><option value="cloud">Cloud only</option><option value="local">Local only</option></select><ChevronDown size={13}/></label></div>
            <div className="message-stream">
              {!messages.length ? <div className="chat-welcome"><div className="welcome-orb"><Sparkles size={24}/></div><div className="eyebrow">READY WHEN YOU ARE</div><h2>What are we solving today?</h2><p>Explore an idea, understand a concept or turn a goal into a plan.</p><div className="prompt-grid">{["Help me plan my week","Explain a CSE concept simply","Brainstorm an AI project","Review my next career steps"].map(prompt => <button key={prompt} onClick={() => setDraft(prompt)}>{prompt}<ArrowUpRight size={14}/></button>)}</div></div> :
                messages.map((message, index) => <div className={"message-row " + message.role} key={message.id || index}><div className="message-avatar">{message.role === "assistant" ? <Bot size={15}/> : "B"}</div><div className="message-body"><div className="message-meta">{message.role === "assistant" ? "ULTRON" : "YOU"} <span>{message.created_at ? dateLabel(message.created_at) : "JUST NOW"}</span></div><div className="message-bubble">{message.content}</div></div></div>)}
              {busy && <div className="thinking-label"><LoaderCircle size={14}/> ULTRON IS THINKING</div>}
            </div>
            <form className="composer" onSubmit={sendMessage}><textarea value={draft} onChange={event => setDraft(event.target.value)} rows={2} placeholder="Message ULTRON… (Enter to send, Shift + Enter for a new line)" onKeyDown={event => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); sendMessage(event); } }}/><div className="composer-bottom"><span><Shield size={12}/> Review important information. AI can make mistakes.</span><button className="send-button" disabled={!draft.trim() || busy || health !== "online"} title="Send message">{busy ? <LoaderCircle size={17} className="spin"/> : <Send size={16}/>}</button></div></form>
          </div>
          <aside className="workspace-aside"><div className="surface context-card"><div className="aside-title"><Settings2 size={16}/> SESSION CONFIGURATION</div><div className="context-item"><span>Routing strategy</span><b>{provider === "auto" ? "Hybrid auto" : provider === "cloud" ? "Cloud provider" : "Local provider"}</b></div><div className="context-item"><span>Conversation storage</span><b>SQLite</b></div><div className="context-item"><span>Current session</span><b>{shortId(activeId)}</b></div><div className="context-item"><span>API status</span><b className={health === "online" ? "text-green" : "text-amber"}>{health}</b></div></div><div className="surface context-card"><div className="aside-title"><ShieldCheck size={16}/> SAFETY GUARDRAILS</div><p className="aside-copy">This workspace can converse and use saved chat history. External tools and action execution are not connected yet.</p><div className="guardrail"><Check size={14}/> No automatic external actions</div><div className="guardrail"><Check size={14}/> Explicit approval ledger</div></div><div className="workspace-tip"><Sparkles size={16}/><span><b>Build in progress</b><small>More intelligence and tools will be added in future milestones.</small></span></div></aside>
        </div>
      </section>}

      {page === "memory" && <section className="page-content">
        <div className="workspace-heading"><div><div className="eyebrow">PERSISTENT CONTEXT</div><h1>Memory & History</h1><p>Browse conversations currently saved by the ULTRON backend.</p></div><div className="history-count">{conversations.length} <span>SESSIONS</span></div></div>
        <div className="surface history-panel"><div className="history-toolbar"><div className="search-field"><Search size={16}/><input value={search} onChange={event => setSearch(event.target.value)} placeholder="Search by conversation ID…"/></div><button className="button-ghost small" onClick={refresh}><RefreshCw size={14}/> Refresh</button></div>
          {filteredConversations.map(item => <div className="history-row" key={item.conversation_id}><span className="history-icon"><FileClock size={18}/></span><div className="history-info"><b>Session {shortId(item.conversation_id)}</b><small>{item.conversation_id}</small></div><div className="history-stat"><b>{item.message_count}</b><small>MESSAGES</small></div><div className="history-date">{dateLabel(item.updated_at)}</div><button className="icon-button" title="Open conversation" onClick={() => { setActiveId(item.conversation_id); setPage("chat"); }}><ArrowUpRight size={16}/></button></div>)}
          {!filteredConversations.length && <EmptyState icon={Database} title={search ? "No matching sessions" : "Your memory is waiting"} text={search ? "Try a different conversation ID." : "Start a conversation and it will be saved here automatically."} action={!search ? "Start chatting" : null} onClick={() => setPage("chat")}/>}
        </div>
        <div className="info-note"><Shield size={16}/><span><b>Current memory scope:</b> Conversation messages are stored in SQLite. A cross-session personal profile, editable preferences and long-term semantic memory are not implemented yet.</span></div>
      </section>}

      {page === "approvals" && <section className="page-content">
        <div className="workspace-heading"><div><div className="eyebrow">HUMAN-IN-THE-LOOP CONTROL</div><h1>Approval Center</h1><p>Review proposed actions and record one-time decisions.</p></div><button className="button-primary" onClick={() => setApprovalOpen(true)}><Plus size={16}/> New approval request</button></div>
        <div className="approval-banner"><span><ShieldAlert size={21}/></span><div><b>Approval is not execution</b><p>Recording approval only updates the ledger. It does not send messages, submit applications, run commands or perform external operations.</p></div></div>
        <div className="approval-summary"><div className="surface"><small>TOTAL REQUESTS</small><b>{approvals.length}</b></div><div className="surface"><small>AWAITING REVIEW</small><b>{pending.length}</b></div><div className="surface"><small>APPROVED</small><b>{approvals.filter(item => item.status === "approved").length}</b></div><div className="surface"><small>REJECTED</small><b>{approvals.filter(item => item.status === "rejected").length}</b></div></div>
        <div className="approval-list">{approvals.map(item => <article className="surface approval-card" key={item.id}><div className="approval-card-top"><div className="approval-symbol"><ShieldCheck size={17}/></div><span className={"approval-status " + item.status}>{item.status}</span></div><h3>{item.action}</h3><p>{item.description}</p><div className="approval-card-foot"><span>CREATED {dateLabel(item.created_at)}</span>{item.decided_at && <span>DECIDED {dateLabel(item.decided_at)}</span>}</div>{item.status === "pending" && <div className="approval-actions"><button className="reject-button" onClick={() => decide(item.id, "rejected")}><X size={14}/> Reject request</button><button className="approve-button" onClick={() => decide(item.id, "approved")}><Check size={14}/> Record approval</button></div>}</article>)}
          {!approvals.length && <div className="surface"><EmptyState icon={ShieldCheck} title="No approval requests" text="Create a request to see how the human approval ledger works." action="Create approval request" onClick={() => setApprovalOpen(true)}/></div>}
        </div>
      </section>}

      <footer className="footer"><span>ULTRON CORE <i>·</i> MVP 0.2</span><span>BUILT FOR CLARITY. DESIGNED FOR CONTROL.</span><span><span className={"status-light " + health}/> {health.toUpperCase()}</span></footer>
    </main>

    {approvalOpen && <div className="modal-backdrop" onMouseDown={event => { if (event.target === event.currentTarget) setApprovalOpen(false); }}><form className="approval-modal" onSubmit={submitApproval}><div className="modal-heading"><span className="safety-icon"><ShieldCheck size={20}/></span><button type="button" className="icon-button" onClick={() => setApprovalOpen(false)}><X size={17}/></button></div><div className="eyebrow">HUMAN CONTROL</div><h2>Create approval request</h2><p>Describe the exact action that may need your review. This only creates a ledger entry.</p><label>Action identifier<input required maxLength={120} value={actionName} onChange={event => setActionName(event.target.value)} placeholder="e.g. send_email"/></label><label>Action description<textarea required maxLength={2000} rows={4} value={actionDescription} onChange={event => setActionDescription(event.target.value)} placeholder="Describe exactly what is being proposed…"/></label><div className="modal-warning"><Shield size={15}/> Creating or approving this request will not execute it.</div><div className="modal-actions"><button type="button" className="button-ghost" onClick={() => setApprovalOpen(false)}>Cancel</button><button className="button-primary" type="submit"><Plus size={15}/> Create request</button></div></form></div>}
  </div>;
}

function Metric({ icon: Icon, label, value, hint, tone }) {
  return <div className="metric-card"><div className={"metric-icon " + (tone || "")}><Icon size={18}/></div><small>{label}</small><b>{value}</b><span>{hint}</span></div>;
}
function EmptyState({ icon: Icon, title, text, action, onClick }) {
  return <div className="empty-state"><span><Icon size={22}/></span><b>{title}</b><p>{text}</p>{action && <button className="text-action" onClick={onClick}>{action} <ArrowUpRight size={14}/></button>}</div>;
}
