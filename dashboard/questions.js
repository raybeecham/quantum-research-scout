/* Local notebook with explicit, server-backed AI assistance. No template fallback. */
(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const key = "quantum-scout:question-lab:v1";
  const fields = [
    "question",
    "stage",
    "interest",
    "motivation",
    "gap",
    "prior",
    "hypothesis",
    "method",
    "feasibility",
    "next",
  ];
  const stages = ["Exploring", "Checking prior work", "Designing a study", "Testing", "Parked"];
  const roles = ["Background", "Supports", "Challenges", "Method / baseline", "Closest prior work"];
  const comparisonFields = [
    "question",
    "method",
    "data",
    "assumptions",
    "metrics",
    "findings",
    "limitations",
    "excerpt",
  ];
  const assistedComparisonFields = comparisonFields.filter(field => field !== "excerpt");
  function investigation(value = {}) {
    if (!value || typeof value !== "object" || Array.isArray(value))
      throw Error("Invalid investigation notes.");
    const clean = {};
    for (const field of ["checks", "limitations"]) {
      const text = value[field] ?? "";
      if (typeof text !== "string" || text.length > 6000)
        throw Error("Invalid or oversized investigation note.");
      clean[field] = text;
    }
    const at = value.reviewed_at ?? "";
    if (typeof at !== "string" || at.length > 100 || (at && !Number.isFinite(Date.parse(at))))
      throw Error("Invalid investigation check date.");
    const urls = value.reviewed_urls ?? [];
    if (
      !Array.isArray(urls) ||
      urls.length > 1000 ||
      urls.some(url => typeof url !== "string" || url.length > 4000)
    )
      throw Error("Invalid checked collection links.");
    clean.reviewed_at = at;
    clean.reviewed_urls = [...new Set(urls.map(safeUrl))];
    return clean;
  }
  function comparison(value = {}) {
    if (!value || typeof value !== "object" || Array.isArray(value))
      throw Error("Invalid prior-work comparison.");
    return Object.fromEntries(
      comparisonFields.map(field => {
        const text = value[field] ?? "";
        if (typeof text !== "string" || text.length > 6000)
          throw Error("Invalid or oversized comparison field.");
        return [field, text];
      }),
    );
  }
  function comparisonProvenance(value = {}) {
    if (!value || typeof value !== "object" || Array.isArray(value))
      throw Error("Invalid comparison approval record.");
    if (Object.keys(value).some(field => !assistedComparisonFields.includes(field)))
      throw Error("Unsupported comparison approval field.");
    return Object.fromEntries(
      Object.entries(value).map(([field, record]) => {
        if (!record || typeof record !== "object" || Array.isArray(record))
          throw Error("Invalid comparison approval record.");
        const limits = {
          text: 6000,
          source_url: 4000,
          source_title: 2000,
          source_excerpt: 12000,
          provider: 200,
          model: 200,
          evidence_version: 200,
          approved_at: 100,
        };
        for (const [name, max] of Object.entries(limits)) {
          if (typeof record[name] !== "string" || !record[name].trim() || record[name].length > max)
            throw Error(`Invalid comparison approval ${name}.`);
        }
        if (
          record.basis !== "selected_excerpt" ||
          !Number.isFinite(Date.parse(record.approved_at)) ||
          !Array.isArray(record.passages) ||
          !record.passages.length ||
          record.passages.length > 3
        )
          throw Error("Invalid comparison approval scope, date, or passages.");
        let sourcePrefix = null,
          previousIndex = 0,
          previousEnd = 0;
        const passages = record.passages.map(passage => {
          if (
            !passage ||
            typeof passage !== "object" ||
            typeof passage.id !== "string" ||
            typeof passage.text !== "string" ||
            !passage.text.trim() ||
            passage.text.length > 6000
          )
            throw Error("Approval passages must be exact text from the selected source excerpt.");
          const match = /^S([1-4])\.T([1-9]|[1-7][0-9]|80)$/.exec(passage.id);
          if (
            !match ||
            (sourcePrefix !== null && sourcePrefix !== match[1]) ||
            Number(match[2]) <= previousIndex
          )
            throw Error("Approval passages must use increasing sentence IDs from one source.");
          const start = record.source_excerpt.indexOf(passage.text, previousEnd);
          if (start < 0)
            throw Error(
              "Approval passages must occur in source order without reusing or overlapping text.",
            );
          sourcePrefix = match[1];
          previousIndex = Number(match[2]);
          previousEnd = start + passage.text.length;
          return { id: passage.id, text: passage.text };
        });
        if (record.text !== passages.map(passage => passage.text).join("\n\n"))
          throw Error("An approved comparison must retain the exact proposed source passages.");
        return [
          field,
          {
            ...Object.fromEntries(Object.keys(limits).map(name => [name, record[name]])),
            source_url: safeUrl(record.source_url),
            passages,
            basis: "selected_excerpt",
          },
        ];
      }),
    );
  }
  function comparisonUrl(value) {
    const url = new URL(safeUrl(value));
    url.hash = "";
    for (const name of [...url.searchParams.keys()])
      if (/^(utm_|fbclid$|gclid$)/i.test(name)) url.searchParams.delete(name);
    return (window.ScoutResearch?.citationKey(url.href) || url.href).replace(/\/$/, "");
  }
  const esc = s =>
    String(s ?? "").replace(
      /[&<>"']/g,
      c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
    );
  const safeUrl = s => {
    const u = new URL(s);
    if (!["https:", "http:"].includes(u.protocol) || u.username || u.password)
      throw Error("Use an HTTP(S) source URL without credentials.");
    return u.href;
  };
  const status = s => {
    $("lab-status").textContent = s;
  };
  let connected = false;
  let paperBusy = false;
  let providers = null;
  function connectionState(ready, message) {
    connected = ready;
    window.ScoutDiscovery.sync(ready, generating);
    $("lab-connection-status").textContent = message;
    $("lab-suggest").disabled = !ready || generating || providers?.gemini === false;
    $("lab-backup").disabled = !ready || generating || providers?.groq === false;
    $("lab-find-papers").disabled = !ready || paperBusy;
    const hosted = window.ScoutLab.mode() === "hosted";
    $("lab-connection-help").open = !ready && !hosted;
    $("lab-sign-in").hidden = !hosted || window.ScoutLab.signedIn();
    $("lab-sign-out").hidden = !hosted || !window.ScoutLab.signedIn();
    $("lab-hosted-note").hidden = !hosted;
    if (!ready) $("lab-usage").hidden = true;
    const localLink = $("lab-open-local");
    const local = ["localhost", "127.0.0.1", "[::1]"].includes(location.hostname);
    localLink.hidden = ready || !local;
    if (local) localLink.href = `${location.protocol}//${location.hostname}:8765/#questions`;
    else localLink.removeAttribute("href");
  }
  async function labConfig() {
    try {
      const config = await window.ScoutResearch.labConfig();
      providers = config.providers || null;
      connectionState(
        true,
        config.hosted
          ? `Hosted lab connected · signed in as ${config.user}. Gemini: ${config.providers.gemini ? "configured" : "not configured"}; Groq: ${config.providers.groq ? "configured" : "not configured"}. Provider availability is checked when you submit.`
          : "Private lab connected. AI and paper search can be requested. Provider keys and quotas are checked when you submit; this connection check uses no AI calls.",
      );
      if (config.hosted) {
        const u = config.usage;
        $("lab-usage").hidden = false;
        $("lab-usage").textContent =
          `AI call slots: you ${u.user_calls}/${u.userCalls} · shared ${u.global_calls}/${u.globalCalls}. Paper searches: you ${u.user_searches}/${u.userSearches} · shared ${u.global_searches}/${u.globalSearches}. Resets at midnight UTC. Failed AI attempts count; generation reserves two slots.`;
      }
      return config;
    } catch (error) {
      connectionState(false, error.message);
      throw error;
    }
  }
  async function checkConnection() {
    $("lab-reconnect").disabled = true;
    try {
      await labConfig();
    } catch {
      /* The connection banner contains recovery steps. */
    } finally {
      $("lab-reconnect").disabled = false;
    }
  }
  window.ScoutDiscovery.configure({ config: labConfig, refresh: checkConnection });
  $("lab-reconnect").onclick = checkConnection;
  window.addEventListener("hashchange", () => {
    if (location.hash === "#questions" && window.ScoutLab.mode() === "hosted") checkConnection();
  });
  $("lab-sign-in").onclick = async () => {
    try {
      await window.ScoutLab.signIn();
      status(
        "Complete GitHub sign-in in the new window. Only invited accounts can use the hosted lab.",
      );
    } catch (error) {
      status(error.message);
    }
  };
  $("lab-sign-out").onclick = async () => {
    try {
      await window.ScoutLab.signOut();
      status("Signed out. Your saved questions and notes remain in this browser.");
    } catch {
      status(
        "Signed out in this tab. Server revocation could not be confirmed; the session expires within one hour.",
      );
    }
  };
  window.addEventListener("scout-lab-auth", () => {
    $("lab-consent").checked = false;
    $("lab-backup-consent").checked = false;
    checkConnection();
  });
  function validate(rows) {
    if (!Array.isArray(rows) || rows.length > 200)
      throw Error("Backup must contain at most 200 questions.");
    return rows.map(row => {
      if (!row || typeof row.id !== "string" || row.id.length > 100)
        throw Error("Invalid question identifier.");
      const clean = { id: row.id };
      for (const f of fields) {
        const max = f === "interest" ? 500 : ["question", "next"].includes(f) ? 2000 : 6000;
        if (typeof row[f] !== "string" || row[f].length > max)
          throw Error("Invalid or oversized question field.");
        clean[f] = row[f];
      }
      if (!stages.includes(clean.stage)) throw Error("Invalid question stage.");
      if (
        !Array.isArray(row.evidence) ||
        row.evidence.length > 100 ||
        !Array.isArray(row.history) ||
        row.history.length > 50
      )
        throw Error("Invalid evidence or history.");
      clean.evidence = row.evidence.map(e => {
        if (
          !e ||
          typeof e.title !== "string" ||
          e.title.length > 2000 ||
          typeof e.note !== "string" ||
          e.note.length > 6000 ||
          typeof e.url !== "string" ||
          e.url.length > 4000 ||
          !roles.includes(e.role)
        )
          throw Error("Invalid evidence entry.");
        if (e.reviewed !== undefined && typeof e.reviewed !== "boolean")
          throw Error("Invalid evidence review status.");
        const paper = e.paper;
        if (
          paper !== undefined &&
          (!paper ||
            typeof paper !== "object" ||
            ["abstract", "date", "index", "type"].some(
              k => typeof paper[k] !== "string" || paper[k].length > 6000,
            ))
        )
          throw Error("Invalid paper metadata.");
        if (
          paper &&
          ["authors", "doi", "venue"].some(
            k => paper[k] !== undefined && (typeof paper[k] !== "string" || paper[k].length > 6000),
          )
        )
          throw Error("Invalid paper bibliography.");
        const provenance = comparisonProvenance(e.comparison_provenance);
        if (
          Object.values(provenance).some(
            record => comparisonUrl(record.source_url) !== comparisonUrl(e.url),
          )
        )
          throw Error("Comparison approval source must match its attached evidence.");
        return {
          title: e.title,
          url: safeUrl(e.url),
          note: e.note,
          role: e.role,
          reviewed: e.reviewed === true,
          comparison: comparison(e.comparison),
          comparison_provenance: provenance,
          ...(paper
            ? {
                paper: Object.fromEntries(
                  ["abstract", "date", "index", "type", "authors", "doi", "venue"].map(k => [
                    k,
                    paper[k] || "",
                  ]),
                ),
              }
            : {}),
        };
      });
      clean.history = row.history.map(h => {
        if (
          !h ||
          typeof h.question !== "string" ||
          h.question.length > 2000 ||
          typeof h.at !== "string" ||
          !Number.isFinite(Date.parse(h.at))
        )
          throw Error("Invalid question history.");
        return { question: h.question, at: h.at };
      });
      clean.investigation = investigation(row.investigation);
      return clean;
    });
  }
  let rows = [],
    active = null,
    dirty = false,
    locked = false,
    revision = null,
    saveError = "";
  try {
    revision = localStorage.getItem(key);
    rows = validate(JSON.parse(revision || "[]"));
  } catch {
    locked = true;
    status(
      "Saved lab data could not be read. Storage has not been overwritten. Restore access or recover the existing browser data before editing.",
    );
  }
  function persist(next) {
    if (locked) {
      saveError = "Storage recovery is required before editing this lab.";
      status(saveError);
      return false;
    }
    try {
      if (localStorage.getItem(key) !== revision)
        throw Error(
          "The lab changed in another tab. Copy any unsaved draft and reload before editing.",
        );
      const clean = validate(next);
      const serialized = JSON.stringify(clean);
      localStorage.setItem(key, serialized);
      revision = serialized;
      rows = clean;
      saveError = "";
      window.ScoutNotebook?.sync(rows);
      window.dispatchEvent(new CustomEvent("scout-questions-changed"));
      return true;
    } catch (e) {
      saveError = `Not saved: ${e.message} Your current draft remains on screen.`;
      status(saveError);
      return false;
    }
  }
  function download(name, text, type) {
    const url = URL.createObjectURL(new Blob([text], { type }));
    const a = document.createElement("a");
    a.href = url;
    a.download = name;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  function list() {
    $("lab-list").replaceChildren();
    if (!rows.length)
      $("lab-list").textContent =
        "No saved questions yet. Explore an interest, then choose a question to develop.";
    for (const row of rows) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "lab-question";
      b.textContent = `${row.stage} · ${row.question || "Untitled question"}`;
      b.setAttribute("aria-pressed", String(active === row.id));
      b.onclick = () => {
        if (canLeave()) open(row.id);
      };
      $("lab-list").append(b);
    }
  }
  function canLeave() {
    return !dirty || confirm("Discard unsaved changes to this question?");
  }
  function sources() {
    const select = $("lab-reading");
    select.replaceChildren(new Option("Choose a saved reading…", ""));
    try {
      const saved = JSON.parse(localStorage.getItem("quantum-scout:reading-desk:v1") || "{}");
      for (const s of saved.stories || []) {
        if (!(saved.saved || []).includes(s.id)) continue;
        const o = new Option(s.title, safeUrl(s.url));
        o.dataset.title = s.title;
        select.add(o);
      }
    } catch {
      /* Manual evidence entry remains available. */
    }
  }
  function open(id) {
    paperRequest++;
    paperBusy = false;
    $("lab-paper-results").replaceChildren();
    $("lab-paper-status").textContent = "";
    $("lab-paper-seed").value = "";
    $("lab-find-papers").disabled = !connected;
    active = id;
    const row = rows.find(r => r.id === id);
    if (!row) return;
    for (const f of fields) $("lab-editor").elements.namedItem(f).value = row[f];
    $("lab-editor").hidden = false;
    window.ScoutDiscovery.stage(4);
    dirty = false;
    list();
    sources();
    details(row);
    search();
  }
  function search() {
    const q = $("lab-editor").elements.namedItem("question").value;
    $("lab-search-links").innerHTML =
      `Manual prior-work searches: <a target="_blank" rel="noopener noreferrer" href="https://scholar.google.com/scholar?q=${encodeURIComponent(q)}">Google Scholar ↗</a> · <a target="_blank" rel="noopener noreferrer" href="https://arxiv.org/search/?query=${encodeURIComponent(q)}&searchtype=all">arXiv ↗</a>. Refine these queries with synonyms. Opening a search does not establish novelty.`;
  }
  function details(row) {
    row = {
      ...row,
      evidence: row.evidence.map(e => ({
        ...e,
        reviewed: window.ScoutNotebook?.status(e.url)
          ? window.ScoutNotebook.status(e.url) === "Reviewed"
          : e.reviewed,
      })),
    };
    $("lab-evidence").innerHTML = row.evidence.length
      ? row.evidence
          .map(
            (e, index) =>
              `<article class="lab-evidence"><strong>${esc(e.role)} · <a href="${esc(e.url)}" target="_blank" rel="noopener noreferrer">${esc(e.title)}</a></strong><p>${e.reviewed ? "Reviewed by you" : "Not reviewed"}</p><p class="lab-evidence-note">${esc(e.note || "No interpretation recorded yet.")}</p><button type="button" class="desk-button" data-review-evidence="${index}">${e.reviewed ? "Mark not reviewed" : "Mark reviewed"}</button> <button type="button" class="desk-button" data-remove-evidence="${index}">Remove attachment</button></article>`,
          )
          .join("")
      : "<p>No evidence attached. A candidate question is not an established research gap.</p>";
    $("lab-history").innerHTML =
      row.history
        .map(
          h =>
            `<p><time datetime="${esc(h.at)}">${esc(window.ScoutDisplay.dateTime(h.at))}</time> · ${esc(h.question)}</p>`,
        )
        .join("") || "<p>No question wording revisions yet.</p>";
    const seed = $("lab-paper-seed");
    const previous = seed.value;
    seed.replaceChildren(new Option("This research question", ""));
    row.evidence.forEach((e, index) => seed.add(new Option(e.title, String(index))));
    if ([...seed.options].some(o => o.value === previous)) seed.value = previous;
  }
  function draft() {
    const old = rows.find(r => r.id === active);
    if (!old) return null;
    const next = { ...old };
    for (const f of fields) next[f] = $("lab-editor").elements.namedItem(f).value.trim();
    if (!next.question) {
      status("Write a research question first.");
      return null;
    }
    if (next.question !== old.question)
      next.history = [
        ...old.history,
        { question: old.question, at: new Date().toISOString() },
      ].slice(-50);
    return next;
  }
  $("lab-evidence").onclick = event => {
    const review = event.target.closest("[data-review-evidence]");
    if (review) {
      const next = draft();
      if (!next) return;
      const target = next.evidence[Number(review.dataset.reviewEvidence)];
      const current = window.ScoutNotebook?.status(target.url);
      if (current) {
        if (
          !window.ScoutNotebook.setStatus(
            target.url,
            current === "Reviewed" ? "To review" : "Reviewed",
          )
        ) {
          status("Review status could not be saved.");
          return;
        }
        target.reviewed = current === "Reviewed";
      }
      next.evidence = next.evidence.map((e, i) =>
        i === Number(review.dataset.reviewEvidence) ? { ...e, reviewed: !e.reviewed } : e,
      );
      if (persist(rows.map(r => (r.id === active ? next : r)))) {
        dirty = false;
        details(next);
        status("Review status saved. Reviewed does not mean independently verified.");
      }
      return;
    }
    const button = event.target.closest("[data-remove-evidence]");
    if (
      !button ||
      !confirm("Remove this evidence attachment? Export a backup first if you want to retain it.")
    )
      return;
    const next = draft();
    if (!next) return;
    next.evidence = next.evidence.filter((_, i) => i !== Number(button.dataset.removeEvidence));
    if (persist(rows.map(r => (r.id === active ? next : r)))) {
      dirty = false;
      details(next);
      list();
      status("Attachment removed and question saved in this browser.");
    }
  };
  function save(extra) {
    const next = draft();
    if (!next) return false;
    if (extra) {
      if (next.evidence.some(e => e.url === extra.url)) {
        status("This source is already attached to the question.");
        return false;
      }
      next.evidence = [...next.evidence, extra];
    }
    if (!persist(rows.map(r => (r.id === active ? next : r)))) return false;
    dirty = false;
    list();
    details(next);
    search();
    status("Saved in this browser. Export the lab to keep a backup.");
    return true;
  }
  function create(prompt = {}) {
    if (!canLeave()) return;
    const row = {
      id: crypto.randomUUID(),
      ...Object.fromEntries(fields.map(f => [f, ""])),
      stage: "Exploring",
      evidence: [],
      history: [],
      ...prompt,
    };
    if (persist([...rows, row])) {
      open(row.id);
      $("lab-editor").elements.namedItem("question").focus();
      status(
        "New working question. Refine it and attach evidence before treating it as a research direction.",
      );
    }
  }
  $("lab-new").onclick = () => create();
  $("lab-close-editor").onclick = () => {
    if (!canLeave()) return;
    paperRequest++;
    paperBusy = false;
    $("lab-editor").hidden = true;
    dirty = false;
    active = null;
    list();
    window.ScoutDiscovery.sync(connected, generating);
    status("Editor closed. Your saved question is still in Your questions.");
    $("lab-interest").focus();
  };
  $("lab-editor").addEventListener("input", e => {
    if (fields.includes(e.target.name)) dirty = true;
    if (e.target.name === "question") search();
  });
  $("lab-editor").onsubmit = e => {
    e.preventDefault();
    save();
  };
  window.addEventListener("beforeunload", e => {
    if (dirty) {
      e.preventDefault();
      e.returnValue = "";
    }
  });
  $("lab-reading").onchange = () => {
    const o = $("lab-reading").selectedOptions[0];
    if (o.value) {
      $("lab-source-url").value = o.value;
      $("lab-source-title").value = o.dataset.title;
    }
  };
  window.addEventListener("hashchange", sources);
  window.addEventListener("scout-notebook-imported", () => {
    sources();
    refreshAiSources();
  });
  $("lab-attach").onclick = () => {
    try {
      const title = $("lab-source-title").value.trim();
      if (!title) throw Error("Enter a source title.");
      const evidence = {
        title,
        url: safeUrl($("lab-source-url").value),
        role: $("lab-role").value,
        note: $("lab-source-note").value.trim(),
      };
      const reading = window.ScoutNotebook.readings().find(s => s.url === evidence.url);
      if (reading) {
        const ref = reading.imported_reference;
        evidence.reviewed = window.ScoutNotebook.status(reading.url) === "Reviewed";
        evidence.paper = {
          abstract: String(reading.summary || "").slice(0, 6000),
          date: String(reading.date || ""),
          index: String(reading.source || ""),
          type: String(reading.source_kind_label || ""),
          authors: (ref?.authors || reading.citation?.authors || []).join("; ").slice(0, 6000),
          doi: ref?.doi || reading.citation?.doi || "",
          venue: ref?.venue || reading.citation?.venue || "",
        };
      }
      if (save(evidence)) {
        for (const id of ["lab-source-title", "lab-source-url", "lab-source-note"])
          $(id).value = "";
      }
    } catch (e) {
      status(e.message);
    }
  };
  let paperRequest = 0;
  $("lab-find-papers").onclick = async () => {
    if (paperBusy || !connected) return;
    const seedIndex = $("lab-paper-seed").value;
    const seed =
      seedIndex === "" ? null : rows.find(r => r.id === active)?.evidence[Number(seedIndex)];
    // Only the selected paper's public title is used, never private notes.
    const query = seed ? seed.title : $("lab-editor").elements.namedItem("question").value.trim();
    const output = $("lab-paper-status");
    if (!query) {
      output.textContent = "Write a question first.";
      return;
    }
    const request = ++paperRequest;
    paperBusy = true;
    $("lab-find-papers").disabled = true;
    $("lab-paper-results").replaceChildren();
    output.textContent = "Searching scholarly indexes…";
    try {
      const config = await labConfig();
      const response = await window.ScoutLab.request(config, "papers", { query }, 65000);
      const data = await response.json();
      if (!response.ok) throw Error(data.error || "Paper search failed.");
      if (request !== paperRequest) return;
      if (!Array.isArray(data.papers)) throw Error("Unexpected search response.");
      output.textContent = `${window.ScoutDiscovery.resultSummary(data.papers)} for “${query}”. ${(data.warnings || []).join(" ")} ${data.search_phrases?.length ? "Search phrases: " + data.search_phrases.join("; ") + ". " : ""}Weak matches are omitted; fewer results do not mean no prior work exists. Metadata matching is not a literature review or proof of novelty.`;
      let previousGroup = "";
      for (const paper of data.papers) {
        const group =
          paper.relevance_group === "direct"
            ? "Strong topic matches · review relevance"
            : "Background methods / related context";
        if (group !== previousGroup) {
          const heading = document.createElement("h4");
          heading.textContent = group;
          $("lab-paper-results").append(heading);
          previousGroup = group;
        }
        const url = safeUrl(paper.url);
        const card = document.createElement("article");
        card.className = "lab-evidence";
        const meta = `${(paper.authors || []).join(", ") || "Authors unavailable"} · ${window.ScoutDisplay.date(paper.date)} · ${paper.venue || "Venue unavailable"}`;
        card.innerHTML = `<h4><a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(paper.title)} ↗</a></h4><p>${esc(meta)}</p><p>${esc(paper.index)} · ${esc(paper.type)} · Peer review not independently verified</p><p>${esc(paper.match_note)}</p><details><summary>Abstract</summary><p>${esc(paper.abstract || "No abstract supplied by this index. Open the paper to inspect it.")}</p></details><p><a href="${esc(url)}" target="_blank" rel="noopener noreferrer">Open paper ↗</a></p>`;
        const attach = document.createElement("button");
        attach.type = "button";
        attach.className = "desk-button";
        attach.textContent = "Attach to question";
        attach.onclick = () => {
          const note =
            `Discovered via ${paper.index} on ${data.searched_at}.\nSearch: ${query}\n${meta}\nDOI: ${paper.doi || "Not supplied"}\n${paper.type}\nIndex abstract (not full text): ${paper.abstract || "Not supplied"}`.slice(
              0,
              6000,
            );
          if (
            save({
              title: paper.title,
              url,
              role: "Background",
              note,
              reviewed: false,
              paper: {
                ...Object.fromEntries(
                  ["abstract", "date", "index", "type"].map(k => [k, String(paper[k] || "")]),
                ),
                authors: (paper.authors || []).join("; ").slice(0, 6000),
                doi: paper.doi || "",
                venue: paper.venue || "",
              },
            })
          ) {
            attach.textContent = "Attached · not reviewed";
            attach.disabled = true;
          }
        };
        const dismiss = document.createElement("button");
        dismiss.type = "button";
        dismiss.className = "desk-button";
        dismiss.textContent = "Dismiss result";
        dismiss.onclick = () => card.remove();
        card.append(attach, dismiss);
        $("lab-paper-results").append(card);
      }
    } catch (error) {
      if (request === paperRequest)
        output.textContent =
          error.name === "TimeoutError"
            ? "Search timed out. Try again; no AI calls were used."
            : error.name === "TypeError"
              ? "Connection lost. Check the private lab server and your internet connection, then try again. No AI calls were used."
              : `Search unavailable: ${error.message}`;
    } finally {
      if (request === paperRequest) {
        paperBusy = false;
        $("lab-find-papers").disabled = !connected;
        if (window.ScoutLab.mode() === "hosted") await checkConnection();
      }
    }
  };
  let federalSource = null;
  $("lab-federal-clear").onclick = () => {
    federalSource = null;
    $("lab-federal-context").hidden = true;
    $("lab-federal-include").checked = false;
  };
  let aiSources = [];
  async function refreshAiSources() {
    const select = $("lab-ai-sources");
    const selected = new Set([...select.selectedOptions].map(o => o.value));
    select.replaceChildren();
    try {
      const saved = JSON.parse(localStorage.getItem("quantum-scout:reading-desk:v1") || "{}");
      aiSources = (saved.stories || []).filter(s => (saved.saved || []).includes(s.id));
      for (const [i, source] of aiSources.entries()) {
        const option = new Option(source.title, String(i));
        option.selected = selected.has(String(i));
        select.add(option);
      }
    } catch {
      aiSources = [];
    }
  }
  window.addEventListener("hashchange", refreshAiSources);
  refreshAiSources();
  let generating = false;
  let lastRefinement = "";
  const attempts = [];
  function renderAttempts() {
    $("lab-attempts").hidden = !attempts.length;
    $("lab-clear-attempts").disabled = generating;
    $("lab-attempt-list").replaceChildren();
    for (const attempt of attempts) {
      const row = document.createElement("li");
      row.dataset.state = attempt.state;
      const heading = document.createElement("strong");
      heading.textContent = `${attempt.provider === "gemini" ? "Gemini" : "Groq"} · ${attempt.state} · ${attempt.time}`;
      const detail = document.createElement("p");
      detail.textContent = attempt.detail;
      row.append(heading, detail);
      $("lab-attempt-list").append(row);
    }
  }
  function failureDiagnostic(error) {
    // Keep only classified diagnostics, never arbitrary server/provider text.
    const message = String(error.message || "");
    const upstream = message.match(/(?:returned|provider|upstream) HTTP (\d{3})/i)?.[1];
    const code = upstream ? Number(upstream) : null;
    const statusCode = Number(error.requestStatus);
    let reason =
      "Generation did not complete. The exact cause was not supplied; no automatic retry was made.";
    if (/unrequested quantum\/PQC|unresolved scope or technical/.test(message))
      reason =
        "Scope or technical review failed. Candidates were withheld; no automatic retry was made.";
    else if (/not configured/i.test(message))
      reason =
        "This provider is not configured on the lab server. Contact the operator; never paste a key into this page.";
    else if (code === 429)
      reason =
        "The provider rate-limited the request or its quota is exhausted. Check provider quota or try later.";
    else if (code === 401 || code === 403)
      reason =
        "The provider rejected authentication or access. Check the server-side key and project access.";
    else if (code === 404)
      reason =
        "The requested provider model or endpoint was not found or is unavailable to this project.";
    else if (code && code >= 500)
      reason =
        "The provider reported a service error. Try later, or explicitly choose the backup with fresh consent.";
    else if (code === 400)
      reason =
        "The provider rejected the request format or configuration; the server operator should check compatibility.";
    else if (/daily|limit|wait|already running/i.test(message) && !code)
      reason =
        "A lab usage or concurrency limit blocked this attempt. Switching providers does not bypass shared limits.";
    else if (error.name === "TimeoutError")
      reason =
        "The request timed out; provider completion is unknown. No automatic retry was made.";
    else if (error.name === "TypeError")
      reason = "The lab connection failed; whether the provider received the request is unknown.";
    else if (/invalid|incomplete|refused|critique|response|comparison|cited/i.test(message))
      reason =
        "The response was incomplete, refused, or failed validation. No unchecked candidates were accepted.";
    return `${code ? `Provider HTTP ${code}. ` : ""}${Number.isInteger(statusCode) && statusCode >= 400 ? `Lab HTTP ${statusCode}. ` : ""}${reason} Submitted attempts may count toward usage.`;
  }
  $("lab-clear-attempts").onclick = () => {
    if (generating) return;
    attempts.length = 0;
    renderAttempts();
  };
  window.addEventListener("scout-lab-auth", () => {
    attempts.length = 0;
    renderAttempts();
  });
  async function generateQuestions(refinement = "", provider = "gemini") {
    if (generating) return;
    if (!connected) {
      status($("lab-connection-status").textContent);
      return;
    }
    const interest = $("lab-interest").value.trim();
    if (!interest) {
      status("Enter a research interest first.");
      return;
    }
    const discovery = await window.ScoutDiscovery.prepare(interest);
    if (discovery === null) {
      status(
        "Review the paper results above and select abstracts, then generate questions. No AI calls were used.",
      );
      return;
    }
    const comparing = window.ScoutDiscovery.enabled();
    if (!$(provider === "groq" ? "lab-backup-consent" : "lab-consent").checked) {
      $(provider === "groq" ? "lab-backup-consent" : "lab-consent").focus();
      status(
        `Confirm that you want to send this topic and selected excerpts to ${provider === "groq" ? "Groq" : "Google Gemini"}.`,
      );
      return;
    }
    const selected = [...$("lab-ai-sources").selectedOptions];
    if (selected.length > 4) {
      status("Select at most four sources.");
      return;
    }
    const sources = selected
      .map(o => aiSources[Number(o.value)])
      .map(s => ({
        title: String(s.title || "").slice(0, 1000),
        url: safeUrl(s.url).slice(0, 2000),
        excerpt: String(s.summary || (s.key_points || []).join("\n")).slice(0, 2500),
      }));
    for (const paper of discovery) {
      if (!sources.some(s => s.url === paper.url))
        sources.push({
          title: paper.title.slice(0, 1000),
          url: safeUrl(paper.url).slice(0, 2000),
          excerpt: String(paper.abstract || "").slice(0, 2500),
        });
    }
    if (federalSource && $("lab-federal-include").checked) {
      if (!sources.some(s => s.url === federalSource.url)) sources.push({ ...federalSource });
    }
    if (sources.length > 4) {
      status(
        "Select at most four sources total across discovered papers, saved readings, and federal context.",
      );
      return;
    }
    generating = true;
    window.ScoutDiscovery.sync(connected, true);
    lastRefinement = refinement;
    $("lab-suggest").disabled = true;
    $("lab-backup").disabled = true;
    status(
      `Drafting and critically reviewing questions with ${provider} (two AI calls)… Your saved questions will not be changed.`,
    );
    let attempt;
    try {
      const config = await labConfig();
      if (comparing && config.features?.related_work !== true)
        throw Error(
          "Update/restart the lab server to enable related-work comparisons. No AI calls were made. General brainstorming remains available.",
        );
      attempt = {
        provider,
        state: "pending",
        time: new Date().toLocaleTimeString(),
        detail:
          "Draft + critique requested. This is one generation attempt, reserving two AI call slots.",
      };
      attempts.push(attempt);
      if (attempts.length > 5) attempts.shift();
      renderAttempts();
      const response = await window.ScoutLab.request(
        config,
        "generate",
        {
          interest,
          lens: $("lab-lens").value,
          refinement,
          sources,
          related_work: comparing,
          provider,
          consent: true,
          backup_consent: provider === "groq" && $("lab-backup-consent").checked,
        },
        180000,
      );
      const data = await response.json();
      if (!response.ok)
        throw Object.assign(Error(data.error || "AI generation failed."), {
          requestStatus: response.status,
          providerFailure:
            response.status === 502 ||
            (response.status === 503 && /is not configured/.test(data.error || "")),
        });
      if (!Array.isArray(data.candidates) || data.candidates.length !== 3)
        throw Error("Invalid AI response.");
      if (data.candidates.some(c => c.critique?.revision_needed === true))
        throw Error(
          "AI review flagged unresolved scope or technical problems; candidates withheld.",
        );
      if (
        comparing &&
        data.candidates.some(
          c =>
            !c.prior_work ||
            !["overlap", "possible_extension", "insufficient_evidence"].includes(
              c.prior_work.status,
            ) ||
            !Array.isArray(c.prior_work.source_ids) ||
            c.prior_work.source_ids.some(
              id => !(data.sources || []).some(s => s.id === id && s.excerpt?.trim()),
            ) ||
            (c.prior_work.status !== "insufficient_evidence" && !c.prior_work.source_ids.length),
        )
      )
        throw Error(
          "The server did not return a valid related-work check. Update/restart the lab server; no unchecked comparison was displayed.",
        );
      const box = $("lab-prompts");
      box.replaceChildren();
      const note = document.createElement("p");
      note.textContent = `AI-generated · ${data.provider || provider} · ${data.model} · ${data.basis}. ${data.review_status || "Critique not recorded"}. Novelty is not established. Review every claim.`;
      box.append(note);
      for (const candidate of data.candidates) {
        const used = (data.sources || []).filter(
          s =>
            candidate.source_ids.includes(s.id) || candidate.prior_work?.source_ids.includes(s.id),
        );
        const card = document.createElement("article");
        card.className = "lab-evidence";
        card.innerHTML = `<h3>${esc(candidate.question)}</h3><p>${esc(candidate.motivation)}</p><p><strong>First experiment:</strong> ${esc(candidate.method)}</p><details><summary>Assumptions, feasibility &amp; source context</summary><p>${esc(candidate.gap)}</p><p>${esc(candidate.feasibility)}</p><p>${esc(candidate.next)}</p></details>`;
        const details = card.querySelector("details");
        if (candidate.prior_work)
          card.append(window.ScoutDiscovery.render(candidate.prior_work, data.sources || []));
        if (candidate.critique) {
          const review = document.createElement("details");
          review.className = "lab-critique";
          review.innerHTML = `<summary>Critique &amp; revisions · AI self-review</summary>${Object.entries(
            {
              changes: "What changed",
              ground_truth: "Ground truth",
              alignment: "Question–experiment alignment",
              remaining_concerns: "Still needs checking",
              scope_alignment: "Fit to your interest",
              technical_validity: "Technical coherence",
            },
          )
            .map(
              ([f, label]) =>
                `<p><strong>${label}:</strong> ${esc(candidate.critique[f] || "Not recorded by this server; update the backend for this check.")}</p>`,
            )
            .join(
              "",
            )}<p>This second pass uses the same model. It is not independent validation or a literature review.</p>`;
          card.append(review);
        }
        for (const source of used) {
          const a = document.createElement("a");
          a.href = safeUrl(source.url);
          a.textContent = `${source.id}: ${source.title} ↗`;
          a.target = "_blank";
          a.rel = "noopener noreferrer";
          const p = document.createElement("p");
          p.append(a);
          details.append(p);
        }
        if (!used.length) {
          const p = document.createElement("p");
          p.textContent = "No source attached to this candidate; general brainstorming only.";
          details.append(p);
        }
        const keep = document.createElement("button");
        keep.type = "button";
        keep.className = "desk-button";
        keep.textContent = "Develop this question";
        keep.onclick = () =>
          create({
            ...Object.fromEntries(
              ["question", "motivation", "gap", "hypothesis", "method", "feasibility", "next"].map(
                f => [f, candidate[f]],
              ),
            ),
            interest,
            prior: `AI draft · ${data.provider || provider} · ${data.model} · ${data.generated_at}. ${data.basis}. Prior work and novelty not verified.\n${candidate.prior_work ? window.ScoutDiscovery.summary(candidate.prior_work) + "\n" : ""}${
              candidate.critique
                ? Object.entries(candidate.critique)
                    .map(([k, v]) => `${k}: ${v}`)
                    .join("\n")
                : "Critique not recorded."
            }`,
            evidence: used.map(s => ({
              title: s.title,
              url: safeUrl(s.url),
              role: "Background",
              reviewed: discovery.find(p => p.url === s.url)?.reviewed === true,
              ...(discovery.some(p => p.url === s.url)
                ? {
                    paper: (() => {
                      const p = discovery.find(p => p.url === s.url);
                      return {
                        abstract: String(p.abstract || "").slice(0, 6000),
                        date: String(p.date || ""),
                        index: String(p.index || ""),
                        type: String(p.type || ""),
                        authors: (p.authors || []).join("; ").slice(0, 6000),
                        doi: String(p.doi || ""),
                        venue: String(p.venue || ""),
                      };
                    })(),
                  }
                : {}),
              note: "Selected excerpt supplied to AI; not proof of the proposed gap.\n" + s.excerpt,
            })),
          });
        card.append(keep);
        for (const [label, instruction] of [
          ["Narrow it", "Narrow this to a small feasible pilot"],
          ["Explain it", "Make this accessible and explain the key concepts"],
          ["Another angle", "Offer substantially different approaches"],
        ]) {
          const b = document.createElement("button");
          b.type = "button";
          b.className = "desk-button";
          b.textContent = label;
          b.onclick = () => generateQuestions(`${instruction}: ${candidate.question}`, provider);
          card.append(b);
        }
        box.append(card);
      }
      status(
        "Three AI-generated candidates ready. Choose one to save the drafted plan; no form-filling required.",
      );
      attempt.state = "succeeded";
      attempt.detail =
        "Three candidates returned. AI self-review is not independent validation. Earlier failures remain below their provider names.";
    } catch (error) {
      if (attempt) {
        attempt.state = "failed";
        attempt.detail = failureDiagnostic(error);
      }
      status(
        error.name === "TimeoutError"
          ? "The request timed out; it may still count toward usage. No automatic retry was made."
          : error.name === "TypeError" || error.name === "SyntaxError"
            ? "The private service connection failed or returned an unexpected response. Check the connection above before trying again. The request may still count toward usage; no automatic retry was made. Your saved questions are unchanged."
            : `${error.message}${provider === "gemini" && error.providerFailure ? " You may explicitly opt in to Groq under ‘Gemini unavailable? Use the backup’. Both providers share the daily cap." : ""} Your saved questions are unchanged.`,
      );
    } finally {
      generating = false;
      renderAttempts();
      window.ScoutDiscovery.sync(connected, false);
      $("lab-suggest").disabled = !connected || providers?.gemini === false;
      $("lab-backup").disabled = !connected || providers?.groq === false;
      if (window.ScoutLab.mode() === "hosted") await checkConnection();
    }
  }
  $("lab-suggest").onclick = () => generateQuestions();
  $("lab-backup").onclick = () => generateQuestions(lastRefinement, "groq");
  $("lab-export").onclick = () => {
    if (dirty && !save()) return;
    download(
      "frontier-signal-question-lab.json",
      JSON.stringify(
        {
          format: "scout-question-lab-v1",
          questions: rows.map(r => ({
            ...r,
            evidence: r.evidence.map(e => ({
              ...e,
              reviewed: window.ScoutNotebook?.status(e.url)
                ? window.ScoutNotebook.status(e.url) === "Reviewed"
                : e.reviewed,
            })),
          })),
        },
        null,
        2,
      ),
      "application/json",
    );
    status("Lab backup exported. Reading notebook backups are separate.");
  };
  $("lab-import").onchange = async e => {
    const file = e.target.files[0];
    if (!file) return;
    try {
      if (file.size > 5_000_000) throw Error("Backup exceeds 5 MB.");
      const data = JSON.parse(await file.text());
      if (data.format !== "scout-question-lab-v1") throw Error("Not a question-lab backup.");
      const incoming = validate(data.questions),
        ids = new Set(rows.map(r => r.id));
      const additions = incoming.filter(r => {
        if (ids.has(r.id)) return false;
        ids.add(r.id);
        return true;
      });
      if (
        !confirm(`Add ${additions.length} questions? Existing questions will not be overwritten.`)
      )
        return;
      if (persist([...rows, ...additions])) {
        list();
        status(`Added ${additions.length} questions; existing records were kept.`);
      }
    } catch (error) {
      status(`Import rejected: ${error.message}`);
    } finally {
      e.target.value = "";
    }
  };
  $("lab-brief").onclick = () => {
    if (!save()) return;
    const row = rows.find(r => r.id === active);
    const text = [
      "# Research question brief",
      "Working draft; novelty not established. Analyst notes, not verified findings.",
      ...fields.map(f => `## ${f}\n${row[f] || "Not recorded"}`),
      "## Evidence",
      "Comparison entries left as ‘Not assessed’ are unknown, not evidence of absence. Approved AI selections are exact passages from the submitted excerpt, not independent verification or a full-paper review.",
      ...row.evidence.map(
        e =>
          `${e.role}: ${e.title}\n${e.url}\n${(window.ScoutNotebook?.status(e.url) ? window.ScoutNotebook.status(e.url) === "Reviewed" : e.reviewed) ? "Reviewed by you" : "Not reviewed"}\n${e.note}\n${comparisonFields.map(f => `${f}: ${e.comparison[f] || "Not assessed"}`).join("\n")}\n${Object.entries(
            e.comparison_provenance || {},
          )
            .map(
              ([field, p]) =>
                `\n### ${field}: ${e.comparison[field] === p.text ? "AI-selected passage approved by you" : "Edited since approval; original approval retained below"}\nSource: ${p.source_title}\n${p.source_url}\nScope: selected excerpt only; not full-paper verification.\nProvider / model: ${p.provider} / ${p.model}\nEvidence format: ${p.evidence_version}\nApproved at: ${p.approved_at}\nApproved passages:\n${p.passages
                  .map(
                    passage =>
                      `[${passage.id}]\n${passage.text
                        .split("\n")
                        .map(line => `> ${line}`)
                        .join("\n")}`,
                  )
                  .join("\n\n")}\nOriginal selected source excerpt:\n${p.source_excerpt
                  .split("\n")
                  .map(line => `> ${line}`)
                  .join("\n")}`,
            )
            .join("\n")}`,
      ),
      "## Investigation notes (your interpretation)",
      `Unresolved checks: ${row.investigation.checks || "Not recorded"}`,
      `Limitations: ${row.investigation.limitations || "Not recorded"}`,
    ].join("\n\n");
    download("frontier-signal-research-question.md", text, "text/markdown");
  };
  window.ScoutQuestions = {
    list: () => structuredClone(rows),
    state: () => ({ locked, dirty, active }),
    open: id => {
      if (!rows.some(row => row.id === id) || !canLeave()) return false;
      open(id);
      location.hash = "questions";
      $("lab-editor").scrollIntoView({ block: "start" });
      return true;
    },
    approveComparison: (id, approvals, expectedEvidence) => {
      const row = rows.find(item => item.id === id);
      if (!row) return { ok: false, error: "This investigation is no longer available." };
      if (dirty && active === id)
        return {
          ok: false,
          error: "Save or cancel the unsaved Question Lab draft before approving comparisons.",
        };
      const investigationState = window.ScoutInvestigations?.state?.();
      if (investigationState?.dirty && investigationState.selected === id)
        return {
          ok: false,
          error:
            "Save or cancel the unsaved investigation assessment before approving comparisons.",
        };
      if (typeof expectedEvidence !== "string" || JSON.stringify(row.evidence) !== expectedEvidence)
        return {
          ok: false,
          error:
            "The attached evidence changed after this proposal opened. Reopen the approval review; nothing was overwritten.",
        };
      try {
        if (!Array.isArray(approvals) || !approvals.length || approvals.length > 700)
          throw Error("Choose at least one supported comparison field to approve.");
        const next = structuredClone(row);
        const selectedFields = new Set();
        const approvedAt = new Date().toISOString();
        for (const approval of approvals) {
          if (
            !approval ||
            typeof approval !== "object" ||
            !assistedComparisonFields.includes(approval.field) ||
            typeof approval.url !== "string" ||
            approval.url.length > 4000 ||
            (approval.allow_replace !== undefined && typeof approval.allow_replace !== "boolean")
          )
            throw Error("Unsupported comparison approval.");
          const key = comparisonUrl(approval.url);
          const matching = next.evidence.filter(evidence => comparisonUrl(evidence.url) === key);
          if (matching.length !== 1)
            throw Error(
              "Each approved source must match exactly one attachment in this investigation.",
            );
          const evidence = matching[0];
          const fieldKey = `${key}\n${approval.field}`;
          if (selectedFields.has(fieldKey))
            throw Error("The same comparison field cannot be approved twice in one save.");
          selectedFields.add(fieldKey);
          const provenance = comparisonProvenance({
            [approval.field]: {
              text: approval.text,
              source_url: evidence.url,
              source_title: approval.source_title,
              source_excerpt: approval.source_excerpt,
              passages: approval.passages,
              provider: approval.provider,
              model: approval.model,
              evidence_version: approval.evidence_version,
              approved_at: approvedAt,
              basis: "selected_excerpt",
            },
          });
          if (
            evidence.comparison[approval.field] &&
            evidence.comparison[approval.field] !== approval.text &&
            approval.allow_replace !== true
          )
            throw Error(
              "An existing comparison cell would be replaced. Explicitly approve replacement for that field first.",
            );
          evidence.comparison[approval.field] = approval.text;
          evidence.comparison_provenance = {
            ...evidence.comparison_provenance,
            ...provenance,
          };
        }
        if (!persist(rows.map(item => (item.id === id ? next : item))))
          return { ok: false, error: saveError };
        list();
        if (active === id) details(rows.find(item => item.id === id));
        return { ok: true };
      } catch (error) {
        return { ok: false, error: `Not saved: ${error.message}` };
      }
    },
    update: (id, changes) => {
      const row = rows.find(item => item.id === id);
      if (!row) return { ok: false, error: "This question is no longer available." };
      if (dirty && active === id)
        return {
          ok: false,
          error:
            "Save or close the unsaved Question Lab draft first. Your investigation edits are still on screen.",
        };
      if (
        !changes ||
        typeof changes !== "object" ||
        Object.keys(changes).some(k => !["investigation", "evidence"].includes(k))
      )
        return { ok: false, error: "Unsupported investigation update." };
      const next = { ...row, ...changes };
      if (!persist(rows.map(item => (item.id === id ? next : item))))
        return { ok: false, error: saveError };
      list();
      if (active === id) details(rows.find(item => item.id === id));
      return { ok: true };
    },
  };
  window.ScoutNotebook?.sync(rows);
  window.addEventListener("scout-review-changed", () => {
    const row = rows.find(r => r.id === active);
    if (row) details(row);
  });
  window.addEventListener("scout-open-question", event => {
    if (rows.some(r => r.id === event.detail) && canLeave()) open(event.detail);
  });
  window.addEventListener("scout-research-interest", event => {
    if (typeof event.detail !== "string" || !canLeave()) return;
    $("lab-federal-clear").click();
    $("lab-interest").value = event.detail.slice(0, 500);
    $("lab-consent").checked = false;
    $("lab-backup-consent").checked = false;
    lastRefinement = "";
    location.hash = "questions";
    status(
      "Research topic loaded. Select readings if useful, then consent and generate. Nothing has been sent to AI.",
    );
    $("lab-interest").focus();
  });
  window.addEventListener("scout-federal-interest", event => {
    const value = event.detail;
    if (!value || typeof value.interest !== "string" || !value.source || !canLeave()) return;
    try {
      federalSource = {
        title: String(value.source.title || "").slice(0, 1000),
        url: safeUrl(value.source.url).slice(0, 2000),
        excerpt: String(value.source.excerpt || "").slice(0, 2500),
      };
    } catch {
      status("The source link could not be staged.");
      return;
    }
    $("lab-interest").value = value.interest.slice(0, 500);
    $("lab-federal-source").replaceChildren();
    const a = document.createElement("a");
    a.href = federalSource.url;
    a.textContent = federalSource.title;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    $("lab-federal-source").append(a);
    $("lab-federal-excerpt").textContent =
      federalSource.excerpt ||
      "No substantive excerpt collected; only the title and URL would be sent.";
    $("lab-federal-context").hidden = false;
    $("lab-federal-include").checked = false;
    $("lab-consent").checked = false;
    $("lab-backup-consent").checked = false;
    for (const option of $("lab-ai-sources").options) option.selected = false;
    lastRefinement = "";
    location.hash = "questions";
    status(
      "Federal source staged for review. Nothing has been sent. Preview it, optionally include it, and consent before generating. Funding interest is not proof of a research gap.",
    );
    $("lab-interest").focus();
  });
  list();
  sources();
  checkConnection();
})();
