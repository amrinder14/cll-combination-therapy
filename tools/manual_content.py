# -*- coding: utf-8 -*-
"""Text and screenshot plan for Instruction_Manual.pdf. Edited by hand; built by
manual.py. Keep every claim checkable against the running app."""

def _video_chapters():
    """Read the navigation marks out of video/chapters.json.

    That file is written by the video build from the script itself and is the
    same source the player and the marks embedded in the MP4 read, so the
    manual cannot drift out of step with any of them. Sub-marks are indented
    with an en space so the two levels stay distinguishable in a flat table.
    If the file is absent the table is left out, because a manual that invents
    timestamps is worse than one that omits them.
    """
    import os, json
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "..", "video", "chapters.json")
    try:
        with open(f, encoding="utf8") as fh:
            marks = json.load(fh)
    except (OSError, ValueError):
        print("  NOTE: video/chapters.json not found; the chapter table is omitted")
        return []
    return [[m["mmss"], ("\u2002\u2002" + m["title"]) if m["level"] else "**%s**" % m["title"]]
            for m in marks]


VERSION = "12.0 · December 2026"

# --------------------------------------------------------------- screenshots
def _tab(name, tab, **kw):
    j = {"name": name, "steps": [("tab", tab)], "full": True}
    j.update(kw); return j

SHOT_PLAN = [
    {"name": "header", "clip": {"x": 0, "y": 0, "width": 1440, "height": 190}},
    _tab("p0", "p0"), _tab("p1", "p1"), _tab("p2", "p2"), _tab("p3", "p3"),
    _tab("cmp", "cmp"), _tab("delta", "delta"), _tab("asm", "asm"),
    _tab("up", "up"), _tab("exp", "exp"), _tab("rt", "rt"),
    _tab("exp2", "exp2"), _tab("math", "math"), _tab("refs", "refs"),
    {"name": "infopanel", "steps": [("tab", "p2"), ("js", """() => {
        const g=[...document.querySelectorAll('g.node,[data-node]')];
        const t=g.find(e=>/MCL|BCL-2|AKT/i.test(e.textContent||''));
        t && t.dispatchEvent(new MouseEvent('click',{bubbles:true}));}""")]},
    {"name": "settings", "steps": [("tab", "p2"), ("js", """() => {
        const b=document.querySelector('#gear,[aria-label*="Settings" i],.gear');
        b && b.click();}""")]},
    {"name": "dark", "steps": [("theme", "dark"), ("tab", "p3")], "scheme": "dark"},
    {"name": "explore_pair", "steps": [("tab", "exp2")], "full": True,
     "viewport": {"width": 1440, "height": 1100}},
    {"name": "explore_triple", "steps": [("tab", "exp2"), ("js", """() => {
        const b=[...document.querySelectorAll('#v-exp2 input[type=checkbox]')]
          .find(c=>{const r=c.closest('tr,div,label'); return r&&/venetoclax/i.test(r.textContent);});
        if(b && !b.checked) b.click();}""")], "full": True,
     "viewport": {"width": 1440, "height": 1100}},
    {"name": "phone_portrait", "viewport": {"width": 390, "height": 844},
     "mobile": True},
    {"name": "phone_landscape", "viewport": {"width": 844, "height": 390},
     "mobile": True},
    {"name": "tablet_portrait", "viewport": {"width": 834, "height": 1112}},
    {"name": "tablet_landscape", "viewport": {"width": 1112, "height": 834}},
]

# ------------------------------------------------------------------ content
C = []
def part(title, lede): C.append(("part", title, lede))
def sec(title, blocks): C.append(("sec", title, blocks))

# =========================================================== PART A
part("Installing and opening",
     "The application is one HTML file and the folder beside it. There is nothing "
     "to compile and no account to create. This part covers opening it, installing "
     "it as an app on each kind of device, and what to do when something does not work.")

