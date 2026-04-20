(function (global) {
  const shared = global.LazyKittyShared || {};
  const escapeHtml = shared.escapeHtml || ((v) => String(v ?? ""));
  const htmlAttrs = shared.htmlAttrs || (() => "");
  const styleAttr = shared.styleAttr || ((_node, c) => c ? ` style="${c}"` : "");

  const renderers = {};

  // ── Table sort / search / pagination state (keyed by tId) ────
  const tableStates = {};

  function tblState(tId, defaults) {
    if (!tableStates[tId]) {
      tableStates[tId] = {
        search: "",
        sortKey: null,
        sortDir: "asc",
        page: 1,
        perPage: (defaults && defaults.perPage) || 10,
      };
    }
    return tableStates[tId];
  }

  function tblSortSymbol(s, key) {
    if (s.sortKey !== key) return "⇅";
    return s.sortDir === "asc" ? "▲" : "▼";
  }

  function tblBuildBody(tId, rows, actionRows, cols, striped) {
    const s = tblState(tId);
    const hasActions = actionRows.length > 0 && (actionRows[0]?.length ?? 0) > 0;

    // Filter
    let indices = rows.map((_, i) => i);
    if (s.search) {
      const term = s.search.toLowerCase();
      indices = indices.filter((i) =>
        Object.values(rows[i]).some((v) => String(v ?? "").toLowerCase().includes(term))
      );
    }

    // Sort
    if (s.sortKey) {
      const key = s.sortKey;
      const dir = s.sortDir;
      indices.sort((a, b) => {
        const va = String(rows[a][key] ?? "").toLowerCase();
        const vb = String(rows[b][key] ?? "").toLowerCase();
        return dir === "asc"
          ? va.localeCompare(vb, undefined, { numeric: true })
          : vb.localeCompare(va, undefined, { numeric: true });
      });
    }

    const totalFiltered = indices.length;

    // Paginate — clamp page to valid range
    const perPage = s.perPage;
    const totalPages = Math.max(1, Math.ceil(totalFiltered / perPage));
    s.page = Math.max(1, Math.min(s.page, totalPages));
    const start = (s.page - 1) * perPage;
    const pageIndices = indices.slice(start, start + perPage);

    const bodyHtml = pageIndices.map((ri, i) => {
      const row = rows[ri];
      const cells = cols.map((col) => `<td>${escapeHtml(String(row[col.key] ?? ""))}</td>`).join("");
      const acts = (actionRows[ri] || [])
        .map((a) => {
          const s2 = a.style ? ` style="${a.style}"` : "";
          return `<button class="lc-btn lc-btn--sm"${s2} onclick="trigger(${a.id})">${escapeHtml(a.label)}</button>`;
        })
        .join(" ");
      const actionCell = hasActions ? `<td class="lc-table__actions">${acts}</td>` : "";
      const altClass = striped && i % 2 === 1 ? " lc-table__row--alt" : "";
      return `<tr class="lc-table__row${altClass}">${cells}${actionCell}</tr>`;
    }).join("");

    return { bodyHtml, totalFiltered };
  }

  function tblBuildFooter(tId, totalFiltered) {
    const s = tblState(tId);
    const perPage = s.perPage;
    const totalPages = Math.max(1, Math.ceil(totalFiltered / perPage));
    const page = s.page;
    const from = totalFiltered === 0 ? 0 : (page - 1) * perPage + 1;
    const to = Math.min(page * perPage, totalFiltered);

    // Windowed page numbers (max ~7 buttons)
    const pageNums = [];
    if (totalPages <= 7) {
      for (let p = 1; p <= totalPages; p++) pageNums.push(p);
    } else {
      pageNums.push(1);
      if (page > 3) pageNums.push("…");
      for (let p = Math.max(2, page - 1); p <= Math.min(totalPages - 1, page + 1); p++) {
        pageNums.push(p);
      }
      if (page < totalPages - 2) pageNums.push("…");
      pageNums.push(totalPages);
    }

    const pageButtons = pageNums
      .map((p) => {
        if (p === "…") return `<span class="lc-page-ellipsis">…</span>`;
        const isActive = p === page;
        return `<button class="lc-page-btn${isActive ? " lc-page-btn--active" : ""}" onclick="lkTablePage('${tId}', ${p})"${isActive ? " disabled" : ""}>${p}</button>`;
      })
      .join("");

    const perPageOpts = [10, 25, 50, 100]
      .map((n) => `<option value="${n}"${n === perPage ? " selected" : ""}>${n}</option>`)
      .join("");

    return `
      <span class="lc-table-info">${from}–${to} of ${totalFiltered}</span>
      <div class="lc-pagination">
        <button class="lc-page-btn" onclick="lkTablePage('${tId}', ${page - 1})"${page <= 1 ? " disabled" : ""}>&#8249;</button>
        ${pageButtons}
        <button class="lc-page-btn" onclick="lkTablePage('${tId}', ${page + 1})"${page >= totalPages ? " disabled" : ""}>&#8250;</button>
      </div>
      <label class="lc-per-page">Rows <select onchange="lkTablePerPage('${tId}', +this.value)">${perPageOpts}</select></label>
    `;
  }

  function tblRebuild(tId) {
    const el = document.getElementById(tId);
    if (!el) return;
    const rows = JSON.parse(el.dataset.lkRows || "[]");
    const actionRows = JSON.parse(el.dataset.lkActionRows || "[]");
    const cols = JSON.parse(el.dataset.lkCols || "[]");
    const striped = el.dataset.lkStriped === "true";
    const { bodyHtml, totalFiltered } = tblBuildBody(tId, rows, actionRows, cols, striped);
    const tbody = document.getElementById(`${tId}-body`);
    if (tbody) tbody.innerHTML = bodyHtml;
    const footer = document.getElementById(`${tId}-footer`);
    if (footer) footer.innerHTML = tblBuildFooter(tId, totalFiltered);
    const s = tblState(tId);
    el.querySelectorAll("th[data-lk-col]").forEach((th) => {
      const key = th.dataset.lkCol;
      const ind = th.querySelector(".lc-th-sort");
      if (ind) ind.textContent = tblSortSymbol(s, key);
      th.classList.toggle("lc-table__th--active", s.sortKey === key);
    });
  }

  // Called from runtime.js after every morphdom update
  globalThis.lkTableRestore = function () {
    Object.keys(tableStates).forEach((tId) => {
      const s = tableStates[tId];
      if (!s.search && !s.sortKey && s.page === 1) return;
      tblRebuild(tId);
    });
  };

  globalThis.lkTableSearch = function (tId, value) {
    tblState(tId).search = value;
    tblState(tId).page = 1;
    tblRebuild(tId);
  };

  globalThis.lkTableSort = function (tId, key) {
    const s = tblState(tId);
    if (s.sortKey === key) {
      s.sortDir = s.sortDir === "asc" ? "desc" : "asc";
    } else {
      s.sortKey = key;
      s.sortDir = "asc";
    }
    tblRebuild(tId);
  };

  globalThis.lkTablePage = function (tId, page) {
    tblState(tId).page = page;
    tblRebuild(tId);
  };

  globalThis.lkTablePerPage = function (tId, n) {
    const s = tblState(tId);
    s.perPage = n;
    s.page = 1;
    tblRebuild(tId);
  };

  renderers.table = function (node) {
    const tId = node.htmlId || `lk-tbl-${node.tableId}`;
    const columns = node.columns || [];
    const rows = node.rows || [];
    const actionRows = node.actionRows || [];
    const hasActions = actionRows.length > 0 && (actionRows[0]?.length ?? 0) > 0;
    const s = tblState(tId, { perPage: node.perPage || 10 });

    const searchHtml = node.searchable
      ? `<div class="lc-table-search-bar">
           <input class="lc-table-search" placeholder="Search…" value="${escapeHtml(s.search)}" oninput="lkTableSearch('${tId}', this.value)">
         </div>`
      : "";

    const headers = columns
      .map((col) => {
        if (!node.sortable) return `<th>${escapeHtml(col.label ?? "")}</th>`;
        const isActive = s.sortKey === col.key;
        const sym = tblSortSymbol(s, col.key);
        return `<th class="lc-table__th--sortable${isActive ? " lc-table__th--active" : ""}" data-lk-col="${col.key}" onclick="lkTableSort('${tId}', '${col.key}')"><span class="lc-th-label">${escapeHtml(col.label ?? "")}</span><span class="lc-th-sort">${sym}</span></th>`;
      })
      .join("") + (hasActions ? `<th>Actions</th>` : "");

    const dataAttrs = `data-lk-rows="${escapeHtml(JSON.stringify(rows))}" data-lk-action-rows="${escapeHtml(JSON.stringify(actionRows))}" data-lk-cols="${escapeHtml(JSON.stringify(columns))}" data-lk-striped="${node.striped}"`;

    const { bodyHtml, totalFiltered } = tblBuildBody(tId, rows, actionRows, columns, node.striped);
    const footerHtml = tblBuildFooter(tId, totalFiltered);

    const classes = ["lc-table-container", node.className].filter(Boolean).join(" ");
    return `
      <div id="${tId}" class="${classes}" ${dataAttrs}${styleAttr(node, "width:100%;")}>
        ${searchHtml}
        <div class="lc-table-wrapper">
          <table class="lc-table">
            <thead><tr>${headers}</tr></thead>
            <tbody id="${tId}-body">${bodyHtml}</tbody>
          </table>
        </div>
        <div id="${tId}-footer" class="lc-table-footer">${footerHtml}</div>
      </div>
    `;
  };

  renderers.divider = function (node) {
    const computed = [
      `border-top:${node.thickness || 1}px solid ${node.color || "#e5e7eb"};`,
      `margin:${node.margin ?? 16}px 0;`,
    ].join("");
    return `<hr${htmlAttrs(node, "lc-divider")}${styleAttr(node, computed)}>`;
  };

  renderers.badge = function (node) {
    const computed = [
      `color:${node.color || "white"};`,
      `background:${node.background || "#3b82f6"};`,
      `border-radius:${node.radius || "999px"};`,
    ].join("");
    return `<span${htmlAttrs(node, "lc-badge")}${styleAttr(node, computed)}>${escapeHtml(node.label ?? "")}</span>`;
  };

  renderers.spinner = function (node) {
    const size = node.size || 32;
    const color = node.color || "#3b82f6";
    const thickness = node.thickness || 3;
    const computed = [
      `width:${size}px;height:${size}px;`,
      `border-width:${thickness}px;`,
      `border-top-color:${color};`,
    ].join("");
    return `<div${htmlAttrs(node, "lc-spinner")}${styleAttr(node, computed)}></div>`;
  };

  renderers.card = function (node, render) {
    const shadowVal = node.shadow
      ? "0 1px 3px rgba(0,0,0,0.07),0 4px 16px rgba(0,0,0,0.07)"
      : "none";
    const computed = [
      `background:${node.background || "#ffffff"};`,
      `border-radius:${node.radius || "12px"};`,
      `padding:${node.padding ?? 24}px;`,
      `box-shadow:${shadowVal};`,
    ].join("");
    return `<div${htmlAttrs(node, "lc-card")}${styleAttr(node, computed)}>${(node.children || []).map(render).join("")}</div>`;
  };

  renderers.spacer = function (node) {
    const size = node.size || 16;
    const computed = node.horizontal
      ? `display:inline-block;width:${size}px;height:1px;`
      : `display:block;width:100%;height:${size}px;`;
    return `<div${styleAttr(node, computed)}></div>`;
  };

  Object.assign(global.LazyKittyRenderers, renderers);
})(globalThis);
