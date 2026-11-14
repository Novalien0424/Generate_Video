"""props - opt a group into the shared props for units 3-4 (shared/lib/bobo-props.js; shared/README.md
"## Props for units 3-4").

    import terms, props          # shared/py, next to hfkit
    G = hfkit.Group("ch03", "A")
    terms.use(G, layout="course2")   # the terms kit (tiles, signs, term card)
    props.use(G)                     # <script src="assets/bobo/bobo-props.js">, loaded after bobo-terms.js

props.use() makes sure bobo-terms.js is loaded first (the props measure text with Bobo.textW, which lives there),
copies the runtime into assets/bobo/ so a build.py run is self-sufficient (hfgroup's sync copies shared/lib too),
and adds the script tag. bobo-props.js is pure ASCII, so it adds nothing to any group's font subset: every word a
prop shows is passed in from build.py and is subset from the composition files as usual.
"""
import shutil
from pathlib import Path

import terms

COURSE = Path(__file__).resolve().parents[2]  # videos/cloud-course
LIBJS = COURSE / "shared/lib/bobo-props.js"
SCRIPT = "assets/bobo/bobo-props.js"


def use(project):
    """Load bobo-props.js after bobo-terms.js in a hfkit Project/Group (adds the terms kit if it is not in yet)."""
    if terms.SCRIPT not in project.scripts:
        terms.use(project)
    project.add_script(SCRIPT)
    bobo = Path(project.dir) / "assets/bobo"
    bobo.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(LIBJS, bobo / LIBJS.name)
    return SCRIPT
