const state = {
  flows: [],
  selectedId: null,
  selectedFlow: null,
  paused: false,
  queued: [],
  filter: "",
  bodyViews: {
    requestHeaders: "json",
    requestBody: "json",
    responseHeaders: "json",
    responseBody: "json",
  },
  showSecrets: false,
};

const elements = {
  flows: document.querySelector("#flows"),
  empty: document.querySelector("#empty"),
  count: document.querySelector("#count"),
  search: document.querySelector("#search"),
  hostFilter: document.querySelector("#hostFilter"),
  pause: document.querySelector("#pause"),
  clear: document.querySelector("#clear"),
  dot: document.querySelector("#connectionDot"),
  connection: document.querySelector("#connectionText"),
  detail: document.querySelector("#detail"),
  detailEmpty: document.querySelector("#detailEmpty"),
};

function formatBytes(value) {
  if (!value) return "0 B";
  if (value < 1024) return `${value} B`;
  if (value < 1024 * 1024) return `${(value / 1024).toFixed(1)} KB`;
  return `${(value / 1024 / 1024).toFixed(1)} MB`;
}

function statusClass(status) {
  if (!status) return "failed";
  if (status >= 500) return "server-error";
  if (status >= 400) return "client-error";
  if (status >= 300) return "redirect";
  return "success";
}

function matches(flow) {
  const search = elements.search.value.trim().toLowerCase();
  const haystack = JSON.stringify(flow).toLowerCase();
  if (search && !haystack.includes(search)) return false;
  const host = (elements.hostFilter?.value || "").trim().toLowerCase();
  if (host && !(flow.host || "").toLowerCase().includes(host)) return false;
  if (!state.filter) return true;
  if (state.filter === "https") return String(flow.url || "").startsWith("https:");
  if (state.filter === "http") return String(flow.url || "").startsWith("http:");
  if (state.filter === "2xx") return flow.status >= 200 && flow.status < 300;
  if (state.filter === "4xx") return flow.status >= 400 && flow.status < 500;
  if (state.filter === "5xx") return flow.status >= 500;
  return haystack.includes(state.filter.toLowerCase());
}

function render() {
  const visible = state.flows.filter(matches);
  elements.flows.replaceChildren();
  elements.empty.hidden = visible.length > 0;
  elements.count.textContent = `${visible.length} / ${state.flows.length} requests`;

  for (const flow of visible) {
    const row = document.createElement("tr");
    row.dataset.id = flow.id;
    if (flow.id === state.selectedId) row.classList.add("selected");
    row.addEventListener("click", () => selectFlow(flow.id));

    const time = new Date(flow.timestamp).toLocaleTimeString();
    const cells = [
      time,
      flow.method,
      String(flow.status || "ERR"),
      flow.kind,
      `${flow.host}${flow.path}`,
      formatBytes(flow.responseBytes),
      `${flow.durationMs} ms`,
    ];
    cells.forEach((value, index) => {
      const cell = document.createElement("td");
      cell.textContent = value;
      if (index === 1) cell.className = "method";
      if (index === 2) cell.className = `status ${statusClass(flow.status)}`;
      if (index === 4) {
        cell.className = "url-cell";
        cell.title = flow.url;
      }
      row.appendChild(cell);
    });
    elements.flows.appendChild(row);
  }
}

function setText(id, value) {
  document.querySelector(`#${id}`).textContent = value ?? "—";
}

function pretty(value) {
  if (!value || (typeof value === "object" && Object.keys(value).length === 0)) return "—";
  return typeof value === "string" ? value : JSON.stringify(value, null, 2);
}

function headersText(headers, mode) {
  if (!headers || Object.keys(headers).length === 0) return "—";
  if (mode === "raw") {
    return Object.entries(headers).map(([name, value]) => `${name}: ${value}`).join("\n");
  }
  return JSON.stringify(headers, null, 2);
}

function renderHeaders(target, headers) {
  setText(target, headersText(headers, state.bodyViews[target]));
}