sec("What it takes to run", [
 ("p", "The application asks very little. It is a single HTML file with the model "
       "inside it, so any browser released in the last several years opens it from a "
       "double-click, with no installation and no network connection. It recomputes on "
       "each change in a few milliseconds. There is no minimum memory or processor "
       "worth quoting: if the machine runs a current browser, it runs this."),
 ("p", "Installing it as an app is the only place a version matters. On iPhone and "
       "iPad that needs iOS or iPadOS 16.4 or later; on a Mac, Safari needs macOS "
       "Sonoma 14 or later. Part 1 gives the steps for every platform."),
 ("h", "If you want to run the analysis code"),
 ("p", "The `analysis/` folder holds the scripts that produced every number in the "
       "companion manuscript. Running them needs Python 3.9 or newer with SciPy, NumPy "
       "and pdfplumber installed, and Matplotlib as well for the figure scripts. The "
       "reported results were produced on Python 3.13.18 with SciPy 1.18.1, NumPy "
       "2.5.3, pdfplumber 0.11.10 and Matplotlib 3.11.2."),
 ("p", "Hardware is not a constraint. The heaviest script holds under 100 megabytes of "
       "memory, and the whole folder runs end to end in about twelve minutes on two "
       "cores at 2.1 GHz, which is slower than most laptops. Nothing needs a graphics "
       "processor and nothing runs in parallel, so a faster machine simply finishes "
       "sooner. `analysis/README.md` lists what each script produces and how long it "
       "takes."),
 ("note", "The analysis reads published trial reports, which are under publisher "
          "copyright and are not included. You supply your own copies and point the "
          "code at them with one environment variable; `analysis/README.md` says how, "
          "and names the article each file corresponds to. Everything except the "
          "survival-curve scripts runs without them."),
])

sec("What is in the package", [
 ("p", "Everything the application needs sits in one folder. These are the parts you "
       "will touch; the rest are supporting files the page loads for itself."),
 ("table", ["File or folder", "What it is"], [
   ["`index.html`", "The whole application, in one self-contained file. Double-click it, "
    "or serve the folder from a web host. It works offline."],
   ["`video/`", "The video guide, its 19 caption tracks and the player page. Open "
    "`video/Video_Guide.html`, or reach it from the application's info panel."],
   ["`Instruction_Manual.pdf`", "This document."],
   ["`README.md`", "What each file is, and how the model is laid out."],
   ["`PUBLISHING.md`", "Putting the folder on GitHub and turning on GitHub Pages."],
   ["`ZENODO_DEPOSIT.md`", "Archiving the release and obtaining a citable DOI."],
   ["`model/`", "The reference Python implementation the page is checked against."],
   ["`js/`", "The model as a standalone JavaScript module, and its parameter file."],
   ["`tools/`", "Scripts that rebuild the video, the icons and this manual, and the "
    "check that reports when the video has gone stale."],
   ["`icons/`, `manifest*.webmanifest`, `favicon.ico`", "Icons and metadata, used when "
    "the application is installed."],
 ]),
 ("note", "Earlier versions of this manual listed a desktop build, a documents folder "
          "and a separate video archive. Those were removed when the package was "
          "flattened. If you are looking for them, they are gone, and `index.html` "
          "does what the desktop build used to do."),
])

sec("Opening it without installing anything", [
 ("p", "Two ways, and neither needs a network connection once you have the folder."),
 ("ol", [
   "**From the folder.** Double-click `index.html`. It opens in your default browser. "
   "Nothing is installed. Your settings are remembered by that browser.",
   "**From the web.** If the folder has been published to GitHub Pages, open the "
   "address it was published at. This is the version to send other people, because "
   "they get a link rather than a file.",
 ]),
 ("p", "Opening the file directly and opening the published page give the same "
       "application. The only differences are that the published page can be "
       "installed as an app, and that it updates when the author republishes it."),
 ("fig", "header", "The title bar and the tab strip. Thirteen tabs run from Phase 0 "
                   "through to References."),
])

