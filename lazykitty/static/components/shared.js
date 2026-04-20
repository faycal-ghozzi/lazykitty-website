(function (global) {
  const alignMap = {
    start: "flex-start",
    center: "center",
    end: "flex-end",
    stretch: "stretch",
  };

  const justifyMap = {
    start: "flex-start",
    end: "flex-end",
    center: "center",
    between: "space-between",
    around: "space-around",
    evenly: "space-evenly",
  };

  function escapeHtml(str) {
    return String(str ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  function formatRichText(value) {
    const escaped = escapeHtml(value);
    return escaped
      .replaceAll(/\*([^*]+)\*/g, "<strong>$1</strong>")
      .replaceAll(/\\([^\\]+)\\/g, "<em>$1</em>")
      .replaceAll(/_([^_]+)_/g, "<u>$1</u>")
      .replaceAll(/\r?\n/g, "<br/>");
  }

  const flexStyles = (n) =>
    `gap:${n.gap ?? 0}px;align-items:${alignMap[n.align] || n.align || "stretch"};`;

  const columnStyles = (n) => {
    let base = `${flexStyles(n)}box-sizing:border-box;`;
    const span = n.span;
    if (span == null) {
      base += "flex:1 1 0%;min-width:0;";
    } else {
      const clamped = Math.min(12, Math.max(1, Number(span)));
      // grid-column used in grid mode; ignored in flex mode
      base += `grid-column: span ${clamped};`;
    }
    return base;
  };

  const htmlAttrs = (node, baseClass) => {
    const classes = [baseClass, node.className].filter(Boolean).join(" ");
    const clsAttr = classes ? ` class="${classes}"` : "";
    const idAttr = node.htmlId ? ` id="${node.htmlId}"` : "";
    const dataId = node.id ? ` data-lkid="${node.id}"` : "";
    return `${idAttr}${clsAttr}${dataId}`;
  };

  // Merge framework-computed styles with the user's style prop.
  // User styles are appended last so they take precedence over computed defaults.
  const styleAttr = (node, computed) => {
    const s = (computed || "") + (node.style || "");
    return s ? ` style="${s}"` : "";
  };

  global.LazyKittyShared = {
    alignMap,
    justifyMap,
    escapeHtml,
    formatRichText,
    flexStyles,
    columnStyles,
    htmlAttrs,
    styleAttr,
  };

  global.LazyKittyRenderers = global.LazyKittyRenderers || {};
})(globalThis);