function bodyAsJson(value, flow, target) {
  const raw = typeof value === "string" ? value : JSON.stringify(value);
  try {
    return JSON.parse(raw);
  } catch {
    // Continue with explicit representations for non-JSON media formats.
  }

  if (target === "responseBody" && flow.kind === "manifest") {
    const lines = raw.split(/\r?\n/).filter((line) => line.length > 0);
    return {
      format: "hls-manifest",
      lineCount: lines.length,
      directives: lines.filter((line) => line.startsWith("#")),
      resources: lines.filter((line) => !line.startsWith("#")),
    };
  }

  if (target === "responseBody" && flow.kind === "segment") {
    const header = raw.match(
      /^\[binary preview: (\d+) of (\d+) bytes, base64\]\n([\s\S]*?)(?:\n…\[truncated\])?$/,
    );
    if (header) {
      return {
        format: "encrypted-binary",
        encoding: "base64",
        capturedBytes: Number(header[1]),
        totalBytes: Number(header[2]),
        truncated: Number(header[1]) < Number(header[2]),
        data: header[3],
      };
    }
  }

  return { format: "text", value: raw };
}

function bodyText(value, mode, flow, target) {
  if (value === null || value === undefined || value === "") return "—";
  const raw = typeof value === "string" ? value : JSON.stringify(value);
  if (mode === "raw") return raw;
  return JSON.stringify(bodyAsJson(value, flow, target), null, 2);
}

function renderBody(target, value, flow) {
  setText(target, bodyText(value, state.bodyViews[target], flow, target));
}

function currentFlow() {
  if (state.selectedFlow && state.selectedFlow.id === state.selectedId) return state.selectedFlow;
  return state.flows.find((item) => item.id === state.selectedId) || null;
}

function selectFlow(id) {
  state.selectedId = id;
  const flow = state.flows.find((item) => item.id === id);
  if (!flow) return;
  state.selectedFlow = flow;
  elements.detail.hidden = false;
  elements.detailEmpty.hidden = true;
  setText("detailMethod", flow.method);
  setText("detailStatus", flow.status || "ERR");
  document.querySelector("#detailStatus").className = `status ${statusClass(flow.status)}`;
  setText("detailUrl", flow.url);
  setText("detailKind", flow.kind);
  setText("detailDuration", `${flow.durationMs} ms`);
  setText("detailSize", formatBytes(flow.responseBytes));
  renderHeaders("requestHeaders", flow.request?.headers);
  renderBody("requestBody", flow.request?.body, flow);
  renderHeaders("responseHeaders", flow.response?.headers);
  renderBody("responseBody", flow.response?.body, flow);
  setText("error", pretty(flow.error));
  document.querySelector("#errorTitle").hidden = !flow.error;
  document.querySelector("#error").hidden = !flow.error;
  render();
}

function addFlow(flow) {
  const existing = state.flows.findIndex((item) => item.id === flow.id);
  if (existing >= 0) state.flows.splice(existing, 1);
  state.flows.unshift(flow);
  state.flows = state.flows.slice(0, 500);
  if (flow.id === state.selectedId) state.selectedFlow = flow;
}

function connect() {
  const protocol = location.protocol === "https:" ? "wss" : "ws";
  const socket = new WebSocket(`${protocol}://${location.host}/ws/flows`);
  let keepAlive;

  socket.addEventListener("open", () => {
    elements.dot.classList.add("online");
    elements.connection.textContent = "Live";
    keepAlive = setInterval(() => socket.send("ping"), 20000);
  });
  socket.addEventListener("message", (event) => {
    const message = JSON.parse(event.data);
    if (message.type === "snapshot") {
      state.flows = message.flows;
      if (state.selectedId) {
        state.selectedFlow = state.flows.find((item) => item.id === state.selectedId) || state.selectedFlow;
      }
    } else if (message.type === "flow") {
      const flow = state.showSecrets && message.revealed ? message.revealed : message.flow;
      if (state.paused) state.queued.push(flow);
      else addFlow(flow);
    } else if (message.type === "clear") {
      state.flows = [];
      state.selectedId = null;
      state.selectedFlow = null;
      elements.detail.hidden = true;
      elements.detailEmpty.hidden = false;
    }
    render();
  });
  socket.addEventListener("close", () => {
    clearInterval(keepAlive);
    elements.dot.classList.remove("online");
    elements.connection.textContent = "Reconnecting…";
    setTimeout(connect, 1500);
  });
}

