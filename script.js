document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('matchForm');
  const resultsDiv = document.getElementById('results');

  if (!form) {
    // If the form isn't present, avoid throwing and log for debugging.
    console.warn('No element with id "matchForm" found — submit handler not attached.');
    return;
  }

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    resultsDiv.innerHTML = '<p class="small">Matching... please wait.</p>';
    const fd = new FormData(form);

    let resp, data;
    try {
      resp = await fetch('/match', { method: 'POST', body: fd, headers: { 'Accept': 'application/json' } });
      const text = await resp.text();
      try {
        data = JSON.parse(text);
      } catch {
        throw new Error(text.slice(0, 500));
      }
      // Add debug logs here
      console.log("DEBUG JSON:", data);
      console.log("DEBUG Results Array:", data.results);
    } catch (err) {
      resultsDiv.innerHTML = `<div class="card">Network/Parse error: ${err.message}</div>`;
      return;
    }

    if (!resp.ok) {
      resultsDiv.innerHTML = `<div class="card">Error: ${data.error || 'Unknown server error'}</div>`;
      return;
    }

    const results = data.results || [];
    if (!results.length) {
      resultsDiv.innerHTML = `<div class="card">No matches found.</div>`;
      return;
    }

    let html = `<div class="card"><strong>Found ${results.length} resumes matched with Job Description</strong></div>`;
    for (const r of results) {
      console.log("DEBUG One Result:", r);  // 👈 see if score exists

      let scoreVal = Number(r.score);   // force conversion
      if (isNaN(scoreVal)) scoreVal = 0;

      let scoreText = scoreVal.toFixed(2) + "%";

      let badgeColor = "red";
      if (scoreVal >= 70) badgeColor = "green";
      else if (scoreVal >= 40) badgeColor = "orange";

      html += `<div class="card">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <div>
            <strong>${r.filename}</strong>
            <div class="small">JD Match: ${scoreText}</div>
          </div>
          <div><span class="badge" style="background:${badgeColor};color:white">Match: ${scoreText}</span></div>
        </div>
        ${r.top_terms?.length ? `<div class="top-terms small">Top terms: ${r.top_terms.join(', ')}</div>` : ''}
      </div>`;
    }
    resultsDiv.innerHTML = html;
  });
});
