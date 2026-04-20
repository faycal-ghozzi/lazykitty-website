const proto = location.protocol === "https:" ? "wss:" : "ws:";
const ws = new WebSocket(proto + "//" + location.host + "/_lk_ws");

ws.onopen = () => {
  ws.send(JSON.stringify({ type: "render", route: location.pathname }));
};

ws.onmessage = (ev) => {
  const msg = JSON.parse(ev.data);

  if (msg.type === "tree") {
    // Handle dev error node at top of tree
    if (msg.tree?.type === "dev_error") {
      showDevError(msg.tree.message, msg.tree.traceback);
      return;
    }

    hideDevError();
    applyGlobalFont(msg.tree);

    if (msg.tree?.pageTitle) {
      document.title = msg.tree.pageTitle;
    }

    const next = document.createElement("div");
    next.id = "app";
    next.innerHTML = render(msg.tree);

    morphdom(document.getElementById("app"), next, {
      onBeforeElUpdated(from) {
        // Don't clobber focused inputs — the user is actively typing
        return !(from === document.activeElement && (
          from.tagName === "INPUT" ||
          from.tagName === "TEXTAREA" ||
          from.tagName === "SELECT"
        ));
      },
    });

    // Re-apply any active table sort/search/pagination state after the DOM update
    if (typeof lkTableRestore === "function") lkTableRestore();
  }
};

function applyGlobalFont(tree) {
  if (tree?.globalFont) {
    document.body.style.fontFamily = tree.globalFont;
  }
}

function render(node) {
  if (!node) return "";
  const renderers = globalThis.LazyKittyRenderers || {};
  const renderer = renderers[node.type];
  if (renderer) {
    return renderer(node, render);
  }
  if (node.children && Array.isArray(node.children)) {
    return node.children.map(render).join("");
  }
  return "";
}

function trigger(id, value) {
  ws.send(JSON.stringify({ event: id, value }));
}

// Ensure inline handlers can call trigger(...)
globalThis.trigger = trigger;

// ── Dev error overlay ────────────────────────────────────────
function showDevError(message, tb) {
  let overlay = document.getElementById("_lk_dev_error");
  if (!overlay) {
    overlay = document.createElement("div");
    overlay.id = "_lk_dev_error";
    overlay.style.cssText = [
      "position:fixed;inset:0;z-index:9999;",
      "background:rgba(15,15,15,0.96);color:#f87171;",
      "font-family:monospace;font-size:14px;",
      "display:flex;flex-direction:column;",
      "padding:32px;box-sizing:border-box;overflow:auto;",
    ].join("");
    document.body.appendChild(overlay);
  }
  const esc = (s) => String(s ?? "").replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
  overlay.innerHTML = `
    <div style="font-size:18px;font-weight:700;margin-bottom:16px;color:#fca5a5;">
      ⚠ Render Error
    </div>
    <div style="margin-bottom:16px;color:#fca5a5;">${esc(message)}</div>
    <pre style="background:#1c1c1c;padding:16px;border-radius:8px;overflow:auto;color:#d1d5db;font-size:13px;line-height:1.6;">${esc(tb)}</pre>
  `;
}

function hideDevError() {
  const el = document.getElementById("_lk_dev_error");
  if (el) el.remove();
}
