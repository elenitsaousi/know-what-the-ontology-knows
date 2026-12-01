// Benchmark-v2 additions to the Review tab (served by src.ui_v2; the frozen index.html is unchanged).
// Group review (a deleted root with all its questions, or an entailment pair), question edits,
// and navigation of the second-annotator sample. Non-v2 files behave exactly as before,
// except that rows without an ablation (entailment) no longer break the page.
"use strict";
(() => {
  const v2 = { info: {}, sampleOnly: false };
  const isV2 = () => /^benchmark-v2-/.test(state.review.file || "");
  const groupOf = (r) => r.root || r.split_group;
  const short = (t) => ({ unsupported_target: "target", supported_control: "control",
                          entailment_positive: "entail +", entailment_negative: "entail −" }[t] || t);

  const bar = document.createElement("div");
  bar.className = "bar";
  bar.hidden = true;
  bar.innerHTML = `<label>Root / pair <select id="v2-group" style="max-width: 60em"></select></label>
    <label><input type="checkbox" id="v2-sample"> sample questions only</label>
    <label><input type="checkbox" id="v2-mirror" checked> group decisions also apply to the other wording</label>
    <span id="v2-sample-count" class="muted"></span>`;
  $("r-body").before(bar);
  const panel = document.createElement("div");
  panel.id = "v2-panel";
  $("r-body").after(panel);

  async function loadInfo(fresh) {
    const file = state.review.file;
    if (!isV2()) return null;
    if (fresh || !v2.info[file]) v2.info[file] = await api("/api/v2/info?file=" + encodeURIComponent(file));
    return v2.info[file];
  }
  const sampleSet = () => new Set((v2.info[state.review.file] || {}).sample_ids || []);
  function allowed() {
    const d = state.review.data;
    if (!d) return [];
    const all = d.rows.map((_, i) => i);
    if (!(isV2() && v2.sampleOnly)) return all;
    const sample = sampleSet();
    return all.filter((i) => sample.has(d.rows[i].id));
  }
  const stale = (r, rv) => rv && (rv.question !== r.question || rv.decision === "unreviewed");
  const flagOf = (r) => ((v2.info[state.review.file] || {}).flags || {})[r.id];
  const done = (d, r) => d.reviews[r.id] && !stale(r, d.reviews[r.id]);

  firstOpen = function (from = 0) {
    const d = state.review.data, list = allowed();
    if (!d || !list.length) return 0;
    const start = list.findIndex((i) => i >= from);
    for (let k = 0; k < list.length; k++) {
      const i = list[((start < 0 ? 0 : start) + k) % list.length];
      if (!done(d, d.rows[i])) return i;
    }
    return list[0];
  };
  move = function (step) {
    const d = state.review.data, list = allowed();
    if (!d || !list.length) return;
    let position = list.indexOf(state.review.index);
    if (position < 0) position = 0;
    else position = Math.min(Math.max(position + step, 0), list.length - 1);
    state.review.index = list[position];
    hideReason();
    renderReview();
  };

  function groupOptions(d) {
    const groups = new Map();
    for (const r of d.rows) {
      const key = groupOf(r);
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(r);
    }
    const options = [];
    for (const [key, rows] of groups) {
      const head = rows.find((r) => r.role === "unsupported_target") || rows[0];
      const reviewed = rows.filter((r) => done(d, r)).length;
      const kind = head.template === "entailment" ? "pair" : head.stratum;
      options.push([key, `${reviewed === rows.length ? "✓" : "·"} ${head.ontology} ${head.lobe} · ${kind} · ${head.entity_label} (${reviewed}/${rows.length})`]);
    }
    return options;
  }

  function detail(r, rv) {
    const p = r.paraphrase, a = r.ablation;
    const sel = r.selection || {};
    return `
    <p class="review-q">${esc(r.question)}</p>
    <dl class="kv">
      ${r.question !== r.question_template ? `<dt>template wording</dt><dd>${esc(r.question_template)}</dd>` : ""}
      <dt>id</dt><dd class="mono">${esc(r.id)}${isV2() && sampleSet().has(r.id) ? ' · <span class="bad">in the 15% sample</span>' : ""}</dd>
      <dt>role</dt><dd>${esc(r.role)} · ${esc(r.template)} · ${esc(r.lobe)}${r.stratum ? " · " + esc(r.stratum) : ""}${r.split ? " · " + esc(r.split) : ""}</dd>
      <dt>entity</dt><dd>${r.entity_iris.map(iri).join(", ")} (${esc(r.entity_label)}${r.object_label ? " → " + esc(r.object_label) : ""})</dd>
      <dt>gold answer</dt><dd>${esc(r.gold_answer)}</dd>
      <dt>acceptable</dt><dd>${r.acceptable_answers.map((x) => esc(x.text) + (x.iri ? " " + iri(x.iri) : "")).join("<br>")}</dd>
      <dt>gold triples</dt><dd>${triples(r.gold_triples)}${(r.gold_triples || []).some((t) => t.entailed) ? '<span class="muted">entailed, not asserted</span>' : ""}</dd>
      <dt>support query</dt><dd><code>${esc(r.support_query)}</code></dd>
      <dt>supported</dt><dd>original ${yesno(r.support.original.supported)} · system's KB ${yesno(r.support.reduced.supported)} <span class="muted">(${esc(r.query_semantics)})</span></dd>
      ${a ? `<dt>ablation</dt><dd>${iri(a.root)} · subtree ${a.subtree_size} · collateral ${a.collateral_subjects} · residual id/phrase/word ${a.residual_identifier}/${a.residual_phrase}/${a.residual_word}</dd>`
          : `<dt>entailment</dt><dd>${esc(sel.rule)}${sel.distance ? " · asserted distance " + sel.distance : ""}${sel.sibling_of ? " · sibling of ancestor " + iri(sel.sibling_of) + " (distance " + sel.ancestor_distance + ")" : ""} · asked on the original ontology</dd>`}
      <dt>guessable</dt><dd>${r.guessable_from_name ? '<span class="bad">yes: answer is in the entity label</span>' : "no"}</dd>
      <dt>rephrasing</dt><dd>${p ? (p.accepted ? "accepted" : `<span class="bad">rejected (${esc(p.rejection_reasons.join("; "))})</span>: ${esc(p.candidate)}`) : "none"}</dd>
      ${(r.edits || []).length ? `<dt>edits</dt><dd>${r.edits.map((e) => `${esc(e.old)} → ${esc(e.new)} <span class="muted">${esc(e.edited_at)}${e.reason ? " · " + esc(e.reason) : ""}</span>`).join("<br>")}</dd>` : ""}
      <dt>flag</dt><dd>${flagOf(r) ? `<span class="bad">counterintuitive</span>${flagOf(r).note ? ": " + esc(flagOf(r).note) : ""} <span class="muted">${esc(flagOf(r).flagged_at)}</span>` : '<span class="muted">none</span>'}</dd>
      <dt>your review</dt><dd>${rv && rv.decision === "unreviewed" ? `<span class="muted">unreviewed</span> <span class="bad">${esc(rv.stale_reason || "")}${rv.previous_decision ? " (was " + esc(rv.previous_decision) + ")" : ""}</span>` : rv ? `${rv.decision === "accepted" ? '<span class="yes">accepted</span>' : '<span class="no">rejected</span>: ' + esc(rv.reason)} <span class="muted">${esc(rv.reviewed_at)}${rv.scope === "group" ? " · group decision" : ""}</span>${stale(r, rv) ? ` <span class="bad">stale: ${esc(rv.stale_reason || "the wording changed after this review")}${rv.previous_decision ? " (was " + esc(rv.previous_decision) + ")" : ""}</span>` : ""}` : '<span class="muted">unreviewed</span>'}</dd>
    </dl>`;
  }

  function groupPanel(d, r) {
    const key = groupOf(r);
    const rows = d.rows.filter((x) => groupOf(x) === key);
    const status = (x) => {
      const rv = d.reviews[x.id];
      if (!rv) return '<span class="muted">open</span>';
      if (stale(x, rv)) return '<span class="bad">stale</span>';
      return rv.decision === "accepted" ? '<span class="yes">accepted</span>' : `<span class="no" title="${esc(rv.reason)}">rejected</span>`;
    };
    const what = r.template === "entailment" ? "entailment pair" : "root";
    return `<h3>${what}: ${esc(rows[0].entity_label)} <span class="muted">(${rows.length} questions)</span></h3>
      <table><tbody>${rows.map((x) => `<tr data-id="${esc(x.id)}" style="cursor:pointer${x.id === r.id ? ";font-weight:600" : ""}">
        <td>${esc(short(x.role))}</td><td>${esc(x.template)}</td><td>${esc(x.question)}</td>
        <td class="muted">${esc(String(x.gold_answer).slice(0, 80))}</td><td>${status(x)}${flagOf(x) ? ' <span class="bad" title="counterintuitive">⚑</span>' : ""}</td></tr>`).join("")}</tbody></table>
      <div class="bar">
        <button type="button" id="v2-accept" class="primary">Accept ${what} (${rows.length} questions)</button>
        <input type="text" id="v2-reason" size="40" placeholder="reason (needed to reject)">
        <button type="button" id="v2-reject">Reject ${what}</button>
      </div>
      <div class="bar">
        <label>Edit this question <input type="text" id="v2-edit" size="90" value="${esc(r.question)}"></label>
        <input type="text" id="v2-edit-reason" size="24" placeholder="why (optional)">
        <button type="button" id="v2-edit-save">Save wording</button>
      </div>
      <div class="bar">
        <input type="text" id="v2-flag-note" size="60" placeholder="why it is counterintuitive (optional)">
        <button type="button" id="v2-flag">${flagOf(r) ? "Remove counterintuitive flag" : "Flag as counterintuitive"}</button>
        <span class="muted">gold stays the ontology's answer; flagged items are reported separately</span>
      </div>`;
  }

  async function refresh() {
    state.review.data = await getQuestions(state.review.file, true);
    await loadInfo(true);
    renderReview();
  }
  async function decideGroup(decision) {
    const r = state.review.data.rows[state.review.index];
    const reason = $("v2-reason").value.trim();
    if (decision === "rejected" && !reason) throw new Error("A rejection needs a short reason");
    await api("/api/v2/group-review", { file: state.review.file, group: groupOf(r), decision, reason,
                                        mirror: $("v2-mirror").checked });
    delete state.questions[state.review.file];
    await refresh();
  }
  async function toggleFlag() {
    const r = state.review.data.rows[state.review.index];
    await api("/api/v2/flag", { file: state.review.file, id: r.id, set: !flagOf(r), note: $("v2-flag-note").value });
    await loadInfo(true);
    renderReview();
  }
  async function saveEdit() {
    const r = state.review.data.rows[state.review.index];
    await api("/api/v2/edit", { file: state.review.file, id: r.id, question: $("v2-edit").value,
                                reason: $("v2-edit-reason").value });
    delete state.questions[state.review.file];
    await refresh();
  }

  renderReview = function () {
    const d = state.review.data;
    bar.hidden = !isV2();
    panel.innerHTML = "";
    if (!d || !d.rows.length) { $("r-body").innerHTML = '<p class="muted">No questions file.</p>'; $("r-progress").textContent = ""; return; }
    const reviewed = d.rows.filter((x) => done(d, x)).length;
    const accepted = d.rows.filter((x) => done(d, x) && d.reviews[x.id].decision === "accepted").length;
    $("r-progress").textContent = `${reviewed}/${d.rows.length} reviewed (${accepted} accepted, ${reviewed - accepted} rejected) · question ${state.review.index + 1} of ${d.rows.length} · saved to ${d.reviews_file}`;
    const r = d.rows[state.review.index], rv = d.reviews[r.id];
    $("r-body").innerHTML = detail(r, rv);
    if (!isV2()) return;
    fillSelect($("v2-group"), groupOptions(d), groupOf(r));
    const sample = sampleSet();
    const inSample = d.rows.filter((x) => sample.has(x.id));
    $("v2-sample-count").textContent = `sample: ${inSample.filter((x) => done(d, x)).length}/${inSample.length} reviewed`;
    panel.innerHTML = groupPanel(d, r);
    panel.querySelectorAll("tr[data-id]").forEach((tr) => {
      tr.onclick = () => { state.review.index = d.rows.findIndex((x) => x.id === tr.dataset.id); renderReview(); };
    });
    $("v2-accept").onclick = guard(() => decideGroup("accepted"));
    $("v2-reject").onclick = guard(() => decideGroup("rejected"));
    $("v2-edit-save").onclick = guard(saveEdit);
    $("v2-flag").onclick = guard(toggleFlag);
  };

  $("v2-group").onchange = () => {
    const d = state.review.data;
    state.review.index = Math.max(0, d.rows.findIndex((x) => groupOf(x) === $("v2-group").value));
    renderReview();
  };
  $("v2-sample").onchange = () => {
    v2.sampleOnly = $("v2-sample").checked;
    state.review.index = firstOpen(0);
    renderReview();
  };
  const previousLoad = loadReview;
  loadReview = async function (fresh) {
    const name = $("r-file").value;
    if (/^benchmark-v2-/.test(name || "")) { state.review.file = name; await loadInfo(fresh); }
    await previousLoad(fresh);
  };
  $("r-file").onchange = guard(() => loadReview());
})();