sec("Installing it as an app", [
 ("p", "Installing puts an icon on the home screen or in the dock, opens the "
       "application in its own window without browser toolbars, and keeps it "
       "working offline. It requires the published web address, not the local file."),
 ("note", "Installation is per browser. An app installed from Edge is separate from "
          "one installed from Chrome. Nothing is downloaded from an app store, and "
          "nothing is submitted to Apple or Google."),
 ("h", "iPhone"),
 ("ol", [
   "Open the published address in **Safari**. Other browsers on iPhone may offer "
   "this too, but Safari is the one Apple documents.",
   "Tap the **Share** button, the square with an arrow pointing up, in the toolbar.",
   "Scroll the share sheet and tap **Add to Home Screen**.",
   "Edit the name if you want to, then tap **Add**.",
 ]),
 ("p", "Requires iOS 16.4 or later for a full installation. On earlier versions the "
       "same steps add an icon that opens the page in the browser."),
 ("h", "iPad"),
 ("p", "Identical to iPhone: Safari, then **Share**, then **Add to Home Screen**, "
       "then **Add**. Requires iPadOS 16.4 or later. The application lays itself "
       "out for the larger screen on its own; see Part F."),
 ("h", "Android phone and tablet"),
 ("ol", [
   "Open the published address in **Chrome**.",
   "To the right of the address bar, tap **More**, the three-dot icon.",
   "Tap **Install and create shortcut**, then **Install**.",
   "Follow the prompt.",
 ]),
 ("h", "Windows, in Microsoft Edge"),
 ("ol", [
   "Open the published address in **Edge**.",
   "In the address bar, click the **App available** icon.",
   "Click **Install**.",
 ]),
 ("p", "The install dialog offers **Pin to Start**, and the dialog that follows "
       "offers **Auto-start on device login**. Neither is needed."),
 ("h", "Windows or Mac, in Google Chrome"),
 ("ol", [
   "Open the published address in **Chrome**.",
   "At the top right, click **More**, the three-dot icon, then "
   "**Cast, save, and share**, then **Install page as app**.",
   "On some sites an **Install** icon appears in the address bar instead, which "
   "does the same thing.",
   "Follow the prompt.",
 ]),
 ("h", "Mac, in Safari"),
 ("ol", [
   "Open the published address in **Safari**.",
   "From the menu bar, choose **File**, then **Add to Dock**. You can also click "
   "the **Share** button in the toolbar and choose **Add to Dock**.",
   "Type the name you want, then click **Add**.",
 ]),
 ("p", "Requires macOS Sonoma 14 or later. The app is saved to the Applications "
       "folder inside your home folder, and opens from the Dock or from Spotlight."),
 ("note", "Firefox does not install web apps without an extension. Use Safari, Chrome "
          "or Edge."),
])

sec("How updates reach you", [
 ("p", "An installed copy checks for a new version each time you open it with a "
       "network connection. If the author has republished, you get the new version "
       "on that open or the next one."),
 ("p", "A copy opened from a local `index.html` file never updates. It is a snapshot "
       "of the day you received it. If you are checking a number against the "
       "manuscripts, use the published address."),
 ("p", "To force a refresh, close the app completely and reopen it. If that fails, "
       "open the published address in an ordinary browser tab and reload."),
])

sec("If something does not work", [
 ("table", ["What you see", "What to do"], [
   ["The file will not open, or opens as text",
    "Right-click it and choose Open With, then your browser. Some mail clients "
    "rename the file; make sure it still ends in `.html`."],
   ["Windows warns that the file came from the internet",
    "Right-click the folder, choose Properties, tick Unblock, then Apply. Do this "
    "once, on the folder, before opening."],
   ["The figure is blank or the page looks unstyled",
    "The browser is too old. Use a current Chrome, Edge, Safari or Firefox."],
   ["No install option appears",
    "You are opening the local file rather than the published address, or the "
    "browser does not install web apps. See the previous section."],
   ["The video will not play",
    "Open `video/Video_Guide.html` directly. If you are viewing over a network, "
    "the server must support byte ranges, which GitHub Pages does."],
   ["Numbers differ from the manuscripts",
    "Check the build date under the title against the one the paper cites. A local "
    "file does not update."],
 ]),
])

# =========================================================== PART B
part("Reading the figure",
     "The four phase tabs carry the mechanism. Everything in them is encoded: the "
     "colour of a bubble is its activity, the shape of an arrow is the strength of "
     "the evidence behind it, and what is faded is not involved in the phase you "
     "are looking at.")

sec("The screen at a glance", [
 ("p", "The title bar holds the build date and the two agents. Below it, thirteen "
       "tabs in four groups: the four phases, two comparison views, four delivery "
       "views, the model and its references."),
 ("table", ["Tab", "What it holds"], [
   ["Phase 0 · Healthy", "A healthy mature B cell, drawn with only the components the argument turns on."],
   ["Phase 1 · B-CLL", "A CLL cell in its protective niche, with the survival signals that hold MCL-1 up."],
   ["Phase 2 · Quercetin", "Priming. Quercetin lowers MCL-1; each orange Q marks a target it blocks."],
   ["Phase 3 · Fludarabine", "Execution. Fludarabine raises the activator pool against a lowered buffer."],
   ["Compare", "Two, three or four phases side by side, overlaid, in a row or in a grid."],
   ["What Changes", "A table of only the nodes whose state differs between the phases you pick."],
   ["LNP Design", "The lipid nanoparticle, component by component, and how it is formed."],
   ["Uptake", "The seven stages from circulation to escape into the cytosol."],
   ["Exposure", "Concentration against time for each delivery route."],
   ["Routes", "What delivery changes, and what it does not."],
   ["Explore", "Build any combination of agents and routes and read the result."],
   ["Mathematics", "The model set out in full, with the combinations table."],
   ["References", "Every source, with links."],
 ]),
 ("fig", "p0", "Phase 0. The healthy cell, as the figure opens."),
])

