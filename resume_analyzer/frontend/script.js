// Change this if your backend runs on a different host/port
const API_BASE_URL = "http://localhost:8000";

const form = document.getElementById("analyze-form");
const fileInput = document.getElementById("resume-file");
const dropzoneText = document.getElementById("dropzone-text");

const uploadPanel = document.getElementById("upload-panel");
const loadingPanel = document.getElementById("loading-panel");
const errorPanel = document.getElementById("error-panel");
const errorMessage = document.getElementById("error-message");
const dashboard = document.getElementById("dashboard");
const aboutPanel = document.getElementById("about-panel");

const topbarTitle = document.getElementById("topbar-title");
const topbarSub = document.getElementById("topbar-sub");
const topbarStatus = document.getElementById("topbar-status");
const topbarStatusText = document.getElementById("topbar-status-text");

// Keeps the most recent analysis so "Dashboard" can return to it without re-uploading
let lastAnalysis = null;

document.getElementById("error-retry-btn").addEventListener("click", () => {
  setActiveNav("upload");
  resetUploadForm();
  showUpload();
});

document.getElementById("analyze-again-btn").addEventListener("click", () => {
  setActiveNav("upload");
  resetUploadForm();
  showUpload();
});

document.getElementById("about-start-btn").addEventListener("click", () => {
  setActiveNav("upload");
  resetUploadForm();
  showUpload();
});

// ---------- Sidebar navigation ----------

const navItems = document.querySelectorAll(".nav-item");

navItems.forEach((btn) => {
  btn.addEventListener("click", () => {
    const target = btn.dataset.nav;
    setActiveNav(target);

    if (target === "about") {
      showAbout();
    } else if (target === "upload") {
      resetUploadForm();
      showUpload();
    } else if (target === "dashboard") {
      if (lastAnalysis) {
        renderDashboard(lastAnalysis);
      } else {
        showUpload();
      }
    }
  });
});

function setActiveNav(target) {
  navItems.forEach((btn) => {
    btn.classList.toggle("is-active", btn.dataset.nav === target);
  });
}

function resetUploadForm() {
  form.reset();
  dropzoneText.textContent = "Click to choose a PDF, DOCX, or TXT file";
}

fileInput.addEventListener("change", () => {
  dropzoneText.textContent = fileInput.files.length
    ? fileInput.files[0].name
    : "Click to choose a PDF, DOCX, or TXT file";
});

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const file = fileInput.files[0];
  if (!file) return;

  const jobDescription = document.getElementById("job-description").value;
  showLoading();

  try {
    const formData = new FormData();
    formData.append("resume", file);
    formData.append("job_description", jobDescription);

    const response = await fetch(`${API_BASE_URL}/analyze`, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Something went wrong while analyzing the resume.");
    }

    lastAnalysis = data;
    setActiveNav("dashboard");
    renderDashboard(data);
  } catch (err) {
    setActiveNav("upload");
    showError(err.message || "Could not reach the backend. Is it running on port 8000?");
  }
});

function hideAllPanels() {
  uploadPanel.hidden = true;
  loadingPanel.hidden = true;
  errorPanel.hidden = true;
  dashboard.hidden = true;
  aboutPanel.hidden = true;
}

function showUpload() {
  hideAllPanels();
  uploadPanel.hidden = false;
  topbarTitle.textContent = "Dashboard";
  topbarSub.textContent = "Upload a resume to generate a scored analysis.";
  topbarStatus.hidden = true;
}

function showLoading() {
  hideAllPanels();
  loadingPanel.hidden = false;
  topbarTitle.textContent = "Analyzing";
  topbarSub.textContent = "This can take up to 20-30 seconds.";
  topbarStatus.hidden = false;
  topbarStatusText.textContent = "Processing";
  document.querySelector(".status-dot").classList.remove("status-dot--good");
}

function showError(message) {
  hideAllPanels();
  errorPanel.hidden = false;
  errorMessage.textContent = message;
  topbarTitle.textContent = "Analysis failed";
  topbarSub.textContent = "Fix the issue below and try again.";
  topbarStatus.hidden = true;
}

