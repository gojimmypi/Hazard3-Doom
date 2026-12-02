/* SPDX-License-Identifier: Apache-2.0 */
/* Enhance native title previews with keyboard-accessible local tooltips.
 * With JavaScript disabled the original link and title remain usable. */
(() => {
    "use strict";
    function initialize() {
        const links = document.querySelectorAll("a.glossary-preview[title]");
        if (!links.length) return;
        const tooltip = document.createElement("div");
        tooltip.id = "hazard3-glossary-tooltip";
        tooltip.className = "glossary-tooltip";
        tooltip.setAttribute("role", "tooltip");
        tooltip.hidden = true;
        document.body.appendChild(tooltip);
        let active = null;
        let previousDescription = null;
        let hideTimer;
        function hide() {
            window.clearTimeout(hideTimer);
            if (active) {
                if (previousDescription === null) active.removeAttribute("aria-describedby");
                else active.setAttribute("aria-describedby", previousDescription);
            }
            active = null;
            tooltip.hidden = true;
        }
        function show(link, definition) {
            hide();
            active = link;
            previousDescription = link.getAttribute("aria-describedby");
            link.setAttribute("aria-describedby", [previousDescription, tooltip.id].filter(Boolean).join(" "));
            tooltip.textContent = definition;
            tooltip.hidden = false;
            const rect = link.getBoundingClientRect();
            const x = Math.max(12, Math.min(rect.left, window.innerWidth - tooltip.offsetWidth - 12));
            const below = rect.bottom + 6;
            const y = below + tooltip.offsetHeight <= window.innerHeight - 12 ? below :
                Math.max(12, rect.top - tooltip.offsetHeight - 6);
            tooltip.style.left = `${x}px`;
            tooltip.style.top = `${y}px`;
        }
        function deferHide() {
            window.clearTimeout(hideTimer);
            hideTimer = window.setTimeout(hide, 150);
        }
        for (const link of links) {
            const definition = link.getAttribute("title");
            link.removeAttribute("title");
            link.addEventListener("mouseenter", () => show(link, definition));
            link.addEventListener("mouseleave", deferHide);
            link.addEventListener("focus", () => show(link, definition));
            link.addEventListener("blur", hide);
        }
        tooltip.addEventListener("mouseenter", () => window.clearTimeout(hideTimer));
        tooltip.addEventListener("mouseleave", deferHide);
        document.addEventListener("keydown", event => { if (event.key === "Escape") hide(); });
        window.addEventListener("resize", hide);
        window.addEventListener("scroll", hide, true);
    }
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initialize);
    else initialize();
})();
