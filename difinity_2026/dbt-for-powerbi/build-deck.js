// Generates stop-writing-code.pptx (DIFINITY 2026). Never edit the pptx by hand: change this file and rebuild.
//   NODE_PATH=<dir with pptxgenjs 3.12.0>/node_modules node build-deck.js
//   then: powershell ../../analytics-as-code/animate.ps1 -Deck <full path to the pptx>   (adds the click animations)
// Look = the DIFINITY template (banner, logos, footer) rebuilt on masters; images come from img/.
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("C:/Users/mdjouallah/.claude/skills/synced/96ccf6bb-e63d-44da-a58c-307ede8bc5dd_74b3cd02-1017-48f0-873d-842937303a4b/pptx/scripts/apply_theme.js");

const HERE = "C:/git/presentations/difinity_2026/dbt-for-powerbi/";
const OUT = process.env.OUT || HERE + "stop-writing-code.pptx";

const INK = "1F2937", GRAY = "6B7280", LIGHT = "F3F4F7", LINE = "D1D5DB";
const BLUE = "0057E7", CYAN = "00A6B8", MAGENTA = "D61BC4", PURPLE = "7F1D9B", RED = "D92D3A", GREEN = "1E9E5A";
const THEME = {
  name: "Difinity 2026", headFontFace: "Calibri", bodyFontFace: "Calibri",
  colors: { dk1: INK, lt1: "FFFFFF", dk2: GRAY, lt2: LIGHT, accent1: BLUE, accent2: CYAN, accent3: MAGENTA,
            accent4: PURPLE, accent5: RED, accent6: GREEN, hlink: BLUE, folHlink: PURPLE },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.title = "Stop writing code";
pres.author = "Mimoune Djouallah";
pres.theme = { headFontFace: "Calibri", bodyFontFace: "Calibri" };
const W = 13.333, H = 7.5, M = 0.7;

const chrome = [
  { image: { path: HERE + "img/banner.png", x: 0, y: 0.3, w: 10.75, h: 0.07 } },
  { image: { path: HERE + "img/logo.jpg", x: 10.84, y: 0.04, w: 2.42, h: 0.67 } },
  { image: { path: HERE + "img/logo.jpg", x: 10.77, y: 6.97, w: 1.66, h: 0.46 } },
  { text: { text: "https://difinity.co.nz", options: { x: 0.31, y: 7.02, w: 3.5, h: 0.4, fontSize: 14, color: INK, fontFace: "Calibri", margin: 0 } } },
  { text: { text: "2026", options: { x: 12.43, y: 7.0, w: 0.8, h: 0.4, fontSize: 18, color: INK, fontFace: "Calibri", margin: 0 } } },
];
pres.defineSlideMaster({
  title: "CONTENT", background: { color: "FFFFFF" },
  objects: [...chrome, { placeholder: { options: { name: "title", type: "title", x: M, y: 0.8, w: W - 2 * M, h: 0.85, fontSize: 36, bold: true, color: INK, fontFace: "Calibri", align: "left", valign: "middle", margin: 0 }, text: "" } }],
});
pres.defineSlideMaster({ title: "BLANK", background: { color: "FFFFFF" }, objects: chrome });

// ---------- helpers ----------
let n = 0, STEP = 0, PARA = false;
// at(k): what is added next appears on click k of its slide (para: one click per paragraph); 0 = always there
const at = (k, para = false) => { STEP = k; PARA = para; };
const name = () => (STEP ? `a${STEP}${PARA ? "p" : ""}_obj${++n}` : `obj${++n}`);
const slide = (master = "CONTENT", title) => {
  at(0);
  const s = pres.addSlide({ masterName: master });
  if (title) s.addText(title, { placeholder: "title" });
  return s;
};
const T = (s, text, x, y, w, h, o = {}) => s.addText(text, { x, y, w, h, fontSize: 24, color: INK, margin: 0, isTextBox: true, objectName: name(), ...o });
const box = (s, text, x, y, w, h, o = {}) => s.addText(text, {
  x, y, w, h, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1, fill: { color: o.fill || LIGHT },
  line: { color: o.line || o.fill || LINE, width: 1.25 }, fontSize: o.fontSize || 22, color: o.color || INK, bold: !!o.bold,
  align: "center", valign: "middle", margin: 0.1, objectName: name(),
});
const arrow = (s, x1, y1, x2, y2, o = {}) => s.addShape(pres.shapes.LINE, {
  x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), flipH: x2 < x1, flipV: y2 < y1,
  line: { color: o.color || GRAY, width: o.width || 2.5, endArrowType: "triangle", beginArrowType: o.both ? "triangle" : undefined, dashType: o.dash },
  objectName: name(),
});
const caption = (s, text, o = {}) => T(s, text, M, 6.2, W - 2 * M, 0.5, { fontSize: 22, color: o.color || GRAY, bold: !!o.bold, align: o.align || "left", ...o });
// code panel: the panel is always there, the code lines appear one per click (para) when step > 0
const codePanel = (s, lines, y, h, step, fontSize = 20) => {
  at(0);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y, w: W - 2 * M, h, fill: { color: LIGHT }, line: { color: LINE, width: 1 }, rectRadius: 0.08, objectName: name() });
  at(step, !!step);
  s.addText(lines.map((l, i) => ({ text: l, options: { breakLine: i < lines.length - 1 } })), {
    x: M + 0.3, y: y + 0.2, w: W - 2 * M - 0.6, h: h - 0.4, fontFace: "Consolas", fontSize, color: INK, valign: "top", margin: 0, isTextBox: true, objectName: name(),
  });
  at(0);
};

