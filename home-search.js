// Homepage search uses the same loader and ranking rules as the navbar.
import { resultsPageHref, tierOf } from "./search-rank.js";
import { searchLoader } from "./search-data.js";

const form = document.getElementById("home-search");
const input = document.getElementById("home-search-q");
const list = document.getElementById("home-search-results");
const note = document.getElementById("home-search-note");

if (form && input && list && note) {
  note.setAttribute("role", "status");
  note.setAttribute("aria-live", "polite");
  note.setAttribute("aria-atomic", "true");
  const desktop = window.matchMedia("(min-width: 992px)");
  const loader = searchLoader(new URL("./", location.href));
  let shown = [];
  let selected = 0;
  let timer = 0;
  let revision = 0;

  function kindOf(href) {
    const path = String(href || "").split("#")[0].replace(/^\//, "");
    if (path.startsWith("labs/")) return "Laboratory";
    if (path.startsWith("questions/")) return "Question";
    if (path.startsWith("reference/")) return "Reference";
    const tier = tierOf(href);
    if (tier === 0) return "Article";
    if (tier === 1) return "Chapter";
    if (tier === 3) return "Figure";
    return "Page";
  }

  function setExpanded(open) {
    input.setAttribute("aria-expanded", open ? "true" : "false");
    list.hidden = !open;
  }

  function choose(index) {
    selected = index;
    const options = list.querySelectorAll("[role='option']");
    options.forEach((option, i) => {
      const on = i === selected;
      option.setAttribute("aria-selected", on ? "true" : "false");
      option.classList.toggle("is-selected", on);
      if (on) option.scrollIntoView({ block: "nearest" });
    });
  }

  const hint = "Results appear as you type. Press Enter for a results page.";

  function goToResults() {
    const q = input.value.trim();
    if (!q) return;
    window.location.href = resultsPageHref(q);
  }

  function render(query, hits) {
    const q = query.trim();
    list.innerHTML = "";
    shown = [];
    selected = 0;
    if (!q) {
      note.textContent = hint;
      setExpanded(false);
      return;
    }
    shown = hits.slice(0, 8);
    if (!shown.length) {
      note.textContent = "No pages match.";
      setExpanded(false);
      return;
    }
    note.textContent = shown.length + (shown.length === 1 ? " result." : " results.");
    shown.forEach((doc, i) => {
      const item = document.createElement("li");
      item.className = "home-search-result";
      item.setAttribute("role", "option");
      item.id = "home-search-result-" + i;
      item.setAttribute("aria-selected", i === 0 ? "true" : "false");
      if (i === 0) item.classList.add("is-selected");
      const link = document.createElement("a");
      link.href = doc.href;
      link.textContent = doc.title || doc.href;
      const kind = document.createElement("span");
      kind.className = "search-kind";
      kind.textContent = kindOf(doc.href);
      item.append(link, kind);
      item.addEventListener("mousemove", () => choose(i));
      list.appendChild(item);
    });
    input.setAttribute("aria-activedescendant", "home-search-result-0");
    setExpanded(true);
  }

  function schedule() {
    window.clearTimeout(timer);
    const ticket = ++revision;
    const query = input.value;
    if (!query.trim()) {
      render(query, []);
      return;
    }
    timer = window.setTimeout(async () => {
      try {
        const { hits } = await loader.search(query, null, (initial) => {
          if (ticket === revision && initial.length) render(query, initial);
        });
        if (ticket === revision) render(query, hits);
      } catch {
        if (ticket !== revision) return;
        note.textContent = "The search index is not available.";
        setExpanded(false);
      }
    }, 40);
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    goToResults();
  });

  input.addEventListener("input", schedule);
  input.addEventListener("keydown", (event) => {
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      if (!shown.length) return;
      event.preventDefault();
      const next = event.key === "ArrowDown"
        ? Math.min(shown.length - 1, selected + 1)
        : Math.max(0, selected - 1);
      choose(next);
      input.setAttribute("aria-activedescendant", "home-search-result-" + next);
    } else if (event.key === "Enter") {
      // An input method uses Enter to commit composed text. keyCode 229 is the
      // composition signal some browsers send without isComposing.
      if (event.isComposing || event.keyCode === 229) return;
      event.preventDefault();
      goToResults();
    } else if (event.key === "Escape") {
      setExpanded(false);
      note.textContent = "";
    }
  });

  if (desktop.matches) input.focus();
  note.textContent = hint;
}
