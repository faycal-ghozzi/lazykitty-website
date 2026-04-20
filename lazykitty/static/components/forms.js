(function (global) {
  const shared = global.LazyKittyShared || {};
  const escapeHtml = shared.escapeHtml || ((v) => String(v ?? ""));
  const htmlAttrs = shared.htmlAttrs || (() => "");
  const styleAttr = shared.styleAttr || ((_node, c) => c ? ` style="${c}"` : "");

  const renderers = {};

  renderers.button = function (node) {
    return `<button${htmlAttrs(node, "lc-btn")}${styleAttr(node, "")} onclick="trigger(${node.id})">${node.label}</button>`;
  };

  renderers.input = function (node) {
    const attrs = [];
    if (node.placeholder) attrs.push(`placeholder="${escapeHtml(node.placeholder)}"`);
    if (node.value !== undefined) attrs.push(`value="${escapeHtml(node.value)}"`);
    attrs.push(`type="${escapeHtml(node.inputType || "text")}"`);
    return `<input${htmlAttrs(node, "lc-input")}${styleAttr(node, "")} ${attrs.join(" ")} oninput="trigger(${node.id}, this.value)">`;
  };

  renderers.checkbox = function (node) {
    const checkedAttr = node.checked ? " checked" : "";
    const inputEl = `<input type="checkbox"${checkedAttr} onchange="trigger(${node.id}, this.checked)">`;
    if (node.label) {
      return `<label${htmlAttrs(node, "lc-checkbox")}${styleAttr(node, "")}>${inputEl}<span>${escapeHtml(node.label)}</span></label>`;
    }
    return `<label${htmlAttrs(node, "lc-checkbox")}${styleAttr(node, "")}>${inputEl}</label>`;
  };

  renderers.radiogroup = function (node) {
    const nameAttr = escapeHtml(node.name || `rg-${node.id}`);
    const options = (node.options || [])
      .map((opt) => {
        const value = escapeHtml(opt.value);
        const label = escapeHtml(opt.label ?? opt.value ?? "");
        const checked = node.selected == opt.value ? " checked" : "";
        return `
            <label class="lc-radio-option">
                <input type="radio" name="${nameAttr}" value="${value}"${checked}
                    onchange="trigger(${node.id}, this.value)">
                <span>${label}</span>
            </label>
        `;
      })
      .join("");
    return `<div${htmlAttrs(node, "lc-radio-group")}${styleAttr(node, "")}>${options}</div>`;
  };

  renderers.select = function (node) {
    const options = (node.options || [])
      .map((opt) => {
        const value = escapeHtml(opt.value);
        const label = escapeHtml(opt.label ?? opt.value ?? "");
        const selected = node.selected == opt.value ? " selected" : "";
        return `<option value="${value}"${selected}>${label}</option>`;
      })
      .join("");
    const placeholder = node.placeholder
      ? `<option value="" disabled ${node.selected == null ? "selected" : ""}>${escapeHtml(node.placeholder)}</option>`
      : "";
    return `
        <select${htmlAttrs(node, "lc-select")}${styleAttr(node, "")} onchange="trigger(${node.id}, this.value)">
            ${placeholder}
            ${options}
        </select>
    `;
  };

  Object.assign(global.LazyKittyRenderers, renderers);
})(globalThis);