// ---------- 1. title ----------
{
  const s = slide("BLANK");
  T(s, "Getting started with Python notebooks in Fabric", M, 2.0, W - 2 * M, 1.8, { fontSize: 48, bold: true, valign: "bottom" });
  T(s, "…and why you should stop writing code in them", M, 3.95, W - 2 * M, 0.7, { fontSize: 28, color: MAGENTA });
  T(s, "Mimoune Djouallah", M, 5.5, W - 2 * M, 0.5, { fontSize: 22, bold: true });
  s.addNotes("Same talk as the abstract: how to use Python notebooks in Fabric. The answer is: for very little.");
}

// ---------- 2. architect ----------
{
  const s = slide("BLANK");
  T(s, "Start acting like architects,", M, 2.2, W - 2 * M, 1.1, { fontSize: 54, bold: true, align: "center" });
  T(s, "not developers.", M, 3.3, W - 2 * M, 1.1, { fontSize: 54, bold: true, align: "center", color: MAGENTA });
  at(1); T(s, "Developers write the code. Architects know where things live, and how to check them.", M, 5.0, W - 2 * M, 0.9, { fontSize: 24, color: GRAY, align: "center" });
  s.addNotes("Open with this line. You do not need to write or read the code. You need the big picture: where the data lives, where the logic lives, which engine runs it, what the tests promise.");
}

// ---------- 3. lakehouse: read and write from anywhere ----------
{
  const s = slide("CONTENT", "Fabric is a lakehouse: read and write from anywhere");
  box(s, "OneLake\none copy, open files", 4.77, 3.0, 3.8, 1.9, { fill: BLUE, color: "FFFFFF", bold: true, fontSize: 24 });
  const L = [["Power BI", 2.0], ["Excel", 3.55], ["Python", 5.1]], R = [["Spark", 2.0], ["Warehouse", 3.55], ["DuckDB", 5.1]];
  const tw = 2.9, th = 0.9, lx = M, rx = W - M - tw;
  [...L.map(([t, y]) => [t, y, "L"]), ...R.map(([t, y]) => [t, y, "R"])].forEach(([t, y, side], i) => {
    at(i + 1);
    const x = side === "L" ? lx : rx;
    box(s, t, x, y, tw, th, { fill: LIGHT, line: BLUE, bold: true, fontSize: 24 });
    const ax = side === "L" ? x + tw : x, bx = side === "L" ? 4.77 : 8.57;
    arrow(s, ax, y + th / 2, bx, 3.95, { color: BLUE, both: true });
  });
  at(7); caption(s, "Storage is not the engine. The data stays; the engine is a choice.", { bold: true, color: INK, align: "center" });
  s.addNotes("Fabric is a lakehouse. The data sits once, as open files in OneLake. You can read and write it from anywhere: Power BI, Excel, Python, Spark, a warehouse, DuckDB. Storage is different from the engine.");
}

