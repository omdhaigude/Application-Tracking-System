const similarityScore = document.getElementById("similarityScore");
const keywordScore = document.getElementById("keywordScore");
const scoreLabel = document.getElementById("scoreLabel");
const resumeInput = document.getElementById("resumeInput");
const chooseFileBtn = document.getElementById("chooseFileBtn");
const fileName = document.getElementById("fileName");
const analyzeBtn = document.getElementById("analyzeBtn");
const jobDescription = document.getElementById("jobDescription");
const resultsSection = document.getElementById("resultsSection");
const scoreValue = document.getElementById("scoreValue");
const progressFill = document.getElementById("progressFill");
const matchedKeywords = document.getElementById("matchedKeywords");
const missingKeywords = document.getElementById("missingKeywords");
const suggestionsList = document.getElementById("suggestionsList");

let selectedFile = null;

chooseFileBtn.addEventListener("click", () => {
  resumeInput.click();
});

resumeInput.addEventListener("change", (e) => {
  selectedFile = e.target.files[0];

  if (selectedFile) {
    fileName.textContent = `Selected file: ${selectedFile.name}`;
  } else {
    fileName.textContent = "No file selected";
  }
});

analyzeBtn.addEventListener("click", async () => {
  if (!selectedFile || !jobDescription.value.trim()) {
    alert("Please upload a resume and paste a job description.");
    return;
  }

  analyzeBtn.textContent = "Analyzing...";
  analyzeBtn.disabled = true;

  try {
    const formData = new FormData();
    formData.append("resume", selectedFile);
    formData.append("job_description", jobDescription.value);

    const response = await fetch("http://127.0.0.1:8000/analyze", {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (data.error) {
      alert(data.error);
      return;
    }

    renderResults(data);
  } catch (error) {
    console.error("Error:", error);
    alert("Failed to connect to backend. Make sure backend is running.");
  } finally {
    analyzeBtn.textContent = "Analyze Resume";
    analyzeBtn.disabled = false;
  }
});

function renderResults(data) {
    similarityScore.textContent = `${data.similarity_score}%`;
keywordScore.textContent = `${data.keyword_score}%`;
scoreLabel.textContent = data.score_label;
  resultsSection.classList.remove("hidden");

  scoreValue.textContent = `${data.ats_score}%`;
  progressFill.style.width = `${data.ats_score}%`;

  matchedKeywords.innerHTML = "";
  missingKeywords.innerHTML = "";
  suggestionsList.innerHTML = "";

  data.matched_keywords.forEach((item) => {
    const span = document.createElement("span");
    span.className = "tag";
    span.textContent = item;
    matchedKeywords.appendChild(span);
  });

  data.missing_keywords.forEach((item) => {
    const span = document.createElement("span");
    span.className = "tag";
    span.textContent = item;
    missingKeywords.appendChild(span);
  });

  data.suggestions.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    suggestionsList.appendChild(li);
  });

  resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });

  console.log("ATS Score:", data.ats_score);
  console.log("Score Label:", data.score_label);
  console.log("Similarity Score:", data.similarity_score);
  console.log("Keyword Score:", data.keyword_score);
}