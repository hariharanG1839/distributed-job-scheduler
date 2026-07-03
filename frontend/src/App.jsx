import { useEffect, useState } from "react";

const API_BASE = "http://localhost:8000";

function App() {
  const [jobs, setJobs] = useState([]);
  const [jobName, setJobName] = useState("");
  const [task, setTask] = useState("");

  const [loadingJobs, setLoadingJobs] = useState(false);
  const [creatingJob, setCreatingJob] = useState(false);

  const [fetchError, setFetchError] = useState("");
  const [createError, setCreateError] = useState("");
  const [successMessage, setSuccessMessage] = useState("");

  const [lastUpdated, setLastUpdated] = useState(null);

  const fetchJobs = async () => {
    try {
      setLoadingJobs(true);
      setFetchError("");

      const res = await fetch(`${API_BASE}/jobs/`);
      if (!res.ok) {
        throw new Error("Failed to fetch jobs");
      }

      const data = await res.json();
      setJobs(data);
      setLastUpdated(new Date());
    } catch (err) {
      console.error(err);
      setFetchError("Could not fetch jobs");
    } finally {
      setLoadingJobs(false);
    }
  };

  const createJob = async (e) => {
    e.preventDefault();
    setCreateError("");
    setSuccessMessage("");

    if (!jobName.trim()) {
      setCreateError("Job name is required");
      return;
    }

    try {
      setCreatingJob(true);

      const res = await fetch(`${API_BASE}/jobs/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          name: jobName.trim(),
          payload: {
            task: task.trim() || "No task provided",
          },
        }),
      });

      if (!res.ok) {
        throw new Error("Failed to create job");
      }

      await res.json();

      setJobName("");
      setTask("");
      setSuccessMessage("Job created successfully");

      await fetchJobs();
    } catch (err) {
      console.error(err);
      setCreateError("Could not create job");
    } finally {
      setCreatingJob(false);
    }
  };

  useEffect(() => {
    fetchJobs();

    const interval = setInterval(() => {
      fetchJobs();
    }, 3000);

    return () => clearInterval(interval);
  }, []);

  const getStatusBadgeStyle = (status) => {
    const normalized = (status || "").toLowerCase();

    if (normalized === "pending") {
      return {
        backgroundColor: "#f59e0b",
        color: "#111827",
      };
    }

    if (normalized === "running") {
      return {
        backgroundColor: "#2563eb",
        color: "#ffffff",
      };
    }

    if (normalized === "completed") {
      return {
        backgroundColor: "#16a34a",
        color: "#ffffff",
      };
    }

    if (normalized === "failed") {
      return {
        backgroundColor: "#dc2626",
        color: "#ffffff",
      };
    }

    return {
      backgroundColor: "#6b7280",
      color: "#ffffff",
    };
  };

  return (
    <div style={pageStyle}>
      <h1 style={titleStyle}>Distributed Job Scheduler Dashboard</h1>

      <div style={cardStyle}>
        <h2 style={sectionTitleStyle}>Create Job</h2>

        <form onSubmit={createJob}>
          <div style={{ marginBottom: "1rem" }}>
            <label style={labelStyle}>Job Name</label>
            <input
              type="text"
              value={jobName}
              onChange={(e) => setJobName(e.target.value)}
              placeholder="Enter job name"
              style={inputStyle}
            />
          </div>

          <div style={{ marginBottom: "1rem" }}>
            <label style={labelStyle}>Task</label>
            <input
              type="text"
              value={task}
              onChange={(e) => setTask(e.target.value)}
              placeholder="Enter task payload"
              style={inputStyle}
            />
          </div>

          <button
            type="submit"
            disabled={creatingJob}
            style={{
              ...primaryButtonStyle,
              opacity: creatingJob ? 0.7 : 1,
              cursor: creatingJob ? "not-allowed" : "pointer",
            }}
          >
            {creatingJob ? "Creating..." : "Create Job"}
          </button>
        </form>

        {createError && <p style={errorTextStyle}>{createError}</p>}
        {successMessage && <p style={successTextStyle}>{successMessage}</p>}
      </div>

      <div style={jobsHeaderStyle}>
        <div>
          <h2 style={{ marginBottom: "0.25rem" }}>Jobs</h2>
          <p style={metaTextStyle}>
            {lastUpdated
              ? `Last updated: ${lastUpdated.toLocaleTimeString()}`
              : "Waiting for first refresh..."}
          </p>
        </div>

        <button
          onClick={fetchJobs}
          disabled={loadingJobs}
          style={{
            ...secondaryButtonStyle,
            opacity: loadingJobs ? 0.7 : 1,
            cursor: loadingJobs ? "not-allowed" : "pointer",
          }}
        >
          {loadingJobs ? "Refreshing..." : "Refresh"}
        </button>
      </div>

      {fetchError && <p style={errorTextStyle}>{fetchError}</p>}

      <div style={{ overflowX: "auto" }}>
        <table style={tableStyle}>
          <thead>
            <tr style={{ backgroundColor: "#f3f4f6", color: "#111827" }}>
              <th style={thStyle}>ID</th>
              <th style={thStyle}>Name</th>
              <th style={thStyle}>Status</th>
              <th style={thStyle}>Task</th>
              <th style={thStyle}>Result</th>
              <th style={thStyle}>Created At</th>
            </tr>
          </thead>

          <tbody>
            {loadingJobs && jobs.length === 0 ? (
              <tr>
                <td colSpan="6" style={emptyStateStyle}>
                  Loading jobs...
                </td>
              </tr>
            ) : jobs.length === 0 ? (
              <tr>
                <td colSpan="6" style={emptyStateStyle}>
                  No jobs found
                </td>
              </tr>
            ) : (
              jobs.map((job) => (
                <tr key={job.id}>
                  <td style={tdStyle}>{job.id}</td>
                  <td style={tdStyle}>{job.name}</td>

                  <td style={tdStyle}>
                    <span
                      style={{
                        ...statusBadgeBaseStyle,
                        ...getStatusBadgeStyle(job.status),
                      }}
                    >
                      {job.status}
                    </span>
                  </td>

                  <td style={tdStyle}>{job.payload?.task || "-"}</td>

                  <td style={tdStyle}>
                    {job.result?.message || job.error_message || "-"}
                  </td>

                  <td style={tdStyle}>
                    {job.created_at
                      ? new Date(job.created_at).toLocaleString()
                      : "-"}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

const pageStyle = {
  padding: "2rem",
  fontFamily: "Arial, sans-serif",
  maxWidth: "1100px",
  margin: "0 auto",
  color: "#f9fafb",
};

const titleStyle = {
  fontSize: "3rem",
  marginBottom: "2rem",
};

const cardStyle = {
  marginTop: "2rem",
  marginBottom: "2rem",
  padding: "1.5rem",
  border: "1px solid #4b5563",
  borderRadius: "10px",
  backgroundColor: "#18181b",
};

const sectionTitleStyle = {
  marginBottom: "1rem",
  textAlign: "center",
};

const labelStyle = {
  display: "block",
  marginBottom: "0.5rem",
  fontSize: "1.05rem",
};

const inputStyle = {
  width: "100%",
  padding: "0.85rem",
  borderRadius: "6px",
  border: "1px solid #6b7280",
  backgroundColor: "#3f3f46",
  color: "#ffffff",
  fontSize: "1rem",
  boxSizing: "border-box",
};

const primaryButtonStyle = {
  padding: "0.75rem 1.5rem",
  backgroundColor: "#2563eb",
  color: "white",
  border: "none",
  borderRadius: "6px",
  cursor: "pointer",
  fontSize: "1rem",
};

const secondaryButtonStyle = {
  padding: "0.65rem 1rem",
  borderRadius: "6px",
  border: "1px solid #9ca3af",
  backgroundColor: "#52525b",
  color: "#ffffff",
  fontSize: "0.95rem",
};

const jobsHeaderStyle = {
  display: "flex",
  justifyContent: "space-between",
  alignItems: "center",
  marginBottom: "1rem",
};

const metaTextStyle = {
  margin: 0,
  color: "#9ca3af",
  fontSize: "0.95rem",
};

const errorTextStyle = {
  color: "#f87171",
  marginTop: "1rem",
  fontWeight: 500,
};

const successTextStyle = {
  color: "#4ade80",
  marginTop: "1rem",
  fontWeight: 500,
};

const tableStyle = {
  width: "100%",
  borderCollapse: "collapse",
  border: "1px solid #4b5563",
  backgroundColor: "#18181b",
};

const thStyle = {
  padding: "0.9rem",
  border: "1px solid #4b5563",
  textAlign: "left",
};

const tdStyle = {
  padding: "0.9rem",
  border: "1px solid #4b5563",
  verticalAlign: "top",
};

const emptyStateStyle = {
  padding: "1.25rem",
  textAlign: "center",
  border: "1px solid #4b5563",
};

const statusBadgeBaseStyle = {
  display: "inline-block",
  padding: "0.35rem 0.7rem",
  borderRadius: "999px",
  fontSize: "0.9rem",
  fontWeight: 600,
  textTransform: "capitalize",
};

export default App;