elements.search.addEventListener("input", render);
elements.hostFilter.addEventListener("input", render);
elements.pause.addEventListener("click", () => {
  state.paused = !state.paused;
  elements.pause.textContent = state.paused ? `Resume (${state.queued.length})` : "Pause";
  elements.pause.classList.toggle("active", state.paused);
  if (!state.paused) {
    state.queued.reverse().forEach(addFlow);
    state.queued = [];
    render();
  }
});
elements.clear.addEventListener("click", async () => {
  await fetch("/api/flows", { method: "DELETE" });
  state.selectedId = null;
  state.selectedFlow = null;
  elements.detail.hidden = true;
  elements.detailEmpty.hidden = false;
});
document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    document.querySelectorAll(".chip").forEach((item) => item.classList.remove("active"));
    chip.classList.add("active");
    state.filter = chip.dataset.filter;
    render();
  });
});
document.querySelectorAll(".body-view").forEach((button) => {
  button.addEventListener("click", () => {
    const target = button.dataset.target;
    state.bodyViews[target] = button.dataset.mode;
    document.querySelectorAll(`.body-view[data-target="${target}"]`).forEach((item) => {
      item.classList.toggle("active", item === button);
    });
    if (state.selectedId) selectFlow(state.selectedId);
  });
});

async function enableProTools() {
  try {
    const response = await fetch("/api/edition");
    if (!response.ok) return;
    const payload = await response.json();
    if (!payload.pro) return;
    document.querySelector("#editionLabel").textContent = "Pro · Apache-2.0";
    document.querySelector("#proTools").hidden = false;
    document.querySelector("#proDetailTools").hidden = false;
    document.querySelector("#exportHar").addEventListener("click", () => {
      window.location.href = "/api/pro/har";
    });
    document.querySelector("#saveSession").addEventListener("click", async () => {
      const saved = await fetch("/api/pro/session", { method: "POST" });
      const body = await saved.json();
      window.alert(saved.ok ? `Saved ${body.path}` : body.detail || "Save failed");
    });
    document.querySelector("#sessionFile").addEventListener("change", async (event) => {
      const file = event.target.files && event.target.files[0];
      if (!file) return;
      const text = await file.text();
      const opened = await fetch("/api/pro/session", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: text,
      });
      if (opened.ok) {
        const snapshot = await fetch("/api/flows");
        state.flows = (await snapshot.json()).flows;
        render();
      }
    });
    document.querySelector("#replayRequest").addEventListener("click", async () => {
      if (!state.selectedId) return;
      const replayed = await fetch(`/api/pro/replay/${state.selectedId}`, { method: "POST" });
      const body = await replayed.json();
      window.alert(replayed.ok ? `Replay status ${body.status}` : body.detail || "Replay failed");
    });
    document.querySelector("#saveFilter").addEventListener("click", async () => {
      const name = window.prompt("Filter name");
      if (!name) return;
      await fetch("/api/pro/filters", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, query: elements.search.value, filter: state.filter }),
      });
      await loadSavedFilters();
    });
    await loadSavedFilters();
  } catch {
    // Community stays usable if the Pro probe fails.
  }
}

async function loadSavedFilters() {
  const response = await fetch("/api/pro/filters");
  if (!response.ok) return;
  const payload = await response.json();
  const host = document.querySelector("#savedFilters");
  host.replaceChildren();
  for (const item of payload.filters || []) {
    const chip = document.createElement("button");
    chip.className = "chip";
    chip.type = "button";
    chip.textContent = item.name;
    chip.addEventListener("click", () => {
      elements.search.value = item.query || "";
      state.filter = item.filter || "";
      render();
    });
    host.appendChild(chip);
  }
}

