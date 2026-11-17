import { useState } from "react";
import ResumeUploader from "./components/ResumeUploader";
import "./App.css";

// Helper function to format salary cleanly
const formatSalary = (min, max, currency = 'USD', period = 'YEAR') => {
  if (!min && !max) return null;
  
  const formatter = new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: currency || 'USD',
    maximumFractionDigits: 0,
  });

  const formattedPeriod = period ? ` / ${period.toLowerCase()}` : '';

  if (min && max) {
    return `${formatter.format(min)} - ${formatter.format(max)}${formattedPeriod}`;
  } else if (min) {
    return `From ${formatter.format(min)}${formattedPeriod}`;
  } else {
    return `Up to ${formatter.format(max)}${formattedPeriod}`;
  }
};

function App() {

  // States
  const [matchedJobs, setMatchedJobs] = useState([]);
  const [uploadedFileName, setUploadedFileName] = useState("");
  
  // Event Handler
  const handleUploadSuccess = (data) => {
    setUploadedFileName(data.filename);
    
    const formattedMatches = data.matches.map((job, index) => ({
      id: job.job_id ?? job.id ?? index,
      title: job.job_title ?? job.title ?? "Untitled Role",
      company: job.employer_name ?? job.company ?? "Unknown Company",
      location: job.job_location ?? job.location ?? "Remote / Location not specified",
      score: job.match_score !== undefined ? job.match_score : (job.score ?? 85),
      publisher: job.job_publisher ?? null,
      salary: formatSalary(job.job_min_salary, job.job_max_salary, job.job_salary_currency, job.job_salary_period),
      apply_link: job.job_apply_link ?? job.apply_link ?? null
    }));

    setMatchedJobs(formattedMatches);
  };
  
  // actual app component display
  return (
    <div className="app-wrapper">
      {/* Top Navbar */}
      <header className="navbar">
        <div className="brand">
          <span className="brand-dot"></span>
          <span>Job Match</span>
        </div>
      </header>

      {/* Main Centered Hero + Uploader */}
      <main className="main-center">
        <div className="hero-text">
          <span className="pill-badge">Let's find Jobs!!!</span>
          <h1>Finding work shouldn't be hard</h1>
          <p>
            Upload your resume and make your job
            search easier.             
          </p>
        </div>

        {/* Centered Resume Upload Component */}
        <ResumeUploader onUploadSuccess={handleUploadSuccess} />

        {/* Results Section (Appears after clicking Find Matching Jobs) */}
        {matchedJobs.length > 0 && (
          <section className="results-section">
            <div className="results-header">
              <h2>Top Matches for {uploadedFileName}</h2>
              <span>{matchedJobs.length} roles found</span>
            </div>

            <div className="jobs-grid">
              {matchedJobs.map((job) => (
                <div key={job.id} className="job-card">
                  <div className="job-card-top">
                    <div>
                      <h3>{job.title}</h3>
                      <p className="company-line">
                        {job.company} · {job.location}
                      </p>
                      
                      {/* Publisher and Salary Sub-line */}
                      <div className="job-metadata" style={{ marginTop: "6px", display: "flex", gap: "8px", flexWrap: "wrap", fontSize: "0.85rem" }}>
                        {job.publisher && (
                          <span className="publisher-badge" style={{ background: "#e0f2fe", color: "#0369a1", padding: "2px 8px", borderRadius: "4px", fontWeight: 500 }}>
                            Via {job.publisher}
                          </span>
                        )}
                        {job.salary && (
                          <span className="salary-badge" style={{ background: "#dcfce7", color: "#166534", padding: "2px 8px", borderRadius: "4px", fontWeight: 600 }}>
                            💰 {job.salary}
                          </span>
                        )}
                      </div>
                    </div>
                    <div className="match-score">{job.score}% Match</div>
                  </div>

                  {/* Apply Link Button */}
                  {job.apply_link && (
                    <div className="job-card-footer" style={{ marginTop: "12px" }}>
                      <a 
                        href={job.apply_link} 
                        target="_blank" 
                        rel="noopener noreferrer" 
                        className="apply-link-btn"
                      >
                        -Click to Learn More or Apply-
                      </a>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