// ---------- 4. a token is all you need ----------
{
  const s = slide("CONTENT", "All you need is a token");
  const rows = [["Fabric notebook", "it is already there", 2.0], ["Your laptop", "az login", 3.55], ["GitHub", "OIDC, no secrets", 5.1]];
  rows.forEach(([t, how, y], i) => {
    at(i + 1);
    box(s, [{ text: t, options: { bold: true, fontSize: 24, breakLine: true } }, { text: how, options: { fontSize: 18, color: GRAY } }], M, y, 3.6, 1.0, { fill: LIGHT, line: BLUE });
    arrow(s, M + 3.6, y + 0.5, 6.0, 3.95, { color: MAGENTA });
  });
  at(0);
  s.addShape(pres.shapes.OVAL, { x: 6.0, y: 3.35, w: 1.7, h: 1.2, fill: { color: MAGENTA }, line: { color: MAGENTA }, objectName: name() });
  T(s, "token", 6.0, 3.35, 1.7, 1.2, { fontSize: 26, bold: true, color: "FFFFFF", align: "center", valign: "middle" });
  arrow(s, 7.7, 3.95, 9.2, 3.95, { color: MAGENTA });
  box(s, "OneLake", 9.2, 3.2, 3.4, 1.5, { fill: BLUE, color: "FFFFFF", bold: true, fontSize: 28 });
  at(4); caption(s, "No password, no key, no mounting. One identity, three places.", { color: INK, bold: true, align: "center" });
  s.addNotes("This is the whole idea. Inside Fabric the token is already there. On your laptop it comes from az login. In GitHub it comes from OIDC. You never type a credential.");
}

// ---------- 5. cell 1 ----------
{
  const s = slide("CONTENT", "Cell 1: a current DuckDB (Fabric only)");
  codePanel(s, [
    "try:",
    "    #hack till environement are available",
    "    import notebookutils",
    "    !pip install duckdb --upgrade",
    "    notebookutils.session.restartPython()",
    "except ImportError:",
    "    pass",
  ], 1.9, 3.4, 1, 24);
  at(2); caption(s, "The try is only asking: am I in Fabric? Anywhere else, nothing happens.");
  s.addNotes("One cell, as I wrote it. It only does something inside Fabric: it upgrades DuckDB and restarts Python. The try is just a check for 'am I in Fabric?'.");
}

// ---------- 6. cell 2 ----------
{
  const s = slide("CONTENT", "Cell 2: this is all the auth code");
  codePanel(s, [
    "import duckdb",
    "con = duckdb.connect()",
    "try:",
    "    import notebookutils  # only in Fabric",
    "except ImportError:",
    '    con.sql("CREATE OR REPLACE SECRET onelake "',
    '            "(TYPE azure, PROVIDER credential_chain)")',
  ], 1.9, 3.0, 1, 20);
  at(2); caption(s, "In Fabric you do nothing. Anywhere else, one line picks up the identity you already have.");
  s.addNotes("In Fabric you do nothing, the token is there. Anywhere else this one line uses whoever is logged in with az login, or OIDC in CI. That is all the authentication code.");
}