function jsonForCopy(id) {
  const node = document.querySelector(`#${id}`);
  const flow = currentFlow();
  if (!flow) return "";
  if (id === "requestHeaders") return headersText(flow.request?.headers, state.bodyViews.requestHeaders);
  if (id === "responseHeaders") return headersText(flow.response?.headers, state.bodyViews.responseHeaders);
  if (id === "requestBody") return bodyText(flow.request?.body, state.bodyViews.requestBody, flow, "requestBody");
  if (id === "responseBody") return bodyText(flow.response?.body, state.bodyViews.responseBody, flow, "responseBody");
  return node ? node.textContent : "";
}

function showToast(message) {
  const toast = document.querySelector("#toast");
  if (!toast) return;
  toast.textContent = message;
  toast.hidden = false;
  clearTimeout(showToast.timer);
  showToast.timer = setTimeout(() => {
    toast.hidden = true;
  }, 1600);
}

function copyTextSync(value) {
  const area = document.createElement("textarea");
  area.value = value;
  area.style.position = "fixed";
  area.style.top = "0";
  area.style.left = "0";
  area.style.opacity = "0";
  document.body.appendChild(area);
  area.focus();
  area.select();
  const copied = document.execCommand("copy");
  area.remove();
  return copied;
}

async function copyText(text, button) {
  const value = text || "";
  let copied = copyTextSync(value);
  if (!copied) {
    try {
      await navigator.clipboard.writeText(value);
      copied = true;
    } catch {
      copied = false;
    }
  }
  if (copied) {
    showToast("Copied to clipboard");
  } else {
    const fallback = document.querySelector("#copyFallback");
    const area = document.querySelector("#copyFallbackText");
    if (fallback && area) {
      area.value = value;
      fallback.hidden = false;
      area.focus();
      area.select();
    }
    showToast("Copy the selected text");
  }
  if (!button || !copied) return;
  button.classList.add("copied");
  setTimeout(() => button.classList.remove("copied"), 1200);
}

document.querySelector("#copyFallbackClose")?.addEventListener("click", () => {
  document.querySelector("#copyFallback").hidden = true;
});

function shellQuote(value) {
  return `'${String(value).replace(/'/g, `'\\''`)}'`;
}

function toCurl(flow) {
  const proxyPort = window.ARAVEN_PROXY_PORT || 8888;
  const parts = [`curl -s -x http://127.0.0.1:${proxyPort} -X ${flow.method || "GET"} ${shellQuote(flow.url || "")}`];
  const headers = flow.request?.headers || {};
  for (const [name, value] of Object.entries(headers)) {
    parts.push(`-H ${shellQuote(`${name}: ${value}`)}`);
  }
  if (flow.request?.body) {
    parts.push(`--data-raw ${shellQuote(flow.request.body)}`);
  }
  return parts.join(" \\\n  ");
}

async function loadSettings() {
  const response = await fetch("/api/settings");
  if (!response.ok) return;
  const payload = await response.json();
  state.showSecrets = Boolean(payload.showSecrets);
}

document.querySelector("#detail")?.addEventListener("click", async (event) => {
  const copyButton = event.target.closest(".copy-btn");
  if (copyButton) {
    event.stopPropagation();
    const payload = jsonForCopy(copyButton.dataset.copy);
    if (!payload) {
      showToast("Select a request first");
      return;
    }
    await copyText(payload, copyButton);
    return;
  }
  if (event.target.closest("#copyCurl")) {
    const flow = currentFlow();
    if (!flow) {
      showToast("Select a request first");
      return;
    }
    await copyText(toCurl(flow), document.querySelector("#copyCurl"));
  }
});
render();
loadSettings().then(() => {
  connect();
  enableProTools();
});