sec("The four phases", [
 ("p", "The four phases are one argument in four pictures. Read them in order the "
       "first time."),
 ("p", "**Phase 1** is where the disease lives. Survival signals arrive from outside "
       "through several ligand-dependent pathways, and those signals are what keep "
       "MCL-1 high. This is not an intrinsic property of the cell so much as "
       "something its environment does to it."),
 ("fig", "p1", "Phase 1. The CLL cell in its niche, with the incoming survival signals."),
 ("p", "**Phase 2** is priming. Quercetin lowers MCL-1, the buffer that soaks up the "
       "cell's own death signals. Nothing dies at this point: the model has quercetin "
       "alone killing 0.0036 of the population against an untreated baseline of "
       "0.0034. What changes is how close the cell now sits to its threshold."),
 ("fig", "p2", "Phase 2. Priming. Each orange Q marks a target quercetin blocks."),
 ("p", "**Phase 3** is execution. Fludarabine raises the activator pool. Because the "
       "buffer is already down, more of that activator is free, and free activator "
       "is what the hazard follows."),
 ("fig", "p3", "Phase 3. Execution against a lowered buffer."),
])

sec("What the colours and arrows mean", [
 ("p", "Every bubble is coloured by its activity on a five-level scale, shown in the "
       "legend above the figure."),
 ("table", ["Level", "Colour", "Meaning"], [
   ["1 Blocked or inhibited", "Slate grey, dashed rim", "Switched off by an inhibitor, a blockade or sequestration"],
   ["2 Low", "Pale yellow", "Below the healthy resting level"],
   ["3 Basal", "Amber", "The healthy resting level"],
   ["4 High", "Orange", "Activated above baseline"],
   ["5 Hyperactive", "Red", "Strongly or constitutively activated, typical of the CLL niche"],
   ["Absent or cleared", "White, dotted outline, italic label", "The protein is not present"],
 ]),
 ("p", "Arrows carry two kinds of information at once. A blue arrow activates and a "
       "red bar inhibits; separately, **a solid line rests on direct evidence and a "
       "dashed line is proposed**. That second distinction is the one to watch, "
       "because it separates what is established from what the model asserts."),
 ("p", "Anything faded is not significantly involved in the phase you are looking at. "
       "Thickness carries weight: a thick arrow is dominant, a faint one is basal."),
])

sec("Opening a node", [
 ("p", "Click or tap any bubble, receptor, organelle, label or arrow. Its notes open "
       "beside the figure: what state it is in across all four phases, the mechanism, "
       "and the peer-reviewed sources behind it."),
 ("fig", "infopanel", "A node's notes, opened from the figure."),
 ("p", "This is the quickest way to check a claim. If a node's state in Phase 2 looks "
     "surprising, the panel says why it is drawn that way and what the assertion rests on. At "
     "the bottom of every panel, **Customize This Item** changes only that item: its size, its "
     "label and its colour."),
])

# =========================================================== PART C
part("Comparing phases",
     "Two views answer the question the four separate pictures make hard: what "
     "actually changed between them.")

sec("Compare", [
 ("p", "Tick the phases you want, then choose how to place them: overlaid on one "
       "another, lined up in a row, or arranged in a grid. The highlight window "
       "sweeps the same region of the cell across every phase at once, which is "
       "the only honest way to compare a region by eye."),
 ("fig", "cmp", "Compare, with the phases placed side by side."),
])

sec("What Changes", [
 ("p", "The same question, reduced to a table: only the nodes whose state differs "
       "between the phases you chose. Each row names the node, gives its state in "
       "each phase with a short reason, and marks the direction of travel."),
 ("fig", "delta", "What Changes. Only the rows that differ."),
 ("p", "Tick **Changed Nodes Only** to drop everything that stays put. Click a row "
       "to open that node in the diagram. If you want one view of the mechanism "
       "rather than four, this is it."),
])

# =========================================================== PART D
part("Getting the drugs in",
     "Four tabs on delivery, which is half the work because the obstacle quercetin "
     "ran into is pharmacokinetic rather than pharmacodynamic. The agent was never "
     "shown not to work; it was shown not to arrive.")

