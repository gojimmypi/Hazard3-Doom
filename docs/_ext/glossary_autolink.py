# SPDX-License-Identifier: Apache-2.0
"""Link first eligible glossary occurrences in the resolved Sphinx doctree."""

from docutils import nodes
from sphinx import addnodes

from glossary_match import build_matcher

# Short/common words and programming tokens need explicit :term: markup.
DEFAULT_EXCLUDE = (
    "a extension", "alias", "argument", "bank", "bit", "block", "branch",
    "build", "bus", "byte", "call", "case", "cell", "class", "clean", "clock",
    "command", "commit", "console", "constant", "core", "data", "debug",
    "device", "directory", "driver", "edge", "entry", "error", "event",
    "example", "extension", "file", "flash", "flow", "format", "function",
    "gate", "ground", "header", "host", "image", "input", "instruction",
    "interface", "key", "label", "language", "layer", "length", "link",
    "list", "load", "loader", "local", "loop", "map", "mask", "memory",
    "mode", "monitor", "module", "node", "object", "offset", "option",
    "output", "page", "package", "pad", "padding", "partition", "path",
    "pin", "port", "process", "program", "project", "range", "read",
    "register", "release", "reset", "return", "root", "run", "sample",
    "script", "section", "seed", "shell", "signal", "source", "stack",
    "state", "status", "step", "storage", "string", "symbol", "system",
    "target", "test", "text", "thread", "time", "tool", "trace", "trap",
    "type", "value", "variable", "version", "video", "word", "write",
)


def _ancestors(node):
    while node.parent is not None:
        node = node.parent
        yield node


def _eligible(node):
    parents = tuple(_ancestors(node))
    excluded = (nodes.reference, nodes.literal, nodes.literal_block,
                nodes.title, nodes.subtitle, nodes.caption, nodes.raw,
                nodes.math, nodes.math_block, nodes.target, nodes.system_message,
                addnodes.pending_xref, addnodes.toctree)
    return (any(isinstance(parent, nodes.paragraph) for parent in parents)
            and not any(isinstance(parent, excluded) or
                        "no-glossary" in parent.get("classes", [])
                        for parent in parents if isinstance(parent, nodes.Element)))


def _catalog(app):
    """Use real term IDs and definitions from the selected language's doctree."""
    env = app.env
    docname = app.config.glossary_autolink_doc
    targets = {anchor for _, _, kind, doc, anchor, _ in
               env.get_domain("std").get_objects()
               if kind == "term" and doc == docname}
    catalog = {}
    for item in env.get_doctree(docname).findall(nodes.definition_list_item):
        definition = next((child for child in item.children
                           if isinstance(child, nodes.definition)), None)
        if definition is None:
            continue
        paragraph = next(iter(definition.findall(nodes.paragraph)), definition)
        summary = " ".join(paragraph.astext().split())
        for term in item.children:
            if not isinstance(term, nodes.term):
                continue
            anchor = next((value for value in term.get("ids", [])
                           if value in targets), None)
            if anchor:
                catalog[anchor] = (term.astext(), summary)
    return catalog



def _updated(app, env, added, changed, removed):
    # Re-read all pages when glossary definitions change, including translation
    # source dependencies registered by conf.py.
    if app.config.glossary_autolink_doc in added | changed | removed:
        return sorted(env.found_docs - removed)
    return []


def _link(app, doctree, docname):
    config = app.config
    glossary = config.glossary_autolink_doc
    if (not config.glossary_autolink_enabled or app.builder.name not in {"html", "dirhtml"}
            or glossary not in app.env.found_docs or docname == glossary
            or docname in config.glossary_autolink_exclude_pages):
        return
    # Cache per build, not in the pickled Sphinx environment.
    if not hasattr(app, "_hazard3_glossary_catalog"):
        catalog = _catalog(app)
        matcher, groups = build_matcher(catalog, config.glossary_autolink_exclude,
                                        config.glossary_autolink_aliases)
        app._hazard3_glossary_catalog = catalog, matcher, groups
    catalog, matcher, groups = app._hazard3_glossary_catalog
    uri = app.builder.get_relative_uri(docname, glossary)
    seen = set()
    # Preserve existing links. Explicit glossary references also receive a
    # preview and consume the first occurrence at their position in the tree.
    for node in list(doctree.findall(lambda n: isinstance(n, (nodes.Text, nodes.reference)))):
        if isinstance(node, nodes.reference):
            refuri = node.get("refuri", "")
            if refuri.startswith(uri + "#"):
                anchor = refuri[len(uri) + 1:]
                if anchor in catalog:
                    seen.add(anchor)
                    if config.glossary_autolink_tooltips:
                        node["reftitle"] = catalog[anchor][1]
                        node["classes"].append("glossary-preview")
            continue
        if matcher is None or not _eligible(node):
            continue
        text = str(node)
        parts = []
        start = 0
        for match in matcher.finditer(text):
            anchor = groups[match.lastgroup]
            if config.glossary_autolink_first_only and anchor in seen:
                continue
            seen.add(anchor)
            if match.start() > start:
                parts.append(nodes.Text(text[start:match.start()]))
            link = nodes.reference("", match.group(), internal=True,
                                   refuri=f"{uri}#{anchor}",
                                   classes=["glossary-auto"])
            if config.glossary_autolink_tooltips:
                link["reftitle"] = catalog[anchor][1]
                link["classes"].append("glossary-preview")
            parts.append(link)
            start = match.end()
        if parts:
            if start < len(text):
                parts.append(nodes.Text(text[start:]))
            node.parent.replace(node, parts)


def setup(app):
    app.add_config_value("glossary_autolink_enabled", True, "html")
    app.add_config_value("glossary_autolink_doc", "glossary", "env")
    app.add_config_value("glossary_autolink_first_only", True, "html")
    app.add_config_value("glossary_autolink_tooltips", True, "html")
    app.add_config_value("glossary_autolink_exclude", DEFAULT_EXCLUDE, "html")
    app.add_config_value("glossary_autolink_exclude_pages", (), "html")
    app.add_config_value("glossary_autolink_aliases", {}, "html")
    app.connect("env-get-outdated", _updated)
    app.connect("doctree-resolved", _link)
    app.add_css_file("glossary.css")
    app.add_js_file("glossary.js")
    return {"version": "1.0", "parallel_read_safe": True,
            "parallel_write_safe": True}
