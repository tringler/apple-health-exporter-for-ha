// Adds compact copy buttons to the Apple Health webhook URL and secret fields.

(() => {
  const FIELD_NAMES = new Set(["webhook_url", "secret"]);
  const BUTTON_ATTR = "data-apple-health-copy";
  const ROW_ATTR = "data-apple-health-copy-row";
  const COPY_ICON =
    '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M19 21H8V7h11m0-2H8a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2m-3-4H4a2 2 0 0 0-2 2v14h2V3h12z"/></svg>';
  const DONE_ICON =
    '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M21 7 9 19l-5.5-5.5 1.41-1.41L9 16.17 19.59 5.59z"/></svg>';

  // Walks light DOM and shadow roots so config-flow fields can be found.
  const walk = (root, visit) => {
    if (!root) {
      return;
    }
    visit(root);
    const nodes = root.querySelectorAll ? root.querySelectorAll("*") : [];
    nodes.forEach((node) => {
      if (node.shadowRoot) {
        walk(node.shadowRoot, visit);
      }
    });
  };

  // Returns the current value of a Home Assistant text field.
  const fieldValue = (field) => {
    if (typeof field.value === "string") {
      return field.value;
    }
    const nested = field.shadowRoot && field.shadowRoot.querySelector("input, textarea");
    return nested && typeof nested.value === "string" ? nested.value : "";
  };

  // Copies a non-empty field value to the clipboard.
  const copyValue = async (value) => {
    const trimmed = value.trim();
    if (!trimmed) {
      return;
    }
    await navigator.clipboard.writeText(trimmed);
  };

  // Styles the copy control as a small Home Assistant icon button.
  const styleCopyButton = (button) => {
    button.style.margin = "0";
    button.style.padding = "0";
    button.style.border = "none";
    button.style.background = "transparent";
    button.style.color = "var(--secondary-text-color, var(--primary-text-color, currentColor))";
    button.style.cursor = "pointer";
    button.style.display = "inline-flex";
    button.style.alignItems = "center";
    button.style.justifyContent = "center";
    button.style.width = "40px";
    button.style.height = "40px";
    button.style.borderRadius = "20px";
    button.style.flex = "0 0 auto";
  };

  // Places the field and its copy button on one compact row.
  const placeCopyRow = (field, button) => {
    const parent = field.parentElement;
    if (!parent) {
      field.appendChild(button);
      return;
    }
    const row = document.createElement("div");
    row.setAttribute(ROW_ATTR, "row");
    row.style.display = "flex";
    row.style.alignItems = "center";
    row.style.gap = "4px";
    row.style.width = "100%";
    parent.insertBefore(row, field);
    row.appendChild(field);
    row.appendChild(button);
    field.style.flex = "1 1 auto";
    field.style.minWidth = "0";
  };

  // Adds one copy button next to a webhook URL or secret field.
  const addCopyButton = (field) => {
    if (field.hasAttribute(BUTTON_ATTR)) {
      return;
    }

    const button = document.createElement("button");
    button.type = "button";
    button.setAttribute(BUTTON_ATTR, "button");
    button.setAttribute("aria-label", "Copy");
    button.title = "Copy";
    button.innerHTML = COPY_ICON;
    styleCopyButton(button);
    button.addEventListener("click", async (event) => {
      event.preventDefault();
      event.stopPropagation();
      await copyValue(fieldValue(field));
      button.innerHTML = DONE_ICON;
      button.setAttribute("aria-label", "Copied");
      button.title = "Copied";
      window.setTimeout(() => {
        button.innerHTML = COPY_ICON;
        button.setAttribute("aria-label", "Copy");
        button.title = "Copy";
      }, 1500);
    });

    field.setAttribute(BUTTON_ATTR, "ready");
    placeCopyRow(field, button);
  };

  // Returns true when a parent field already owns this webhook name.
  const hasNamedAncestor = (field, name) => {
    let parent = field.parentElement;
    while (parent) {
      const parentName = parent.getAttribute("name") || parent.name;
      if (parentName === name) {
        return true;
      }
      parent = parent.parentElement;
    }
    const root = field.getRootNode ? field.getRootNode() : null;
    const host = root && root.host;
    if (!host) {
      return false;
    }
    const hostName = host.getAttribute("name") || host.name;
    return hostName === name || hasNamedAncestor(host, name);
  };

  // Finds Apple Health credential fields and attaches copy buttons.
  const attachCopyButtons = () => {
    walk(document, (root) => {
      if (!root.querySelectorAll) {
        return;
      }
      root.querySelectorAll("*").forEach((field) => {
        const name = field.getAttribute("name") || field.name;
        if (FIELD_NAMES.has(name) && !hasNamedAncestor(field, name)) {
          addCopyButton(field);
        }
      });
    });
  };

  const observer = new MutationObserver(() => {
    attachCopyButtons();
  });
  observer.observe(document.documentElement, { childList: true, subtree: true });
  attachCopyButtons();
})();
