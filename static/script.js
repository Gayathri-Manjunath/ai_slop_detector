let currentType = "text";

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    currentType = btn.dataset.type;

    const textarea = document.getElementById("inputContent");
    textarea.placeholder =
      currentType === "url"
        ? "Paste a URL (e.g. https://example.com/article)..."
        : "Paste an article, blog post, or any text here...";
  });
});

document.getElementById("analyzeBtn").addEventListener("click", async () => {
  const content = document.getElementById("inputContent").value.trim();
  const errorBox = document.getElementById("errorBox");
  const loading = document.getElementById("loading");
  const results = document.getElementById("results");
  const analyzeBtn = document.getElementById("analyzeBtn");

  errorBox.classList.add("hidden");
  results.classList.add("hidden");

  if (!content) {
    errorBox.textContent = "Please enter some text or a URL first.";
    errorBox.classList.remove("hidden");
    return;
  }

  loading.classList.remove("hidden");
  analyzeBtn.disabled = true;

  try {
    const response = await fetch("/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ type: currentType, content })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Something went wrong.");
    }

    renderResults(data);
  } catch (err) {
    errorBox.textContent = err.message;
    errorBox.classList.remove("hidden");
  } finally {
    loading.classList.add("hidden");
    analyzeBtn.disabled = false;
  }
});

function renderResults(data) {
  const verdictBanner = document.getElementById("verdictBanner");
  const { tag, emoji, confidence } = data.final_verdict;

  verdictBanner.textContent = `${emoji} ${tag} — ${confidence}% AI probability`;

  document.getElementById("hfLabel").textContent = data.huggingface_result.label;
  document.getElementById("hfProb").textContent =
    (data.huggingface_result.ai_probability * 100).toFixed(1) + "%";

  document.getElementById("oaLabel").textContent = data.openai_result.label;
  document.getElementById("oaReason").textContent = data.openai_result.reasoning || "N/A";

  document.getElementById("wordCount").textContent = `Analyzed ${data.word_count} words.`;

  document.getElementById("results").classList.remove("hidden");
}