function showAbout() {
  hideAllPanels();
  aboutPanel.hidden = false;
  topbarTitle.textContent = "How it works";
  topbarSub.textContent = "What happens between upload and your score.";
  topbarStatus.hidden = true;
}

// ---------- Rendering ----------

function renderDashboard(data) {
  hideAllPanels();
  dashboard.hidden = false;

  topbarTitle.textContent = "Dashboard";
  topbarSub.textContent = data._meta && data._meta.filename
    ? `Showing results for ${data._meta.filename}`
    : "Showing analysis results.";
  topbarStatus.hidden = false;
  topbarStatusText.textContent = "Analysis complete";
  document.querySelector(".status-dot").classList.add("status-dot--good");

  // Header
  document.getElementById("candidate-name").textContent = data.candidate_name || "Candidate";
  document.getElementById("candidate-title").textContent = data.candidate_title || "";

  // Contact
  setText("contact-email", data.contact.email);
  setText("contact-phone", data.contact.phone);
  setText("contact-location", data.contact.location);
  setText("contact-linkedin", data.contact.linkedin);

  // Top skills
  fillTags("top-skills", data.top_skills);

  // Summary
  document.getElementById("summary-text").textContent = data.summary || "No summary generated.";

  // Gauge (overall score)
  setGauge(data.overall_score);

  // Mini scores
  setMiniScore("score-ats", data.ats_score);
  setMiniScore("score-experience", data.experience_score);
  setMiniScore("score-education", data.education_score);
  setMiniScore("score-skills", data.skills_score);
  setMiniScore("score-readability", data.readability_score);

  const keywordBox = document.getElementById("score-keyword-box");
  if (data.keyword_match_score === null) {
    keywordBox.style.display = "none";
  } else {
    keywordBox.style.display = "flex";
    setMiniScore("score-keyword", data.keyword_match_score);
  }

  // Skill match chart
  renderSkillChart(data.skill_match);

  // Experience timeline
  renderTimeline(data.experience);

  // Education & certifications
  renderEducation(data.education, data.certifications);

  // Red flags & suggestions
  renderList("red-flags-list", data.red_flags, "No red flags detected.");
  renderList("suggestions-list", data.suggestions, "No suggestions generated.");

  // Strengths & weaknesses
  renderList("strengths-list", data.strengths, "None identified.");
  renderList("weaknesses-list", data.weaknesses, "None identified.");

  // Keyword heatmap
  renderHeatmap(data.keyword_heatmap);
}

function setText(id, value) {
  document.getElementById(id).textContent = value && value.trim() ? value : "Not found";
}

function fillTags(elementId, items) {
  const el = document.getElementById(elementId);
  el.innerHTML = "";
  if (!items || items.length === 0) {
    el.innerHTML = '<span class="empty-note">None detected</span>';
    return;
  }
  items.forEach((item) => {
    const span = document.createElement("span");
    span.textContent = item;
    el.appendChild(span);
  });
}

function scoreColor(score) {
  if (score === null || score === undefined) return "var(--text-faint)";
  if (score >= 75) return "var(--good)";
  if (score >= 50) return "var(--warn)";
  return "var(--bad)";
}

function setGauge(score) {
  const arc = document.getElementById("gauge-arc");
  const valueEl = document.getElementById("gauge-value");
  const circumference = 2 * Math.PI * 60; // r=60

  if (score === null || score === undefined) {
    valueEl.textContent = "N/A";
    arc.style.strokeDashoffset = circumference;
    return;
  }

  const offset = circumference - (score / 100) * circumference;
  arc.style.stroke = scoreColor(score);
  arc.style.strokeDasharray = circumference;
  // Force reflow so the transition plays from full offset
  arc.style.strokeDashoffset = circumference;
  requestAnimationFrame(() => {
    arc.style.strokeDashoffset = offset;
  });
  valueEl.textContent = score;
}

