# SPDX-License-Identifier: Apache-2.0
"""Pure phrase matching for the glossary extension."""

import re


def _phrase_pattern(phrase):
    """Keep abbreviations/product casing exact, but ignore ordinary word case."""
    parts = []
    for token in re.split(r"(\w+)", phrase):
        escaped = re.escape(token)
        if (token and token[0].isalnum() and not token.isupper()
                and not any(c.isupper() for c in token[1:])):
            escaped = f"(?i:{re.escape(token.lower())})"
        parts.append(escaped)
    return "".join(parts)


def build_matcher(catalog, exclusions=(), aliases=None):
    """Return a compiled matcher and a group-to-real-anchor map.

    Exact glossary names take priority over split or configured aliases.
    Ambiguous aliases at the same priority are never linked automatically.
    """
    excluded = {word.casefold() for word in exclusions}
    candidates = {}
    by_name = {term.casefold(): anchor for anchor, (term, _) in catalog.items()}

    def add(alias, anchor, priority):
        if (len(alias) < 3 or alias.startswith(".") or
                not alias[0].isalnum() or alias.casefold() in excluded or
                re.fullmatch(r"(?:[a-zA-Z]\d+|0[xXbB])", alias)):
            return
        pattern = _phrase_pattern(alias)
        previous = candidates.get(pattern)
        if previous is None or priority > previous[0]:
            candidates[pattern] = (priority, alias, anchor)
        elif priority == previous[0] and previous[2] != anchor:
            candidates[pattern] = (priority, alias, None)

    for anchor, (term, _) in catalog.items():
        add(term, anchor, 2)
        for alias in term.split(" / "):
            if alias != term:
                add(alias, anchor, 1)
    for alias, canonical in (aliases or {}).items():
        anchor = by_name.get(canonical.casefold())
        if anchor is not None:
            add(alias, anchor, 1)

    alternatives = []
    groups = {}
    ordered = sorted(candidates.items(), key=lambda item: (-len(item[1][1]), item[1][1]))
    for pattern, (_, _, anchor) in ordered:
        if anchor is None:
            continue
        name = f"t{len(groups)}"
        alternatives.append(f"(?P<{name}>{pattern})")
        groups[name] = anchor
    if not alternatives:
        return None, groups
    return re.compile(r"(?<![\w./\\-])(?:" + "|".join(alternatives) +
                      r")(?![\w/\\-]|\.[\w])"), groups
