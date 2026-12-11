/* SPDX-License-Identifier: Apache-2.0 */
/* Local appearance preferences and code copying; no external services. */
(() => {
    "use strict";
    const root = document.documentElement;
    // Use the actual hostname, not build metadata, so mirrored production
    // HTML still identifies itself as a test site. Run before the body paints.
    root.dataset.h3Site = window.location.hostname === "hazard3-doom.readthedocs.io" ?
        "production" : "test";
    const storageKey = "hazard3-docs-appearance";
    const modes = ["light", "dark", "system"];
    const media = window.matchMedia("(prefers-color-scheme: dark)");
    let preference = "system";
    try {
        const saved = localStorage.getItem(storageKey);
        if (modes.includes(saved)) preference = saved;
    } catch (_) { /* Storage can be unavailable, especially for local files. */ }
    const buttons = new Map();
    function apply() {
        root.dataset.h3Appearance = preference;
        root.dataset.h3Theme = preference === "system" ?
            (media.matches ? "dark" : "light") : preference;
        for (const [mode, button] of buttons) {
            button.setAttribute("aria-pressed", String(mode === preference));
        }
    }
    function choose(mode) {
        preference = mode;
        try { localStorage.setItem(storageKey, mode); } catch (_) { /* Session only. */ }
        apply();
    }
    apply();
    if (media.addEventListener) media.addEventListener("change", apply);
    else if (media.addListener) media.addListener(apply);
    window.addEventListener("storage", event => {
        if (event.key !== storageKey && event.key !== null) return;
        preference = modes.includes(event.newValue) ? event.newValue : "system";
        apply();
    });

    const translations = {
        en: { appearance: "Appearance", light: "Light", dark: "Dark", system: "System",
            copy: "Copy code", copied: "Copied", failed: "Copy failed; select and copy manually." },
        fr: { appearance: "Apparence", light: "Clair", dark: "Sombre", system: "Syst\u00e8me",
            copy: "Copier le code", copied: "Copi\u00e9", failed: "\u00c9chec de la copie ; s\u00e9lectionnez et copiez manuellement." },
        hr: { appearance: "Izgled", light: "Svijetlo", dark: "Tamno", system: "Sustav",
            copy: "Kopiraj kod", copied: "Kopirano", failed: "Kopiranje nije uspjelo; ozna\u010dite i kopirajte ru\u010dno." }
    };
    const historyLabels = {
        en: {expand: "Expand all", collapse: "Collapse all", group: "Documentation history"},
        fr: {expand: "Tout d\u00e9velopper", collapse: "Tout r\u00e9duire", group: "Historique de la documentation"},
        hr: {expand: "Pro\u0161iri sve", collapse: "Sa\u017emi sve", group: "Povijest dokumentacije"}
    };
    const labels = translations[(root.lang || "en").toLowerCase().split(/[-_]/)[0]] || translations.en;
    const icons = {
        light: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
        dark: '<path d="M20.9 13.3A9 9 0 0 1 10.7 3.1 9 9 0 1 0 20.9 13.3Z"/>',
        system: '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8m-4-4v4"/>',
        copy: '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>',
        check: '<path d="m5 12 4 4L19 6"/>',
        error: '<circle cx="12" cy="12" r="9"/><path d="M12 7v6m0 3h.01"/>'
    };
    function setIcon(button, name) {
        // Only fixed, local SVG constants are inserted, never sample content.
        button.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
            'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" ' +
            'aria-hidden="true" focusable="false">' + icons[name] + '</svg>';
    }
    function addAppearance() {
        const header = document.querySelector(".wy-side-nav-search");
        if (!header || document.querySelector(".h3-appearance")) return;
        const group = document.createElement("div");
        group.className = "h3-appearance";
        group.setAttribute("role", "group");
        group.setAttribute("aria-label", labels.appearance);
        for (const mode of modes) {
            const button = document.createElement("button");
            button.type = "button";
            setIcon(button, mode);
            button.appendChild(document.createTextNode(labels[mode]));
            button.addEventListener("click", () => choose(mode));
            buttons.set(mode, button);
            group.appendChild(button);
        }
        header.appendChild(group);
        apply();
    }
    function sampleText(pre) {
        const clone = pre.cloneNode(true);
        // Pygments can emit inline or separate decorative line numbers.
        clone.querySelectorAll(".linenos, .linenodiv, a.headerlink").forEach(node => node.remove());
        return clone.textContent;
    }
    function legacyCopy(text) {
        const active = document.activeElement;
        const selection = window.getSelection();
        const ranges = [];
        if (selection) {
            for (let i = 0; i < selection.rangeCount; i++) ranges.push(selection.getRangeAt(i).cloneRange());
        }
        const area = document.createElement("textarea");
        area.value = text;
        area.readOnly = true;
        area.className = "h3-copy-fallback";
        document.body.appendChild(area);
        try {
            area.focus({ preventScroll: true });
            area.select();
            return typeof document.execCommand === "function" && document.execCommand("copy");
        } catch (_) {
            return false;
        } finally {
            area.remove();
            if (active && typeof active.focus === "function") active.focus({ preventScroll: true });
            if (selection) {
                selection.removeAllRanges();
                ranges.forEach(range => selection.addRange(range));
            }
        }
    }
    async function copy(text) {
        try {
            if (navigator.clipboard && navigator.clipboard.writeText) {
                await navigator.clipboard.writeText(text);
                return true;
            }
        } catch (_) { /* Fall back for denied permissions or local builds. */ }
        return legacyCopy(text);
    }
    function addCopyButtons() {
        for (const pre of document.querySelectorAll(".rst-content pre")) {
            if (pre.closest(".linenos, .linenodiv") || pre.dataset.h3Copy === "true") continue;
            const host = pre.closest("table.highlighttable") || pre.closest("div.highlight") || pre;
            const toolbar = document.createElement("div");
            toolbar.className = "h3-code-toolbar";
            const status = document.createElement("span");
            status.className = "h3-copy-status";
            status.setAttribute("role", "status");
            const button = document.createElement("button");
            button.type = "button";
            button.className = "h3-copy-button";
            button.setAttribute("aria-label", labels.copy);
            button.title = labels.copy;
            setIcon(button, "copy");
            let timer;
            let copying = false;
            button.addEventListener("click", async () => {
                if (copying) return;
                copying = true;
                window.clearTimeout(timer);
                status.textContent = "";
                const success = await copy(sampleText(pre));
                copying = false;
                status.textContent = success ? labels.copied : labels.failed;
                setIcon(button, success ? "check" : "error");
                timer = window.setTimeout(() => {
                    status.textContent = "";
                    setIcon(button, "copy");
                }, 4000);
            });
            toolbar.append(status, button);
            host.parentNode.insertBefore(toolbar, host);
            pre.dataset.h3Copy = "true";
        }
    }
    function addHistoryNavigation() {
        // Recognize the history by stable date links, not translated titles
        // or anchors in the body of the current page. Sphinx emits relative
        // links on other pages and fragment-only links on What's New.
        const nav = document.querySelector(".wy-menu-vertical");
        if (!nav || nav.querySelector(".h3-history-controls")) return;
        const groups = [];
        for (const branch of nav.querySelectorAll("li.toctree-l1")) {
            const branchLink = branch.querySelector(":scope > a");
            const list = branch.querySelector(":scope > ul");
            if (!branchLink || !list) continue;
            const isHistoryPath = path => /(?:^|\/)whats-new\.html$/.test(path);
            const branchPath = (branchLink.getAttribute("href") || "").split("#")[0];
            // On the history page RTD uses a fragment-only branch link.
            if (branchPath && !isHistoryPath(branchPath)) continue;
            const dates = Array.from(list.querySelectorAll(":scope > li.toctree-l2"));
            if (!dates.length) continue;
            const valid = dates.every(item => {
                const link = item.querySelector(":scope > a");
                const day = link && link.textContent.trim();
                if (!day || !/^\d{4}-\d{2}-\d{2}$/.test(day) ||
                    !item.querySelector(":scope > ul")) return false;
                const [path, fragment] = (link.getAttribute("href") || "").split("#");
                if (fragment !== "whats-new-" + day) return false;
                return path ? isHistoryPath(path) :
                    Boolean(document.getElementById(fragment));
            });
            if (!valid) continue;
            const words = historyLabels[(root.lang || "en").toLowerCase().split(/[-_]/)[0]] || historyLabels.en;
            branch.classList.add("h3-history-branch");
            const controls = document.createElement("div");
            controls.className = "h3-history-controls";
            controls.setAttribute("role", "group");
            controls.setAttribute("aria-label", words.group);
            for (const item of dates) {
                const link = item.querySelector(":scope > a");
                const day = link.textContent.trim();
                const list = item.querySelector(":scope > ul");
                list.id = "h3-history-menu-" + day;
                const toggle = document.createElement("button");
                toggle.type = "button";
                toggle.className = "h3-history-toggle";
                toggle.setAttribute("aria-label", day);
                toggle.setAttribute("aria-controls", list.id);
                item.classList.add("h3-history-date");
                const setExpanded = expanded => {
                    item.classList.toggle("h3-history-closed", !expanded);
                    toggle.setAttribute("aria-expanded", String(expanded));
                    toggle.textContent = expanded ? "-" : "+";
                };
                toggle.addEventListener("click", event => {
                    // Independent of RTD's current class, which tracks the
                    // selected anchor and may change when scrolling/clicking.
                    event.stopPropagation();
                    setExpanded(toggle.getAttribute("aria-expanded") !== "true");
                });
                item.insertBefore(toggle, link);
                setExpanded(true);
                groups.push(setExpanded);
            }
            for (const [label, expanded] of [[words.expand, true], [words.collapse, false]]) {
                const button = document.createElement("button");
                button.type = "button";
                button.textContent = label;
                button.addEventListener("click", event => {
                    event.stopPropagation();
                    groups.forEach(setExpanded => setExpanded(expanded));
                });
                controls.appendChild(button);
            }
            branch.insertBefore(controls, list);
            break;
        }
    }
    function initialize() { addAppearance(); addCopyButtons(); addHistoryNavigation(); }
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initialize);
    else initialize();
})();