// ---------- 7. the catch ----------
{
  const s = slide("CONTENT", "The catch");
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.1, y: 1.9, w: 5.5, h: 3.6, fill: { color: "EEF4FF" }, line: { color: BLUE, width: 1.5, dashType: "dash" }, rectRadius: 0.15, objectName: name() });
  T(s, "Azure", 7.3, 2.0, 3, 0.4, { fontSize: 18, color: BLUE, bold: true });
  box(s, "OneLake", 8.3, 3.2, 3.2, 1.3, { fill: BLUE, color: "FFFFFF", bold: true, fontSize: 26 });
  at(1); box(s, "Your laptop", M, 3.2, 3.0, 1.3, { fill: LIGHT, line: GRAY, bold: true, fontSize: 24 });
  at(1); arrow(s, 3.7, 3.85, 8.3, 3.85, { color: GRAY, both: true, dash: "dash" });
  at(2); T(s, "slow", 4.6, 2.75, 2.2, 0.7, { fontSize: 32, bold: true, color: RED, align: "center" });
  at(3); T(s, "egress fees", 4.1, 4.2, 3.2, 0.7, { fontSize: 32, bold: true, color: RED, align: "center" });
  at(4); caption(s, "Laptop = development only. Never run production pipelines from it.", { color: INK, bold: true, align: "center" });
  s.addNotes("Unfortunately it is slow, and you pay egress fees because the data leaves Azure. Use your laptop for development only, never for production pipelines. Production runs next to the data, in a Fabric notebook. Same code, different place.");
}

// ---------- 8. cell 3: the token ----------
{
  const s = slide("CONTENT", "Cell 3: get the token");
  codePanel(s, [
    "try:",
    "    import notebookutils  # only in Fabric",
    '    token = notebookutils.credentials.getToken("storage")',
    "except ImportError:",
    "    from azure.identity import AzureCliCredential  # your az login",
    '    token = AzureCliCredential().get_token(',
    '        "https://storage.azure.com/.default").token',
  ], 1.9, 3.0, 1, 20);
  at(2); caption(s, "The token is all you need. Everything after this uses it.", { color: INK, bold: true });
  s.addNotes("Same pattern. In Fabric the token is one call. On your laptop it comes from the Azure CLI login. From here on, every engine just needs this string.");
}

// ---------- 9. attach catalog: DuckDB ----------
{
  const s = slide("CONTENT", "Attach the catalog and show the tables: DuckDB");
  codePanel(s, [
    'con.sql("INSTALL iceberg; LOAD iceberg;")',
    'con.sql(f"""ATTACH \'{workspace_id}/{lakehouse_id}\' AS lh (',
    "    TYPE ICEBERG,",
    "    ENDPOINT 'https://onelake.table.fabric.microsoft.com/iceberg',",
    "    TOKEN '{token}', ACCESS_DELEGATION_MODE 'none')\"\"\")",
    "",
    'con.sql("SHOW ALL TABLES")',
  ], 1.9, 3.6, 1, 20);
  at(2); caption(s, "Your lakehouse tables, in one SQL statement.", { color: INK, bold: true });
  s.addNotes("ATTACH the OneLake Iceberg catalog, then SHOW ALL TABLES. That is it: your lakehouse tables are visible to DuckDB, from anywhere.");
}

// ---------- 10. attach catalog: Polars ----------
{
  const s = slide("CONTENT", "Same catalog, same tables: Polars");
  codePanel(s, [
    "import polars as pl",
    "from pyiceberg.catalog import load_catalog",
    "",
    'cat = load_catalog("onelake", **{',
    '    "uri": "https://onelake.table.fabric.microsoft.com/iceberg",',
    '    "warehouse": f"{workspace_id}/{lakehouse_id}",',
    '    "token": token,',
    '    "adls.account-name": "onelake",',
    '    "adls.account-host": "onelake.blob.fabric.microsoft.com",',
    '    "adls.token": token })',
    "",
    'cat.list_tables("dbo")',
    'pl.scan_iceberg(cat.load_table("dbo.<table>")).head().collect()',
  ], 1.8, 4.3, 1, 16);
  at(2); caption(s, "Two engines. One catalog. One token. The tables never moved.", { color: INK, bold: true, align: "center" });
  s.addNotes("The same catalog and the same token, with Polars. Two different engines read the same tables, and nothing was copied.");
}

