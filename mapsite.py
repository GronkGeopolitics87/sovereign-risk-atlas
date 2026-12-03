"""mapsite.py - builds the website shell (site/index.html) that holds all of our maps as tabs, with the
English / Portuguese / Spanish selector. The shell, the tab list (MAPS) and the translations now live in i18n.py,
so there is ONE place to add a map: add a line to MAPS in i18n.py and have your map script write site/<name>.html.
"""
from i18n import MAPS, write_site


def build_site(folder, title="Sovereign Risk Atlas"):
    """Write site/index.html (+ placeholder pages for maps not built yet). Returns the path of index.html."""
    return write_site(folder, MAPS, title)
