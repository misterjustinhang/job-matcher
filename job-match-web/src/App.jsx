import { useState } from "react";
import ResumeUploader from "./components/ResumeUploader";
import "./App.css";

function App() {
  // States
  const [matchedJobs, setMatchedJobs] = useState([]);
  const [uploadedFileName, setUploadedFileName] = useState("");
  // Event Handler
  const handleUploadSuccess = (data) => {
    setUploadedFileName(data.filename);
    
    // Map backend database fields to what the UI cards expect
    const formattedMatches = data.matches.map((job, index) => ({
      id: job.id || index,
      title: job.title || "Untitled Role",
      company: job.company || "Unknown Company",
      location: job.location || "Remote / Location not specified",
      score: job.score || 85,
      apply_link: job.apply_link || null
    }));

    setMatchedJobs(formattedMatches);
  };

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