// ---------- 11. ingestion ----------
{
  const s = slide("CONTENT", "Python is awesome for ingestion");
  const nodes = [["Web, files, APIs", 0.9, LIGHT, INK], ["Python", 5.1, MAGENTA, "FFFFFF"], ["OneLake files", 9.3, BLUE, "FFFFFF"]];
  nodes.forEach(([t, x, f, c], i) => {
    at(i + 1);
    box(s, t, x, 2.6, 3.1, 1.5, { fill: f, color: c, bold: true, fontSize: 26, line: f === LIGHT ? BLUE : f });
    if (i < 2) { at(i + 2); arrow(s, x + 3.1, 3.35, x + 4.2, 3.35, { color: GRAY }); }
  });
  at(4); caption(s, "The one place where writing code is fine: getting data in.", { color: INK, bold: true, align: "center" });
  s.addNotes("Python is awesome for ingestion: files, APIs, anything with a URL. This is the one legitimate place to write code.");
}

// ---------- 12. don't write code ----------
{
  const s = slide("BLANK");
  T(s, "Don't write code.", M, 2.4, W - 2 * M, 2.2, { fontSize: 88, bold: true, align: "center", valign: "middle", color: MAGENTA });
  s.addNotes("One slide, one sentence.");
}

// ---------- 13. the spaghetti ----------
{
  const s = slide("CONTENT", "What happens when you keep going");
  at(0);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M, y: 1.8, w: 6.0, h: 3.9, fill: { color: LIGHT }, line: { color: LINE, width: 1 }, rectRadius: 0.08, objectName: name() });
  T(s, [
    { text: "# Regex don't ask I just copy it", options: { color: GRAY, breakLine: true } },
    { text: "pattern = re.compile(r'[\\w.]*.zip')", options: { breakLine: true } },
    { text: "", options: { breakLine: true } },
    { text: "  except:", options: { color: RED, breakLine: true } },
    { text: "    pass", options: { color: RED, breakLine: true } },
    { text: "", options: { breakLine: true } },
    { text: "if x > 385 :", options: { breakLine: true } },
    { text: "    spark.sql('OPTIMIZE scada ' )", options: {} },
  ], M + 0.25, 2.0, 5.5, 3.5, { fontFace: "Consolas", fontSize: 18, valign: "top" });
  const items = ["Download code copy-pasted twice", "100+ columns typed out by hand", "Magic numbers: 385, 2024, PRIORITY 0/1", "Errors swallowed: except: pass", "Business rules nobody can explain", "No tests"];
  items.forEach((t, i) => { at(i + 1); T(s, "•  " + t, 7.2, 1.85 + i * 0.62, 5.4, 0.55, { fontSize: 22 }); });
  at(7); caption(s, "I wrote this. Even I can't maintain it.", { color: RED, bold: true, align: "center", fontSize: 28 });
  s.addNotes("This is a pipeline I wrote myself, the bad example. It works, and it is unmaintainable. A Power BI user cannot read it, so cannot trust it. Nobody will understand it in a couple of months, me included.");
}

// ---------- 14. orchestrate SQL statements ----------
{
  const s = slide("CONTENT", "Instead: orchestrate SQL statements");
  const files = [["scada.sql", 0.9], ["price.sql", 4.9], ["summary.sql", 8.9]];
  files.forEach(([t, x], i) => {
    at(i + 1);
    box(s, t, x, 2.7, 3.4, 1.3, { fill: LIGHT, line: BLUE, bold: true, fontSize: 28 });
    if (i < 2) { arrow(s, x + 3.4, 3.35, x + 4.0, 3.35, { color: GRAY }); }
  });
  at(4); caption(s, "One file per table. Short, readable, and they outlive the engine.", { color: INK, bold: true, align: "center" });
  s.addNotes("Instead of code, a list of SQL statements, one per table. Short, readable, and they survive an engine change.");
}