sec("LNP Design", [
 ("p", "The particle, component by component. Choose the drug, then the route, then "
       "whether to see the assembled particle or the chemistry that forms it."),
 ("fig", "asm", "LNP Design, showing the ROR1-targeted fludarabine phosphate particle."),
 ("table", ["Control", "What it does"], [
   ["Quercetin / Fludarabine Phosphate", "Which payload the particle carries."],
   ["Untargeted / ROR1-targeted", "Whether cirmtuzumab is post-inserted on the DSPE-PEG."],
   ["Particle / Complex Formation", "The assembled particle, or the drug-lipid chemistry one reaction at a time."],
   ["Zoom controls, SVG, PNG", "Scale the figure, or export it."],
 ]),
 ("p", "The panel on the right names every component and gives the nominal "
       "specification: organic phase ratio, encapsulation efficiency, size and "
       "polydispersity, release trigger. The figures are schematic and not to scale, "
       "and the specification is nominal rather than measured. The open question, "
       "stated on the figure, is the radial location of the payload."),
])

sec("Uptake", [
 ("p", "Seven stages, from circulating particle to payload in the cytosol. Drag the "
       "stage slider or press **Play**."),
 ("fig", "up", "Uptake, at stage one of seven."),
 ("ol", [
   "**Circulation.** The particle circulates with its PEG corona intact.",
   "**PEG shedding.** DMG-PEG-2000 sheds over hours; the DSPE-PEG carrying "
   "cirmtuzumab does not.",
   "**ROR1 engagement.** The antibody binds the receptor CLL cells carry and normal "
   "B cells do not.",
   "**Internalisation.**",
   "**Early endosome.**",
   "**Late endosome.** Acidification protonates the ionisable lipid.",
   "**Escape to cytosol.** The payload is released where it can act.",
 ]),
 ("p", "The panel at each stage gives the pH and the fraction of payload released, "
       "and the right-hand list says what cytosolic release unlocks: for fludarabine "
       "phosphate, bypassing CD73 dephosphorylation, bypassing the hENT1/2 and "
       "hCNT3 transporters, bypassing the dCK activation step, and arriving already "
       "phosphorylated. None of that is available while the payload is still inside "
       "a vesicle."),
 ("note", "The stage order is established from the lipid nanoparticle literature. "
          "The rates are not measured for these formulations. The application says "
          "so under the figure, and so does this manual."),
])

sec("Exposure", [
 ("p", "Concentration against time, as a fraction of the dose reaching the cytosol "
       "of a CLL cell, for each of the three routes. Choose the drug; set the "
       "release half-life and the priming interval."),
 ("fig", "exp", "Exposure for fludarabine phosphate under three delivery routes."),
 ("p", "Encapsulation does exactly one thing in this model: it replaces a sharp peak "
       "with a depot that releases slowly. From that single change the practical "
       "rule follows. Encapsulate the agent whose effect accumulates with exposure; "
       "give as a sharp bolus the agent whose effect follows how much is bound at "
       "that instant. Quercetin is the first kind, fludarabine is nearer the second, "
       "which is why the leading pair in the combinations table is encapsulated "
       "quercetin with ordinary fludarabine."),
 ("p", "**Find Optimum** sets the release half-life to the value that maximises the "
       "intracellular area under the curve for the drug and route shown."),
])

sec("Routes", [
 ("p", "Three sub-views: the routes themselves, a comparison of all three, and the "
       "derivation of each phase state from the infusion case."),
 ("fig", "rt", "Compare Routes. The combination index against fraction affected, and "
               "the share of cells receiving both drugs."),
 ("p", "This tab exists to prevent one specific error, and it is worth stating twice. "
       "**A combination index belongs to the drug pair and to their mechanisms. "
       "Encapsulating two drugs does not make them more synergistic with each other.** "
       "What delivery decides is how many cells experience the combination at all."),
 ("note", "The application states one caveat here, and this manual repeats it. On the targeted "
     "route the anti-ROR1 antibody is itself an active agent at the dose carried, so the index "
     "that properly applies there is a three-agent one. The two-drug curve is an incomplete "
     "description of that route.", "warn"),
 ("table", ["Route", "Both drugs", "One only", "Neither"], [
   ["Infusion", "25%", "50%", "25%"],
   ["Untargeted LNP", "10%", "57%", "33%"],
   ["ROR1-targeted", "73%", "26%", "1%"],
 ]),
 ("p", "Under infusion only a quarter of cells receive both drugs; the rest get "
       "monotherapy or nothing, and in those the measured index is never expressed. "
       "Targeting raises that share roughly threefold. The argument for the carrier "
       "is not a better index but a larger fraction of cells in which the index "
       "applies."),
])

# =========================================================== PART E
part("The model",
     "Two tabs carry the quantitative argument. Explore lets you build any "
     "combination and read the result; Mathematics sets out the equations that "
     "produce it. Both run the model in your browser rather than looking up "
     "stored results, so a number in the manuscripts can be reproduced live.")

