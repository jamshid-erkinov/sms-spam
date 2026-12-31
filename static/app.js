const form = $("#form"), field = form.elements.text, screen_ = $("#screen");
let turn = 0, examples = [], shown = 0, last = null;
const safe = s => s.replace(/[&<>"]/g, c => `&#${c.charCodeAt()};`);

function draw() {
  if (!last) return;
  const { r, truth } = last;
  let html = "", at = 0;
  for (const w of r.words) { html += safe(r.text.slice(at, w.begin)) + `<mark>${safe(r.text.slice(w.begin, w.end))}</mark>`; at = w.end; }
  $("#text").innerHTML = html + safe(r.text.slice(at));
  screen_.className = "screen" + (r.spam ? " spam" : "");
  $("#folder").textContent = t(r.spam ? "bin" : "inbox");
  $("#answer").textContent = t(r.spam ? "spam" : "good");
  $("#truth").textContent = truth === undefined ? "" : t((truth === 1) === r.spam ? "true" : truth ? "missed" : "wrong");
}

async function check(text, truth) {
  const mine = ++turn;
  let r;
  try { r = await api("api/predict", { text }); } catch (e) { $("#answer").textContent = problem(e); return; }
  if (mine !== turn) return;
  last = { r, truth };
  draw();
  void screen_.offsetWidth; screen_.classList.add("new");
}

form.onsubmit = e => { e.preventDefault(); if (field.value.trim()) { form.hidden = true; check(field.value.trim()); } };
$("#own").onclick = () => { form.hidden = !form.hidden; if (!form.hidden) field.focus(); };
$("#next").onclick = () => { form.hidden = true; shown = (shown + 1) % examples.length; check(examples[shown].text, examples[shown].spam); };
start(report => {
  if (last) return draw();
  examples = report.examples;
  check(examples[0].text, examples[0].spam);
});