function setMiniScore(id, score) {
  const el = document.getElementById(id);
  el.textContent = score === null || score === undefined ? "N/A" : score;
  el.style.color = scoreColor(score);
}

function renderSkillChart(skills) {
  const container = document.getElementById("skill-match-chart");
  container.innerHTML = "";

  if (!skills || skills.length === 0) {
    container.innerHTML = '<p class="empty-note">Not enough information to compare skills.</p>';
    return;
  }

  skills.forEach((s) => {
    const row = document.createElement("div");
    row.className = "skill-row";

    const label = document.createElement("div");
    label.className = "skill-row-label";
    label.innerHTML = `<span>${escapeHtml(s.skill)}</span><span>${s.resume_level}/100</span>`;

    const track = document.createElement("div");
    track.className = "skill-bar-track";

    const requiredBar = document.createElement("div");
    requiredBar.className = "skill-bar-required";
    requiredBar.style.width = `${s.required_level}%`;

    const resumeBar = document.createElement("div");
    resumeBar.className = "skill-bar-resume";
    resumeBar.style.width = "0%";

    track.appendChild(requiredBar);
    track.appendChild(resumeBar);
    row.appendChild(label);
    row.appendChild(track);
    container.appendChild(row);

    requestAnimationFrame(() => {
      resumeBar.style.width = `${s.resume_level}%`;
    });
  });
}

function renderTimeline(experience) {
  const container = document.getElementById("experience-timeline");
  container.innerHTML = "";

  if (!experience || experience.length === 0) {
    container.innerHTML = '<p class="empty-note">No work experience detected.</p>';
    return;
  }

  experience.forEach((role) => {
    const item = document.createElement("div");
    item.className = "timeline-item";

    const bullets = (role.bullets || [])
      .map((b) => `<li>${escapeHtml(b)}</li>`)
      .join("");

    item.innerHTML = `
      <div class="timeline-period">${escapeHtml(role.period || "")}</div>
      <div class="timeline-title">${escapeHtml(role.title || "Role")}</div>
      <div class="timeline-company">${escapeHtml(role.company || "")}</div>
      ${bullets ? `<ul class="timeline-bullets">${bullets}</ul>` : ""}
    `;
    container.appendChild(item);
  });
}

function renderEducation(education, certifications) {
  const container = document.getElementById("education-list");
  container.innerHTML = "";

  if (!education || education.length === 0) {
    container.innerHTML = '<p class="empty-note">No education entries detected.</p>';
  } else {
    education.forEach((edu) => {
      const item = document.createElement("div");
      item.className = "edu-item";
      item.innerHTML = `
        <div class="edu-degree">${escapeHtml(edu.degree || "")}</div>
        <div class="edu-meta">${escapeHtml(edu.institution || "")}${edu.year ? " · " + escapeHtml(edu.year) : ""}</div>
      `;
      container.appendChild(item);
    });
  }

  renderList("certifications-list", certifications, "No certifications listed.");
}

function renderList(elementId, items, emptyText) {
  const el = document.getElementById(elementId);
  el.innerHTML = "";
  if (!items || items.length === 0) {
    el.innerHTML = `<li class="empty-note">${emptyText}</li>`;
    return;
  }
  items.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    el.appendChild(li);
  });
}

function renderHeatmap(keywords) {
  const container = document.getElementById("keyword-heatmap");
  container.innerHTML = "";

  if (!keywords || keywords.length === 0) {
    container.innerHTML = '<p class="empty-note">No prominent keywords detected.</p>';
    return;
  }

  keywords.forEach((kw) => {
    const span = document.createElement("span");
    span.textContent = kw.keyword;
    const weight = Math.min(Math.max(kw.weight || 1, 1), 5);
    const fontSize = 11 + weight * 1.2;
    const alpha = 0.08 + weight * 0.09;
    span.style.fontSize = `${fontSize}px`;
    span.style.background = `rgba(91, 140, 255, ${alpha})`;
    span.style.color = weight >= 3 ? "var(--accent)" : "var(--text-secondary)";
    container.appendChild(span);
  });
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}
