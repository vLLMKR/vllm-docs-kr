"""Keep upstream's generated navigation, with local labels and internal links."""

LABELS = {
    "Home": "홈",
    "User Guide": "사용자 가이드",
    "Getting Started": "시작하기",
    "Installation": "설치",
    "Developer Guide": "개발자 가이드",
    "Benchmarking": "벤치마크",
    "API Reference": "API 레퍼런스",
    "CLI Reference": "CLI 레퍼런스",
    "Community": "커뮤니티",
}


def on_nav(nav, **kwargs):
    def localize(items):
        items[:] = [item for item in items if not item.is_link]
        for item in items:
            if item.is_section:
                localize(item.children)
            if (item.is_section or item.is_homepage) and item.title in LABELS:
                item.title = LABELS[item.title]

    localize(nav.items)
    return nav