sec("Explore: building a combination", [
 ("p", "Tick the agents you want, set a delivery route and a start time for each, "
       "and the page recomputes on every change."),
 ("fig", "explore_pair", "Explore, with quercetin and fludarabine selected."),
 ("p", "Eight agents are offered, in three mechanism classes. Two agents from the "
       "same class largely duplicate each other; two from different classes compose, "
       "and that is the model's account of why a combination is worth more than its "
       "parts."),
 ("table", ["Class", "What it does", "Agents"], [
   ["Lowers MCL-1", "Reduces the buffer that absorbs the cell's death signals",
    "Quercetin, ibrutinib, acalabrutinib, zanubrutinib"],
   ["Occupies BCL-2", "Blocks the other anti-apoptotic buffer", "Venetoclax"],
   ["Raises the activator", "Increases the pool of molecules that trigger death",
    "Fludarabine, bendamustine, chlorambucil"],
 ]),
 ("note", "The companion manuscript reports a nine-agent scan. It counts free and "
          "encapsulated quercetin as two entries; the Explore tab offers eight "
          "molecules and a separate route control, which covers the same ground."),
 ("h", "The two readouts"),
 ("p", "**Killed fraction** is the proportion of the cell population dead at 96 "
       "hours. **Dose-limiting burden** is the weighted adverse-event load on "
       "whichever organ system is worst affected, and the panel names that system. "
       "It is the burden on that one system, not the total across all of them, "
       "because it is the worst-affected system that fixes the dose."),
 ("h", "Three things worth trying"),
 ("ol", [
   "**Separate the two doses.** Quercetin with fludarabine kills 0.276 against a "
   "hematological burden of 611. Each agent row ends in a small box holding the hours "
   "after the first agent at which that one is given. Put 18 in fludarabine's and the "
   "killed fraction falls to 0.261. Zero is the optimum, and every row opens there.",
   "**Add venetoclax.** The killed fraction rises to 0.460 and the burden rises from "
   "611 to 2061. More kill, bought with more toxicity, which is the trade the "
   "efficiency ordering is about.",
   "**Switch the toxicity basis.** With venetoclax added, counting per treatment-month "
   "rather than by crude incidence reads the same burden as 545, and the "
   "dose-limiting system moves from hematological to cardiac and pulmonary.",
 ]),
 ("fig", "explore_triple", "Explore with venetoclax added to the pair."),
 ("p", "The third of these is not a small effect. The trials behind these vectors ran from 0.74 "
     "months to 38.3, a fiftyfold spread, so crude incidence flatters a briefly given agent "
     "while dividing by duration over-corrects a fixed-course one. The two conventions "
     "genuinely disagree, and both manuscripts report both and rest only on what holds under "
     "either."),
])

sec("Mathematics", [
 ("p", "The model in full: two buffers, one activator pool, free activator solved by "
       "competitive binding, and a hazard that follows it. Every equation in the "
       "papers is here in order, each with a plain sentence saying what it is for "
       "and a **Why This Form** note giving the reasoning."),
 ("fig", "math", "The Mathematics tab."),
 ("h", "The mechanism in one calculation"),
 ("p", "If the equations are hard going, this one worked case carries the whole "
       "argument and can be checked with a calculator. Take an untreated CLL cell. "
       "The two buffers sit at 1.0 and 2.0 and the total activator at 1.8, in units "
       "of the healthy-cell MCL-1 level. Solving the conservation relation gives a "
       "free activator concentration of 0.002988: MCL-1 is holding 0.599 and the "
       "BCL-2 pool 1.198, so only about 0.17 percent of the activator present is "
       "free to act. That free concentration produces a hazard rate of 3.53 times "
       "ten to the minus five per hour, and over 96 hours a killed fraction of "
       "0.0034, which is the untreated baseline every result is measured against."),
 ("p", "Now halve MCL-1 to 0.5 and change nothing else. No drug is present in this "
       "calculation and no activator has been added; one buffer has been reduced. "
       "Free activator rises to 0.005091, which is 1.70 times its former value, the "
       "hazard rate to 1.02 times ten to the minus four per hour, 2.88 times its "
       "former value, and the killed fraction over the same window from 0.0034 to "
       "0.0097. Lowering one buffer, with no change to the activator pool at all, "
       "nearly trebles the rate at which cells die. Everything the model does with "
       "sequence is an elaboration of that one effect, with the buffer falling and "
       "recovering over time instead of being halved by hand."),
 ("note", "The same calculation is set out in Section 2.9 of the kinetic manuscript. "
          "You can reproduce it on the Mathematics tab by moving the activator and "
          "MCL-1 sliders and reading the free-activator output."),
 ("p", "**One parameter is fitted**: the hazard scale, set so that fludarabine alone "
       "kills a quarter of the cells. Every other number on the page is a prediction. "
       "The page agrees with the reference Python implementation to within 5.2 parts "
       "per million of killed fraction across 161 combinations."),
 ("p", "Two things on this tab are worth finding. The **combinations table** ranks "
       "every pairing by kill per unit of dose-limiting burden, and it is where the "
       "efficiency claim lives: fludarabine with encapsulated quercetin leads at "
       "0.452 against 0.409 for fludarabine alone, while on killed fraction alone "
       "the venetoclax pairings win. Both columns come from the same run."),
 ("p", "The panel headed **What the favorable reading rests on** states the "
       "falsifier. The whole efficiency case depends on quercetin carrying no "
       "marrow burden. Give it one, and the advantage over fludarabine alone "
       "disappears once it reaches 63.5 units, which is 611 × (0.276 / 0.250 - 1) "
       "on the figures in the table above. That evidence is a single 51-patient "
       "phase I study from 1996."),
 ("note", "Sequence is absent from the equations. Nothing in them says which drug "
          "goes first. Order appears only because each drug's effect has a shape in "
          "time, and those shapes overlap differently depending on when each starts. "
          "This is why the model does not support sequential administration even "
          "though the mechanism is a sequence inside the cell."),
])

