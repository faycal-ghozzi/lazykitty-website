(function (global) {
  const shared = global.LazyKittyShared || {};
  const columnStyles = shared.columnStyles || (() => "");
  const alignMap = shared.alignMap || {};
  const justifyMap = shared.justifyMap || {};
  const htmlAttrs = shared.htmlAttrs || (() => "");
  const styleAttr = shared.styleAttr || ((node, c) => c ? ` style="${c}"` : "");

  const renderers = {};

  renderers.column = function (node, render) {
    return `
        <div${htmlAttrs(node, "lc-column")}${styleAttr(node, columnStyles(node))}>
            ${(node.children || []).map(render).join("")}
        </div>
    `;
  };

  renderers.row = function (node, render) {
    const children = node.children || [];
    const hasSpans = children.some((c) => c.span != null);
    const gap = node.gap ?? 0;
    const align = alignMap[node.align] || node.align || "stretch";
    let computed;
    if (hasSpans) {
      computed = `display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:${gap}px;align-items:${align};width:100%;box-sizing:border-box;`;
    } else {
      const justify = node.justify ? `justify-content:${justifyMap[node.justify] || node.justify};` : "";
      computed = `display:flex;flex-direction:row;gap:${gap}px;align-items:${align};${justify}width:100%;box-sizing:border-box;`;
    }
    return `<div${htmlAttrs(node, "lc-row")}${styleAttr(node, computed)}>${children.map(render).join("")}</div>`;
  };

  renderers.container = function (node, render) {
    const computed = `max-width:${node.maxWidth || "1200px"};padding:${node.padding ?? 24}px;`;
    return `
        <div${htmlAttrs(node, "lc-container")}${styleAttr(node, computed)}>
            ${(node.children || []).map(render).join("")}
        </div>
    `;
  };

  renderers.image = function (node) {
    const computed = [
      node.width  ? `width:${node.width};`   : "",
      node.height ? `height:${node.height};` : "",
      `border-radius:${node.borderRadius || "0px"};`,
      `object-fit:${node.objectFit || "cover"};`,
    ].join("");
    const clickAttr = node.id ? ` onclick="trigger(${node.id})"` : "";
    const altAttr = node.alt != null ? ` alt="${node.alt}"` : "";
    return `<img${htmlAttrs(node, "lc-image")}${styleAttr(node, computed)}${clickAttr} src="${node.src || node.imgSrc || ""}"${altAttr}>`;
  };

  renderers.navbar = function (node) {
    const computedParts = [];
    if (node.background) computedParts.push(`background:${node.background};`);
    if (node.height) computedParts.push(`height:${node.height};`);

    const pinned = node.position === "sticky" || node.position === "fixed";
    if (pinned) {
      const topValue = node.top ?? 0;
      const topCss = typeof topValue === "number" ? topValue + "px" : topValue;
      computedParts.push(`position:${node.position};`, `top:${topCss};`, "width:100%;z-index:30;");
    }

    const logo = node.logo
      ? `<a class="lc-navbar__brand" href="${node.logo.redirect || "#"}">
                <img src="${node.logo.src}" alt="${node.logo.alt || ""}">
            </a>`
      : "";

    const items = (node.items || [])
      .map((item) => {
        const label = item.label ?? "";
        const href = item.href || "#";
        return `<li class="lc-navbar__item"><a href="${href}">${label}</a></li>`;
      })
      .join("");

    const dropdowns = (node.dropdowns || [])
      .map((dd, idx) => {
        const triggerIcon = dd.icon ? `<i class="${dd.icon}"></i>` : "";
        const triggerLabel = dd.label ? `<span>${dd.label}</span>` : "";
        const entries = (dd.items || [])
          .map((entry) => {
            const entryLabel = entry.label ?? "";
            const entryHref = entry.href || "#";
            return `<a class="lc-navbar__dropdown-link" href="${entryHref}">${entryLabel}</a>`;
          })
          .join("");

        return `
            <div class="lc-navbar__dropdown" data-dropdown="${idx}">
                <button class="lc-navbar__dropdown-trigger">
                    ${triggerIcon}${triggerLabel}
                </button>
                <div class="lc-navbar__dropdown-menu">
                    ${entries}
                </div>
            </div>
        `;
      })
      .join("");

    return `
        <nav${htmlAttrs(node, "lc-navbar")}${styleAttr(node, computedParts.join(""))}>
            ${logo}
            <ul class="lc-navbar__links">
                ${items}
            </ul>
            <div class="lc-navbar__actions">
                ${dropdowns}
            </div>
        </nav>
    `;
  };

  Object.assign(global.LazyKittyRenderers, renderers);
})(globalThis);
