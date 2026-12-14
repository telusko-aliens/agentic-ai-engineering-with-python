import { useEffect, useState } from "react";

import axios from "axios";

import {
  Headset,
  LayoutDashboard,
  MessageSquare,
  Ticket,
  ShieldCheck,
  Database,
  Send,
  Upload,
  Trash2,
  RefreshCw
} from "lucide-react";

import "./index.css";


const API = axios.create({

  baseURL:
    import.meta.env.VITE_API_URL ||
    "http://localhost:8000",

  timeout: 180000

});


function App() {

  // =====================================
  // APPLICATION STATE
  // =====================================

  const [page, setPage] = useState("support");

  const [customers, setCustomers] = useState([]);

  const [customerId, setCustomerId] = useState("");

  const [orders, setOrders] = useState([]);

  const [orderId, setOrderId] = useState("");

  const [question, setQuestion] = useState("");

  const [tickets, setTickets] = useState([]);

  const [approvals, setApprovals] = useState([]);

  const [documents, setDocuments] = useState([]);

  const [stats, setStats] = useState({});

  const [result, setResult] = useState(null);

  const [file, setFile] = useState(null);

  const [busy, setBusy] = useState(false);

  const [message, setMessage] = useState("");

  const [error, setError] = useState("");


  // =====================================
  // LOAD DASHBOARD DATA
  // =====================================

  async function refreshData() {

    const [t, a, d, s] = await Promise.all([

      API.get("/api/tickets"),

      API.get("/api/admin/approvals"),

      API.get("/api/knowledge/documents"),

      API.get("/api/dashboard/stats")

    ]);

    setTickets(t.data);

    setApprovals(a.data);

    setDocuments(d.data);

    setStats(s.data);

  }


  // =====================================
  // LOAD CUSTOMERS
  // =====================================

  useEffect(() => {

    async function initialize() {

      try {

        const response = await API.get(
          "/api/customers"
        );

        setCustomers(response.data);

        if (response.data.length > 0) {

          setCustomerId(
            String(response.data[0].id)
          );

        }

        await refreshData();

      } catch {

        setError("Unable to connect to backend.");

      }

    }

    initialize();

  }, []);


  // =====================================
  // LOAD CUSTOMER ORDERS
  // =====================================

  useEffect(() => {

    if (!customerId) return;

    let active = true;

    setOrders([]);

    setOrderId("");

    setResult(null);

    API.get(`/api/orders/${customerId}`)

      .then(response => {

        if (active) {
          setOrders(response.data);
        }

      })

      .catch(() => {

        if (active) {
          setError("Unable to load orders.");
        }

      });

    return () => {
      active = false;
    };

  }, [customerId]);


  // =====================================
  // COMMON ERROR HANDLING
  // =====================================

  function showError(err) {

    const detail =
      err.response?.data?.detail ||
      err.message ||
      "Something went wrong.";

    setError(

      typeof detail === "string"
        ? detail
        : JSON.stringify(detail)

    );

  }


  // =====================================
  // SUBMIT SUPPORT TICKET
  // =====================================

  async function submitTicket(event) {

    event.preventDefault();

    setBusy(true);

    setError("");

    setMessage("");

    setResult(null);

    try {

      const response = await API.post(

        "/api/tickets",

        {

          customer_id: Number(customerId),

          question,

          order_id: orderId
            ? Number(orderId)
            : null

        }

      );

      setResult(response.data);

      setQuestion("");

      await refreshData();

    } catch (err) {

      showError(err);

    } finally {

      setBusy(false);

    }

  }


  // =====================================
  // HUMAN APPROVAL
  // =====================================

  async function decideTicket(id, decision) {

    setBusy(true);

    setError("");

    setMessage("");

    try {

      const response = await API.post(

        `/api/admin/tickets/${id}/${decision}`

      );

      setMessage(
        `Ticket #${id}: ${response.data.status}`
      );

      await refreshData();

      if (result?.id === id) {

        const updated = await API.get(
          `/api/tickets/${id}`
        );

        setResult(updated.data);

      }

    } catch (err) {

      showError(err);

    } finally {

      setBusy(false);

    }

  }


  // =====================================
  // UPLOAD KNOWLEDGE DOCUMENT
  // =====================================

  async function uploadDocument() {

    if (!file) return;

    setBusy(true);

    setError("");

    setMessage("");

    try {

      const data = new FormData();

      data.append("file", file);

      const response = await API.post(

        "/api/knowledge/upload",

        data

      );

      setMessage(

        `${file.name}: ${response.data.status}`

      );

      setFile(null);

      await refreshData();

    } catch (err) {

      showError(err);

    } finally {

      setBusy(false);

    }

  }


  // =====================================
  // DELETE KNOWLEDGE DOCUMENT
  // =====================================

  async function deleteDocument(id) {

    if (!window.confirm("Delete this document?")) {
      return;
    }

    setBusy(true);

    setError("");

    setMessage("");

    try {

      await API.delete(
        `/api/knowledge/documents/${id}`
      );

      setMessage("Document deleted successfully.");

      await refreshData();

    } catch (err) {

      showError(err);

    } finally {

      setBusy(false);

    }

  }


  // =====================================
  // NAVIGATION MENU
  // =====================================

  const navigation = [

    {
      key: "dashboard",
      title: "Dashboard",
      icon: LayoutDashboard
    },

    {
      key: "support",
      title: "AI Support",
      icon: MessageSquare
    },

    {
      key: "tickets",
      title: "Tickets",
      icon: Ticket
    },

    {
      key: "approvals",
      title: "Admin Approvals",
      icon: ShieldCheck
    },

    {
      key: "knowledge",
      title: "Knowledge Base",
      icon: Database
    }

  ];


  // =====================================
  // USER INTERFACE
  // =====================================

  return (

    <div className="app">

      {/* SIDEBAR */}

      <aside className="sidebar">

        <div className="brand">

          <Headset size={32} />

          <div>

            <h2>TeluskoSupport</h2>

            <span>Agentic AI Platform</span>

          </div>

        </div>


        {navigation.map(item => {

          const Icon = item.icon;

          return (

            <button

              key={item.key}

              className={
                page === item.key
                  ? "nav active"
                  : "nav"
              }

              onClick={() => {

                setPage(item.key);

                setError("");

                setMessage("");

              }}

            >

              <Icon size={19} />

              {item.title}

            </button>

          );

        })}


        <div className="sidebar-footer">

          CrewAI • FastAPI • pgvector

          <br />

          Classroom Demo

        </div>

      </aside>


      {/* MAIN CONTENT */}

      <main className="main">

        <header className="header">

          <div>

            <h1>TeluskoSupport AI</h1>

            <p>Intelligent Customer Support Platform</p>

          </div>

          <button

            className="secondary"

            disabled={busy}

            onClick={() => refreshData().catch(showError)}

          >

            <RefreshCw size={16} />

            Refresh

          </button>

        </header>


        {error && (
          <div className="error">{error}</div>
        )}

        {message && (
          <div className="success">{message}</div>
        )}


        {/* DASHBOARD */}

        {page === "dashboard" && (

          <>

            <h2>Overview</h2>

            <div className="stats">

              {[
                ["Total Tickets", stats.total],
                ["Pending Approval", stats.pending],
                ["Responses Sent", stats.responses],
                ["Refunds Simulated", stats.refunded]
              ].map(([label, value]) => (

                <div className="stat" key={label}>

                  <span>{label}</span>

                  <strong>{value || 0}</strong>

                </div>

              ))}

            </div>

          </>

        )}


        {/* CUSTOMER SUPPORT */}

        {page === "support" && (

          <>

            <h2>AI Support Assistant</h2>

            <p>
              Submit your request to our AI support crews.
            </p>

            <form className="panel" onSubmit={submitTicket}>

              <label>Customer</label>

              <select

                value={customerId}

                disabled={busy}

                onChange={e => setCustomerId(e.target.value)}

              >

                {customers.map(customer => (

                  <option
                    key={customer.id}
                    value={customer.id}
                  >

                    {customer.name}

                  </option>

                ))}

              </select>


              <label>Order (optional)</label>

              <select

                value={orderId}

                disabled={busy}

                onChange={e => setOrderId(e.target.value)}

              >

                <option value="">Select an order</option>

                {orders.map(order => (

                  <option key={order.id} value={order.id}>

                    {order.order_number} —

                    {order.course_name} —

                    ₹{order.amount}

                  </option>

                ))}

              </select>


              <label>Describe your issue</label>

              <textarea

                rows={5}

                required

                minLength={3}

                maxLength={4000}

                value={question}

                onChange={e => setQuestion(e.target.value)}

                placeholder="How can we help you today?"

              />


              <button

                className="primary"

                type="submit"

                disabled={busy || !customerId}

              >

                <Send size={18} />

                {busy
                  ? "AI agents are processing..."
                  : "Submit Request"}

              </button>

            </form>


            {result && (

              <div className="panel result">

                <h3>AI Response — Ticket #{result.id}</h3>

                <div className="tags">

                  <span className="badge">

                    {result.category}

                  </span>

                  <span className="badge">

                    {result.status}

                  </span>

                </div>

                <div className="response">

                  {result.response}

                </div>

                {result.refund_amount > 0 && (

                  <h3>

                    Proposed refund: ₹{result.refund_amount}

                  </h3>

                )}

              </div>

            )}

          </>

        )}


        {/* TICKET MANAGEMENT */}

        {page === "tickets" && (

          <>

            <h2>Support Tickets</h2>

            {tickets.length === 0 && (

              <div className="panel">No tickets yet.</div>

            )}

            {tickets.map(ticket => (

              <div className="panel" key={ticket.id}>

                <div className="ticket-header">

                  <h3>Ticket #{ticket.id}</h3>

                  <span className="badge">

                    {ticket.status}

                  </span>

                </div>

                <p>

                  <b>Category:</b> {ticket.category || "Pending"}

                </p>

                <p>

                  <b>Question:</b> {ticket.question}

                </p>

                <div className="response">

                  {ticket.response}

                </div>

              </div>

            ))}

          </>

        )}


        {/* HUMAN-IN-THE-LOOP */}

        {page === "approvals" && (

          <>

            <h2>Human Approval Dashboard</h2>

            <p>Review AI-generated refund recommendations.</p>

            {approvals.length === 0 && (

              <div className="panel">

                No pending approval requests.

              </div>

            )}

            {approvals.map(ticket => (

              <div className="panel" key={ticket.id}>

                <div className="ticket-header">

                  <h3>Refund Request #{ticket.id}</h3>

                  <span className="badge">Pending Approval</span>

                </div>

                <p>{ticket.question}</p>

                <div className="response">

                  {ticket.response}

                </div>

                <h2>₹{ticket.refund_amount}</h2>

                <div className="actions">

                  <button

                    className="approve"

                    disabled={busy}

                    onClick={() => decideTicket(ticket.id, "approve")}

                  >

                    Approve

                  </button>

                  <button

                    className="reject"

                    disabled={busy}

                    onClick={() => decideTicket(ticket.id, "reject")}

                  >

                    Reject

                  </button>

                </div>

              </div>

            ))}

          </>

        )}


        {/* KNOWLEDGE BASE */}

        {page === "knowledge" && (

          <>

            <h2>Knowledge Base</h2>

            <div className="panel">

              <h3>Upload Knowledge Document</h3>

              <p>Supported formats: PDF, TXT, MD, CSV.</p>

              <input

                type="file"

                accept=".pdf,.txt,.md,.csv"

                onChange={e => setFile(e.target.files[0])}

              />

              <button

                className="primary"

                disabled={!file || busy}

                onClick={uploadDocument}

              >

                <Upload size={18} />

                {busy
                  ? "Processing..."
                  : "Upload and Index"}

              </button>

            </div>


            <div className="panel">

              <h3>Indexed Documents</h3>

              {documents.map(document => (

                <div

                  className="document-row"

                  key={document.id}

                >

                  <Database size={18} />

                  <span>{document.filename}</span>

                  <button

                    className="icon-button"

                    disabled={busy}

                    onClick={() => deleteDocument(document.id)}

                    aria-label={`Delete ${document.filename}`}

                  >

                    <Trash2 size={18} />

                  </button>

                </div>

              ))}

            </div>

          </>

        )}

      </main>

    </div>

  );

}

export default App;