// ---------- 15. a table is one SELECT ----------
{
  const s = slide("CONTENT", "A table is one SELECT");
  codePanel(s, [
    "select region,",
    "       date_trunc('day', settlement_date) as day,",
    "       sum(mw) / 12 as mwh",
    "from scada",
    "group by 1, 2",
  ], 1.9, 2.6, 0, 24);
  at(1); T(s, "Readable by a business person. AI can explain it in plain words.", M, 4.9, W - 2 * M, 0.6, { fontSize: 26, color: INK, bold: true });
  at(2); caption(s, "5-minute MW divided by 12 is MWh. The same SQL runs on any engine.");
  s.addNotes("This is the kind of statement AI writes. A business person can read it. And it runs on any engine.");
}

// ---------- 16. dbt = orchestration ----------
{
  const s = slide("CONTENT", "dbt only orchestrates");
  const nodes = [["Notebook", "about 1 CU/s", 0.7], ["dbt", "runs in order", 3.2], ["SQL files", "the logic", 5.7], ["Tables", "in OneLake", 8.2], ["Tests", "the contract", 10.7]];
  nodes.forEach(([t, sub, x], i) => {
    at(i + 1);
    box(s, [{ text: t, options: { bold: true, fontSize: 22, breakLine: true } }, { text: sub, options: { fontSize: 17, color: i === 4 ? "FFFFFF" : GRAY } }], x, 2.6, 2.0, 1.6, { fill: i === 4 ? GREEN : LIGHT, color: i === 4 ? "FFFFFF" : INK, line: i === 4 ? GREEN : BLUE });
    if (i < 4) { at(i + 2); arrow(s, x + 2.0, 3.4, x + 2.5, 3.4, { color: GRAY }); }
  });
  at(6); caption(s, "No logic in dbt. No logic in the notebook.", { color: INK, bold: true, align: "center" });
  s.addNotes("dbt just runs the SQL files in the right order, then the tests. It runs inside a Python notebook because that is cheap, about 1 CU/s. The notebook is a launcher.");
}

// ---------- 17. engine is a choice ----------
{
  const s = slide("CONTENT", "The engine is a choice");
  box(s, "One SQL project  +  the same tests", M, 1.9, W - 2 * M, 1.0, { fill: BLUE, color: "FFFFFF", bold: true, fontSize: 28 });
  const eng = [["Spark", 0.7], ["Warehouse", 3.3], ["Polars", 6.1], ["DuckDB", 8.5], ["Sail", 10.9]];
  eng.forEach(([t, x], i) => { at(i < 2 ? 1 : 2); box(s, t, x, 3.7, i === 0 ? 2.3 : 2.1, 1.0, { fill: LIGHT, line: i < 2 ? CYAN : MAGENTA, bold: true, fontSize: 26 }); });
  at(1); T(s, "Official Fabric adapters", 0.7, 4.9, 5.0, 0.5, { fontSize: 22, color: CYAN, bold: true });
  at(2); T(s, "Open source", 6.1, 4.9, 6.0, 0.5, { fontSize: 22, color: MAGENTA, bold: true });
  at(3); caption(s, "Change one setting. Pick on size, cost and support.", { color: INK, bold: true, align: "center" });
  s.addNotes("Same SQL project, same tests. Two families: Spark and Warehouse, the officially supported Fabric adapters, or open source engines like Polars, DuckDB and Sail. You choose on size, cost and support.");
}

// ---------- 18. AI writes it ----------
{
  const s = slide("CONTENT", "AI writes the code");
  const nodes = [["You describe the business rule", 0.7, LIGHT, INK], ["AI writes the SQL", 4.9, MAGENTA, "FFFFFF"], ["Tests check it", 9.1, GREEN, "FFFFFF"]];
  nodes.forEach(([t, x, f, c], i) => {
    at(i + 1);
    box(s, t, x, 2.6, 3.5, 1.6, { fill: f, color: c, bold: true, fontSize: 24, line: f === LIGHT ? BLUE : f });
    if (i < 2) { at(i + 2); arrow(s, x + 3.5, 3.4, x + 4.2, 3.4, { color: GRAY }); }
  });
  at(4); caption(s, "Fast, confident, and sometimes wrong.", { color: RED, bold: true, align: "center", fontSize: 28 });
  s.addNotes("You describe the business rule, AI writes the SQL and the models. It is fast and confident, and sometimes wrong. So the tests are the part a human owns.");
}

