import { useState } from "react";
import ResumeUploader from "./components/ResumeUploader";
import "./App.css";

const SAMPLE_MATCHES = [
  {
    id: 1,
    title: "Full-Stack Software Engineer",
    company: "CloudScale Systems",
    location: "Remote · Full-time",
    score: 94,
    skills: ["React", "Python", "FastAPI", "TypeScript"],
  },
  {
    id: 2,
    title: "Frontend Developer (React / Vite)",
    company: "PixelForge Studio",
    location: "Hybrid · Chicago, IL",
    score: 88,
    skills: ["React", "JavaScript", "CSS3", "REST APIs"],
  },
  {
    id: 3,
    title: "Backend Python Developer",
    company: "DataPulse AI",
    location: "Remote · Full-time",
    score: 82,
    skills: ["Python", "FastAPI", "PostgreSQL", "Docker"],
  },
];

function App() {
  const [matchedJobs, setMatchedJobs] = useState([]);
  const [uploadedFileName, setUploadedFileName] = useState("");

  const handleUploadSuccess = (file) => {
    setUploadedFileName(file.name);
    // Replace SAMPLE_MATCHES with the response data from your FastAPI backend
    setMatchedJobs(SAMPLE_MATCHES);
  };

  return (
    <div className="app-wrapper">
      {/* Top Navbar */}
      <header className="navbar">
        <div className="brand">
          <span className="brand-dot"></span>
          <span>Job Match</span>
        </div>
        <div className="nav-tag"></div>
      </header>

      {/* Main Centered Hero + Uploader */}
      <main className="main-center">
        <div className="hero-text">
          <span className="pill-badge">Let's find Jobs!!!</span>
          <h1>Finding work shouldn't be hard</h1>
          <p>
            Upload your resume in PDF or DOCX format and let our FastAPI engine
            rank your best-fit opportunities in seconds.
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
                        {job.company} • {job.location}
                      </p>
                    </div>
                    <div className="match-score">{job.score}% Match</div>
                  </div>
                  <div className="skill-tags">
                    {job.skills.map((skill) => (
                      <span key={skill} className="skill-tag">
                        {skill}
                      </span>
                    ))}
                  </div>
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