sec("References", [
 ("p", "Every source behind the node notes, in APA 7, with DOI links where they have "
       "been verified and a PubMed title search where they have not."),
 ("fig", "refs", "The References tab."),
 ("note", "Confirm volume and page details against the original before quoting any "
          "of these in a manuscript."),
])

# =========================================================== PART F
part("Settings, screens and output",
     "What you can change, how the application behaves on a phone or tablet in "
     "either orientation, and how to get a figure out of it.")

sec("Settings", [
 ("p", "The gear icon opens a panel of seventeen collapsible sections. Click a "
       "heading to open it; **Collapse All** closes them again."),
 ("fig", "settings", "The settings panel, with its sections collapsed."),
 ("table", ["Section", "What it changes"], [
   ["Cell Shape", "Classic, with pathways in columns C1 to C8; Oval; or Circle."],
   ["Delivery Route", "Which route the phase figures are drawn for."],
   ["Organelles", "Which organelles are drawn, and their shape."],
   ["Display", "Density, and what is shown alongside the figure."],
   ["Theme", "Light, Dark or Device. See below."],
   ["Colors", "The activity colour scheme and the organelle palette."],
   ["Sizes and Arrows", "Node size, arrow weight and corner style."],
   ["Hover Glow", "Whether pointing at an item highlights it and its arrows."],
   ["Labels", "Label size, and which labels are shown at all."],
   ["Transparency", "Fading of items not involved in the current phase."],
   ["Animation", "Speed of the compare sweep and the uptake play control."],
   ["Page Layout", "Fit This Screen, or the full Desktop Layout."],
   ["Full Screen", "What is hidden when the figure fills the display."],
   ["Focus Pathways", "Show only the pathways you select."],
   ["App Title and Icon", "Which of the four icon designs is used when installed."],
   ["Save, Defaults and Sharing", "Save the current settings, restore them, or send them to someone."],
   ["Export (Single-Phase View)", "Format and paper size for export."],
 ]),
])

sec("Light and dark", [
 ("p", "Theme offers **Light**, **Dark** and **Device**. Device follows the system "
       "setting and changes with it."),
 ("fig", "dark", "Phase 3 in the dark theme."),
 ("p", "The activity colours do not change between themes. Blocked is the same grey "
       "and hyperactive the same red in both, because those colours carry meaning "
       "and shifting them with the theme would change what the figure says. What "
       "changes is the background, the chrome and the text."),
])