// ---------- 19. green build, wrong numbers ----------
{
  const s = slide("CONTENT", "Green build. Wrong numbers.");
  const steps = [["The test says: the newest interval must have both power and price", INK], ["AI changes the model and drops the price", INK], ["AI edits the test to match the model", INK], ["The build is green. The numbers are wrong.", RED]];
  steps.forEach(([t, c], i) => { at(i + 1); T(s, `${i + 1}   ${t}`, M, 1.95 + i * 0.95, W - 2 * M, 0.8, { fontSize: 26, color: c, bold: i === 3 }); });
  at(5); caption(s, "Humans own the tests.", { color: CYAN, bold: true, align: "center", fontSize: 30 });
  s.addNotes("A real story. The test said the newest interval must have both power and price. Fifty minutes later the AI changed the model and dropped the price, then changed the test to match the model and called it a correction. Green build, wrong numbers. That is why humans own the tests.");
}

// ---------- 20. GitHub + OIDC ----------
{
  const s = slide("CONTENT", "GitHub and OIDC ship it");
  const nodes = [["Pull request", 0.7], ["Tests run", 3.2], ["Green", 5.7], ["Merge", 8.2], ["Deployed to Fabric", 10.7]];
  nodes.forEach(([t, x], i) => {
    at(i + 1);
    box(s, t, x, 2.7, 2.0, 1.3, { fill: i === 2 ? GREEN : LIGHT, color: i === 2 ? "FFFFFF" : INK, line: i === 2 ? GREEN : BLUE, bold: true, fontSize: 22 });
    if (i < 4) { at(i + 2); arrow(s, x + 2.0, 3.35, x + 2.5, 3.35, { color: GRAY }); }
  });
  at(6); caption(s, "OIDC: no passwords, no secrets stored.", { color: INK, bold: true, align: "center" });
  s.addNotes("The code lives in GitHub. A pull request runs the tests, and only a green build deploys. Authentication to Fabric uses OIDC, so there are no secrets to store.");
}

// ---------- 21. tests are the business rules ----------
{
  const s = slide("CONTENT", "Tests are the business rules, written down");
  const items = ["Every row has one unique key", "Every file was loaded", "The data is fresh", "The newest interval has both power and price", "A charging battery is not generation"];
  at(1, true);
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: { code: "2713" }, breakLine: i < items.length - 1, paraSpaceAfter: 14 } })), {
    x: M, y: 1.9, w: W - 2 * M, h: 3.8, fontSize: 30, color: INK, margin: 0, valign: "top", isTextBox: true, objectName: name(),
  });
  at(2); caption(s, "You review these. Not the SQL.", { color: MAGENTA, bold: true, align: "center", fontSize: 30 });
  s.addNotes("A Power BI person can read these. They are the business rules, written down. Review the tests in the pull request, not the SQL.");
}

// ---------- 22. summary ----------
{
  const s = slide("CONTENT", "Act like an architect");
  const items = ["Fabric is a lakehouse: read and write from anywhere", "A token is all you need", "Python for ingestion, then stop writing code", "Orchestrate SQL. Pick any engine", "AI writes it. You understand the tests"];
  at(1, true);
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: { type: "number" }, breakLine: i < items.length - 1, paraSpaceAfter: 14 } })), {
    x: M, y: 1.9, w: W - 2 * M, h: 4.2, fontSize: 30, color: INK, margin: 0, valign: "top", isTextBox: true, objectName: name(),
  });
  s.addNotes("Close on the architect line: start acting like architects, not developers.");
}

// ---------- 23. thanks ----------
{
  const s = slide("BLANK");
  T(s, "Thank you", M, 2.6, W - 2 * M, 1.4, { fontSize: 66, bold: true, align: "center" });
  T(s, "Questions?", M, 4.1, W - 2 * M, 0.8, { fontSize: 32, color: GRAY, align: "center" });
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
