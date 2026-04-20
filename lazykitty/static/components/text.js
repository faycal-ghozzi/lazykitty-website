(function (global) {
  const shared = global.LazyKittyShared || {};
  const formatRichText = shared.formatRichText || ((v) => v);
  const htmlAttrs = shared.htmlAttrs || (() => "");
  const styleAttr = shared.styleAttr || ((_node, c) => c ? ` style="${c}"` : "");

  const renderers = {};

  renderers.fragment = function (node, render) {
    return (node.children || []).map(render).join("");
  };

  renderers.text = function (node) {
    const content = formatRichText(node.value);
    const computed = [
      node.font  ? `font-family:${node.font};`  : "",
      node.align ? `text-align:${node.align};`  : "",
    ].join("");
    if (node.redirect) {
      return `<a${htmlAttrs(node, "lc-link")}${styleAttr(node, computed)} href="${node.redirect}">${content}</a>`;
    }
    return `<p${htmlAttrs(node, "lc-text")}${styleAttr(node, computed)}>${content}</p>`;
  };

  renderers.header = function (node) {
    const level = Math.min(6, Math.max(1, Number(node.level || 1)));
    const tag = `h${level}`;
    const content = formatRichText(node.value);
    const computed = [
      node.font  ? `font-family:${node.font};` : "",
      node.align ? `text-align:${node.align};` : "",
    ].join("");
    return `<${tag}${htmlAttrs(node, "lc-header")}${styleAttr(node, computed)}>${content}</${tag}>`;
  };

  Object.assign(global.LazyKittyRenderers, renderers);
})(globalThis);