sec("Portrait and landscape, phones and tablets", [
 ("p", "The application lays itself out for the screen it is on, in either "
       "orientation, and rearranges when you rotate the device. There is nothing to "
       "set: rotate, and the figure is refitted within about a second."),
 ("fig", "phone_portrait", "A phone held upright."),
 ("p", "On a short screen, which in practice means a phone or a small tablet held "
       "sideways, the application compresses its own furniture to leave room for "
       "the figure. The long title is hidden, since the tab strip already names the "
       "phase; the toolbar and the legend tighten; and the figure is then scaled to "
       "fit the height that is left as well as the width. The whole figure stays on "
       "screen rather than running past the bottom."),
 ("fig", "phone_landscape", "The same phone turned sideways. The title is hidden and "
                            "the figure is fitted to the remaining height."),
 ("p", "A phone in landscape is a wide, short window and the cell figure is nearly "
       "square, so it is fitted to the height and centred, with space either side. "
       "That is the figure being wholly visible rather than partly visible and "
       "larger; pinch to zoom if you want detail."),
 ("fig", "tablet_landscape", "A tablet in landscape, with the reading notes beside "
                             "the figure."),
 ("p", "A tablet has room for the figure and the notes panel together in landscape, "
       "and in portrait it places the notes below the figure, where you scroll to "
       "them."),
 ("h", "When you would rather have the computer layout"),
 ("p", "Under **Page Layout**, **Desktop Layout** gives the full computer "
       "arrangement, figure and notes side by side, scaled down to the screen; "
       "pinch to zoom in. Choosing it switches off the compression described above, "
       "on the understanding that you asked for the desktop layout deliberately. "
       "**Fit This Screen** returns to the arrangement for the device."),
 ("note", "One figure cannot shrink indefinitely. The Routes diagram has a minimum "
          "scale below which its labels stop being readable, so on a phone in "
          "landscape it pans inside its own panel rather than shrinking into "
          "illegibility. The page still fits the screen; that one figure is "
          "scrollable within its frame."),
])

sec("Full screen", [
 ("p", "The full-screen control hides everything except the figure. On a phone this "
       "is the way to read the diagram in detail: go full screen, then pinch and "
       "pan. Move the pointer to the top, or tap there, to bring the rows back. "
       "What is hidden is configurable under **Full Screen** in settings."),
])

sec("Saving, defaults and sharing", [
 ("p", "Your settings are remembered by the browser that opened the application. A "
       "different browser, or the same application installed separately, starts "
       "from the defaults."),
 ("p", "Under **Save, Defaults and Sharing** you can save the current state as your "
       "default, restore the original defaults, or build a link that carries your "
       "settings so that someone opening it sees what you see. The link needs the "
       "published web address; it cannot point at a file on your own computer."),
])

sec("Exporting a figure", [
 ("p", "Every figure panel has **SVG** and **PNG** buttons. SVG is the one to take "
       "into a manuscript or a slide: it is a vector, so it stays sharp at any size "
       "and its text stays text. PNG is a picture, fixed at the resolution it was "
       "written at."),
 ("p", "For the phase figures, **Export (Single-Phase View)** in settings sets the "
       "format and the paper size for a full-page export."),
 ("note", "The figures in this manual were exported from the application at the "
          "build date on its title bar. If the application has moved on, regenerate "
          "this document with `python3 tools/manual.py` rather than trusting the "
          "pictures here."),
])

sec("The video guide", [
 ("p", "A seven-minute guided tour, reached from the application's info panel or by "
       "opening `video/Video_Guide.html`. It covers all thirteen tabs and, unlike "
       "this manual, it makes the argument rather than describing the controls: "
       "what the work claims, what it does not, and the one number the case rests on."),
 ("p", "**It has no spoken narration.** Captions carry the commentary and are on by "
       "default. Subtitles are available in nineteen languages; only the English "
       "track was written by hand, and every other is unreviewed machine translation, "
       "marked as such in the language list. Where a translated caption and the "
       "English one disagree, the English one is the record."),
 ("p", "Twenty marks are listed below: eleven chapters in bold, with the nine "
       "points beneath them where the view changes. All twenty are clickable in "
       "the player, and the same marks are embedded in the MP4 itself, so VLC, "
       "QuickTime and any other player that reads chapters will show them in a "
       "downloaded copy as well."),
 ("chaptable", None, None),
 ("p", "The player offers three quality settings and a chapter list. One download is "
       "offered, an MP4 at 1080p with the English captions embedded, so the file "
       "stays readable away from the page."),
 ("note", "Earlier versions of this manual described a narrated video with four "
          "download formats and eighteen subtitle languages. None of that was "
          "accurate. The description above matches what ships."),
])

sec("Citing this", [
 ("p", "`CITATION.cff` in the package carries the citation metadata, which GitHub "
       "reads and offers as a formatted citation. On deposit the archive issues a "
       "DOI; `ZENODO_DEPOSIT.md` explains the process and the difference between "
       "the concept DOI, which always resolves to the newest version, and a version "
       "DOI, which pins one exact release. Cite the concept DOI unless you need a "
       "reader to see precisely the version you saw."),
])

CONTENT = C
