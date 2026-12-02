using System.Globalization;
using System.Security.Cryptography;
using System.Text.Json;
using ClosedXML.Excel;
using Microsoft.VisualBasic.FileIO;

const string Number = "#,##0.0;(#,##0.0);\"–\"";
const string Percent = "0.0%;(0.0%);\"–\"";
const string Multiple = "0.00\"x\"";
const string EPS = "0.00;(0.00);\"–\"";
var navy = XLColor.FromHtml("#152B46");
var blue = XLColor.FromHtml("#175CD3");
var green = XLColor.FromHtml("#16805D");
var light = XLColor.FromHtml("#EAF0F7");
var muted = XLColor.FromHtml("#66778B");
var amber = XLColor.FromHtml("#FFF0CF");

var argsList = args.ToList();
string? Option(string flag) {
    int pos = argsList.IndexOf(flag);
    return pos >= 0 && pos + 1 < argsList.Count ? argsList[pos + 1] : null;
}
if (argsList.Contains("--help") || Option("--input") is null || Option("--output") is null) {
    Console.WriteLine("Usage: dotnet run -- --input <data/processed> --output <report.xlsx> [--demo]");
    return argsList.Contains("--help") ? 0 : 2;
}
var input = Path.GetFullPath(Option("--input")!);
var output = Path.GetFullPath(Option("--output")!);
var isDemo = argsList.Contains("--demo");
if (input.Contains("synthetic_fixture", StringComparison.OrdinalIgnoreCase) && !isDemo)
    throw new InvalidOperationException("Synthetic fixture input requires explicit --demo flag.");
if (!Directory.Exists(input)) throw new DirectoryNotFoundException(input);

JsonElement ReadJson(string filename) {
    var path = Path.Combine(input, filename);
    if (!File.Exists(path)) throw new FileNotFoundException("Missing provenance manifest", path);
    using var document = JsonDocument.Parse(File.ReadAllText(path));
    return document.RootElement.Clone();
}
var manifest01 = ReadJson("DXCM_Run_Manifest.json");
var manifest02 = ReadJson("DXCM_Financial_Analysis_Manifest.json");
if (manifest01.GetProperty("cik").GetString() != "0001093557" ||
    manifest02.GetProperty("cik").GetString() != "0001093557")
    throw new InvalidOperationException("Unexpected issuer CIK.");
if (manifest01.GetProperty("validation_failed").GetInt32() != 0 ||
    manifest02.GetProperty("module_02_validation_failed").GetInt32() != 0)
    throw new InvalidOperationException("Source QA has failures. Workbook generation stopped.");
var cutoff = manifest01.GetProperty("filing_cutoff").GetString() ?? "unknown";
if (cutoff != manifest02.GetProperty("filing_cutoff").GetString())
    throw new InvalidOperationException("Module 01/02 research cutoffs differ.");

var required = new[] {
    "DXCM_Annual_Income_2021_2025.csv", "DXCM_Annual_Balance_2021_2025.csv",
    "DXCM_Annual_Cash_Flow_2021_2025.csv", "DXCM_Quarterly_Momentum_TTM.csv",
    "DXCM_Annual_Fundamental_Ratios.csv", "DXCM_Annual_Per_Share.csv",
    "DXCM_Liquidity_Capital_Structure.csv", "DXCM_Nine_Month_Comparatives.csv",
    "DXCM_9M_Operating_Income_Bridge.csv", "DXCM_TTM_Financial_Scorecard.csv",
    "DXCM_TTM_Operating_Ratios.csv", "DXCM_Financial_Analysis_QA.csv",
    "DXCM_Validation_Details.csv", "DXCM_SEC_Source_Lineage.csv"
};
// Path.GetFileNameWithoutExtension is annotated nullable by .NET. The inputs here
// are known nonempty filenames, but make the dictionary key explicitly non-null.
Dictionary<string, List<Dictionary<string, string>>> tables = required.ToDictionary(
    name => Path.GetFileNameWithoutExtension(name)
        ?? throw new InvalidDataException($"Cannot derive a CSV table name from {name}"),
    name => ReadCsv(Path.Combine(input, name)),
    StringComparer.Ordinal);
var qa01 = Table("DXCM_Validation_Details");
var qa02 = Table("DXCM_Financial_Analysis_QA");
if (qa01.Any(x => x.GetValueOrDefault("Status") != "PASS") ||
    qa02.Any(x => x.GetValueOrDefault("Status") != "PASS"))
    throw new InvalidOperationException("Validation details include non-PASS rows.");
if (qa01.Count != manifest01.GetProperty("validation_checks").GetInt32() ||
    qa02.Count != manifest02.GetProperty("module_02_validation_checks").GetInt32())
    throw new InvalidOperationException("QA row count differs from manifest.");
var integrity = new List<(string Name, string SHA, string Status)>();
var hashes01 = manifest01.GetProperty("export_sha256");
foreach (var file in required) {
    var path = Path.Combine(input, file);
    var actual = Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(path))).ToLowerInvariant();
    var filename = Path.GetFileName(file);
    if (hashes01.TryGetProperty(filename, out var expected01) && actual != expected01.GetString())
        throw new InvalidOperationException($"Module 01 export hash differs: {filename}");
    if (manifest02.TryGetProperty("export_sha256", out var hashes02) &&
        hashes02.ValueKind == JsonValueKind.Object &&
        hashes02.TryGetProperty(filename, out var expected02) && actual != expected02.GetString())
        throw new InvalidOperationException($"Module 02 export hash differs: {filename}");
    var status = hashes01.TryGetProperty(filename, out _) ? "MATCHED M01" :
        manifest02.TryGetProperty("export_sha256", out var h2) && h2.ValueKind == JsonValueKind.Object &&
        h2.TryGetProperty(filename, out _) ? "MATCHED M02" : "HASH CAPTURED";
    integrity.Add((filename, actual, status));
}

using var wb = new XLWorkbook();
foreach (string name in new[] { "Summary", "Annual Financials", "Quarterly Momentum",
                               "Cash & Working Cap", "Capital & EPS", "Audit & Sources" }) {
    var sheet = wb.Worksheets.Add(name);
    sheet.ShowGridLines = false;
    sheet.Style.Font.FontName = "Aptos";
    sheet.Style.Font.FontSize = 10;
    sheet.Column(1).Width = 3;
    sheet.Column(2).Width = 32;
    sheet.Columns(3, 15).Width = 15;
    sheet.SheetView.ZoomScale = 90;
}
wb.Worksheet("Summary").SetTabColor(navy);
wb.Worksheet("Annual Financials").SetTabColor(XLColor.FromHtml("#B5B1A8"));

void Title(IXLWorksheet ws, string name, string subtitle) {
    ws.Cell("B2").Value = name;
    ws.Cell("B2").Style.Font.FontSize = 16;
    ws.Cell("B2").Style.Font.Bold = true;
    ws.Cell("B2").Style.Font.FontColor = navy;
    ws.Range("B3:J3").Style.Border.BottomBorder = XLBorderStyleValues.Thin;
    ws.Range("B3:J3").Style.Border.BottomBorderColor = navy;
    ws.Cell("B4").Value = subtitle;
    ws.Cell("B4").Style.Font.FontColor = muted;
    ws.Cell("B4").Style.Font.Italic = true;
}
void Section(IXLWorksheet ws, int row, string name, int endCol = 9) {
    var cells = ws.Range(row, 2, row, endCol);
    cells.Style.Fill.BackgroundColor = light;
    cells.Style.Font.FontColor = navy;
    cells.Style.Font.Bold = true;
    ws.Cell(row, 2).Value = name;
    ws.Row(row).Height = 21;
}
void Headers(IXLWorksheet ws, int row, string[] labels, int firstCol = 2) {
    for (int i = 0; i < labels.Length; i++)
        ws.Cell(row, firstCol + i).Value = labels[i];
    var range = ws.Range(row, firstCol, row, firstCol + labels.Length - 1);
    range.Style.Fill.BackgroundColor = navy;
    range.Style.Font.FontColor = XLColor.White;
    range.Style.Font.Bold = true;
    range.Style.Alignment.Horizontal = XLAlignmentHorizontalValues.Center;
    ws.Row(row).Height = 23;
}
void Source(IXLCell cell, double? value, string format = Number) {
    if (value.HasValue && double.IsFinite(value.Value)) cell.Value = value.Value;
    else cell.Clear(XLClearOptions.Contents);
    cell.Style.NumberFormat.Format = format;
    cell.Style.Font.FontColor = blue;
}
void Formula(IXLCell cell, string formula, string format = Number, bool crossSheet = false) {
    cell.FormulaA1 = formula.StartsWith('=') ? formula[1..] : formula;
    cell.Style.NumberFormat.Format = format;
    cell.Style.Font.FontColor = crossSheet ? green : navy;
}
void Shade(IXLWorksheet ws, int row, int endCol = 9) {
    if (row % 2 == 0) ws.Range(row, 2, row, endCol).Style.Fill.BackgroundColor = XLColor.FromHtml("#F5F7FA");
}
List<Dictionary<string, string>> Table(string name) => tables[name];
Dictionary<string, string> ByMetric(List<Dictionary<string, string>> rows, string metric, string key = "Metric") =>
    rows.FirstOrDefault(x => x.GetValueOrDefault(key) == metric)
    ?? throw new InvalidOperationException($"Missing metric: {metric}");
double? Num(Dictionary<string, string> record, string field) =>
    double.TryParse(record.GetValueOrDefault(field), NumberStyles.Float, CultureInfo.InvariantCulture, out var value)
        ? value : null;
void Metric(IXLWorksheet ws, int row, string metric, List<Dictionary<string, string>> data, string[] periods) {
    ws.Cell(row, 2).Value = metric;
    var inputRow = ByMetric(data, metric);
    for (int i = 0; i < periods.Length; i++) Source(ws.Cell(row, i + 3), Num(inputRow, periods[i]));
    Shade(ws, row, 7);
}
string C(int column) => XLHelper.GetColumnLetterFromNumber(column);

var years = new[] { "2021", "2022", "2023", "2024", "2025" };
var annualWs = wb.Worksheet("Annual Financials");
Title(annualWs, "DXCM | Historical Financial Statements", "USD millions unless stated; FY2021–FY2025 actuals");
Headers(annualWs, 7, new[] { "Metric", "2021", "2022", "2023", "2024", "2025" });
Section(annualWs, 8, "INCOME STATEMENT", 7);
var incomeRows = new Dictionary<string, int> { ["Revenue"] = 9, ["Cost of Revenue"] = 10,
    ["Gross Profit"] = 11, ["R&D Expense"] = 12, ["SG&A Expense"] = 13,
    ["Operating Income"] = 14, ["Net Income"] = 15 };
foreach (var (metric, row) in incomeRows)
    Metric(annualWs, row, metric, Table("DXCM_Annual_Income_2021_2025"), years);
Section(annualWs, 18, "CASH FLOW", 7);
var cashRows = new Dictionary<string, int> { ["Operating Cash Flow"] = 19,
    ["Capital Expenditure"] = 20, ["Depreciation & Amortization"] = 21,
    ["Free Cash Flow"] = 22 };
foreach (var (metric, row) in cashRows)
    Metric(annualWs, row, metric, Table("DXCM_Annual_Cash_Flow_2021_2025"), years);
Section(annualWs, 25, "BALANCE SHEET", 7);
var balanceRows = new Dictionary<string, int> { ["Cash"] = 26, ["Accounts Receivable"] = 27,
    ["Inventory"] = 28, ["Current Assets"] = 29, ["Total Assets"] = 30,
    ["Current Liabilities"] = 31, ["Total Liabilities"] = 32,
    ["Stockholders Equity"] = 33 };
foreach (var (metric, row) in balanceRows)
    Metric(annualWs, row, metric, Table("DXCM_Annual_Balance_2021_2025"), years);
Section(annualWs, 36, "KEY RATIOS | FORMULA-LINKED", 7);
var ratiorows = new Dictionary<string, int> { ["Revenue YoY"] = 37,
    ["Gross Margin"] = 38, ["Operating Margin"] = 39, ["FCF Margin"] = 40,
    ["OCF / Net Income"] = 41 };
foreach (var (metric, row) in ratiorows) annualWs.Cell(row, 2).Value = metric;
for (int col = 3; col <= 7; col++) {
    string c = C(col), p = C(col - 1);
    if (col > 3) Formula(annualWs.Cell(37, col), $"IFERROR({c}9/{p}9-1,\"\")", Percent);
    Formula(annualWs.Cell(38, col), $"IFERROR({c}11/{c}9,\"\")", Percent);
    Formula(annualWs.Cell(39, col), $"IFERROR({c}14/{c}9,\"\")", Percent);
    Formula(annualWs.Cell(40, col), $"IFERROR({c}22/{c}9,\"\")", Percent);
    Formula(annualWs.Cell(41, col), $"IFERROR({c}19/{c}15,\"\")", Multiple);
}
annualWs.Column(2).Width = 31;
annualWs.SheetView.FreezeRows(7);
annualWs.SheetView.FreezeColumns(2);

var quarterWs = wb.Worksheet("Quarterly Momentum");
Title(quarterWs, "DXCM | Revenue and Quarterly Momentum", "Standalone quarters (USD millions), matching-period revenue growth");
Headers(quarterWs, 7, new[] { "Period", "Revenue", "Operating Income", "Revenue YoY", "Operating Margin", "TTM Revenue", "TTM YoY", "TTM Op. Income", "TTM FCF" });
var quarterData = Table("DXCM_Quarterly_Momentum_TTM")
    .Where(x => StringComparer.Ordinal.Compare(x.GetValueOrDefault("Period"), "2025Q1") >= 0)
    .OrderBy(x => x.GetValueOrDefault("Period"), StringComparer.Ordinal).ToList();
var qRows = new Dictionary<string, int>();
for (int i = 0; i < quarterData.Count; i++) {
    var row = i + 8;
    var data = quarterData[i];
    var period = data.GetValueOrDefault("Period") ?? "";
    qRows[period] = row;
    quarterWs.Cell(row, 2).Value = period;
    Source(quarterWs.Cell(row, 3), Num(data, "Revenue"));
    Source(quarterWs.Cell(row, 4), Num(data, "Operating Income"));
    if (Num(data, "Revenue YoY %") is { } yoy) Source(quarterWs.Cell(row, 5), yoy / 100, Percent);
    Formula(quarterWs.Cell(row, 6), $"IFERROR(D{row}/C{row},\"\")", Percent);
    Source(quarterWs.Cell(row, 7), Num(data, "TTM Revenue"));
    if (Num(data, "TTM Revenue YoY %") is { } ty) Source(quarterWs.Cell(row, 8), ty / 100, Percent);
    Source(quarterWs.Cell(row, 9), Num(data, "TTM Operating Income"));
    Source(quarterWs.Cell(row, 10), Num(data, "TTM Free Cash Flow"));
    Shade(quarterWs, row, 10);
}
if (!qRows.ContainsKey("2026Q3")) throw new InvalidOperationException("No 2026Q3 quarter for latest snapshot.");
quarterWs.SheetView.FreezeRows(7);
quarterWs.SheetView.FreezeColumns(2);
quarterWs.Columns(3, 10).Width = 18;

var cashWs = wb.Worksheet("Cash & Working Cap");
Title(cashWs, "DXCM | Earnings Quality and Working Capital", "Historical actuals and comparable 9M2025 / 9M2026 (USD millions)");
Headers(cashWs, 7, new[] { "Metric", "2021", "2022", "2023", "2024", "2025" });
Section(cashWs, 8, "CASH CONVERSION", 7);
var ratioData = Table("DXCM_Annual_Fundamental_Ratios");
var cashDefinitions = new[] { ("Operating Cash Flow", 9), ("Net Income", 10), ("Free Cash Flow", 11),
    ("Capital Expenditure", 12), ("DSO days", 15), ("DIO days", 16), ("SBC / OCF %", 17) };
foreach (var (label, row) in cashDefinitions) {
    cashWs.Cell(row, 2).Value = label;
    for (int i = 0; i < years.Length; i++) {
        var d = ratioData.FirstOrDefault(x => x.GetValueOrDefault("Fiscal_Year") == years[i]);
        if (d is null) throw new InvalidOperationException($"Missing annual ratio data for {years[i]}");
        var num = Num(d, label);
        Source(cashWs.Cell(row, i + 3), num.HasValue && label.EndsWith('%') ? num / 100 : num,
            label.EndsWith('%') ? Percent : Number);
    }
    Shade(cashWs, row, 7);
}
cashWs.Cell(13, 2).Value = "FCF / Net Income";
cashWs.Cell(14, 2).Value = "OCF / Net Income";
for (int col = 3; col <= 7; col++) {
    string c = C(col);
    Formula(cashWs.Cell(13, col), $"IFERROR({c}11/{c}10,\"\")", Multiple);
    Formula(cashWs.Cell(14, col), $"IFERROR({c}9/{c}10,\"\")", Multiple);
}
Section(cashWs, 20, "NINE-MONTH CASH FLOW COMPARISON", 6);
Headers(cashWs, 21, new[] { "Metric", "9M2025", "9M2026", "Change USD M", "Change %" });
var nine = Table("DXCM_Nine_Month_Comparatives");
foreach (var (row, label) in new[] { (22, "Net Income"), (23, "Operating Cash Flow"),
                                      (24, "Capital Expenditure"), (25, "Free Cash Flow") }) {
    cashWs.Cell(row, 2).Value = label;
    if (label != "Free Cash Flow") {
        var data = ByMetric(nine, label);
        Source(cashWs.Cell(row, 3), Num(data, "9M2025"));
        Source(cashWs.Cell(row, 4), Num(data, "9M2026"));
    } else {
        Formula(cashWs.Cell(row, 3), "C23-C24");
        Formula(cashWs.Cell(row, 4), "D23-D24");
    }
    Formula(cashWs.Cell(row, 5), $"D{row}-C{row}");
    Formula(cashWs.Cell(row, 6), $"IFERROR(D{row}/C{row}-1,\"\")", Percent);
    Shade(cashWs, row, 6);
}
cashWs.Cell("B28").Value = "Inventory can reflect product transition and planned manufacturing changes; avoid assuming weaker demand.";
cashWs.Cell("B28").Style.Font.FontColor = muted;
cashWs.Column(2).Width = 35;

var capitalWs = wb.Worksheet("Capital & EPS");
Title(capitalWs, "DXCM | Share Count, Liquidity and Debt", "Selected note balances are NOT complete net debt; missing debt stays blank");
Headers(capitalWs, 7, new[] { "Metric", "2021", "2022", "2023", "2024", "2025" });
Section(capitalWs, 8, "PER-SHARE ACTUALS", 7);
var perShare = Table("DXCM_Annual_Per_Share");
foreach (var (label, row, format) in new[] { ("Diluted EPS", 9, EPS), ("Basic EPS", 10, EPS),
    ("Diluted Weighted Shares", 11, Number), ("Basic Weighted Shares", 12, Number),
    ("Share-Based Compensation", 13, Number) }) {
    capitalWs.Cell(row, 2).Value = label;
    for (int i = 0; i < years.Length; i++) {
        var d = perShare.First(x => x.GetValueOrDefault("Fiscal_Year") == years[i]);
        Source(capitalWs.Cell(row, i + 3), Num(d, label), format);
    }
}
Section(capitalWs, 17, "SELECTED LIQUIDITY AND NOTE BALANCES", 8);
Headers(capitalWs, 18, new[] { "Metric", "2021", "2022", "2023", "2024", "2025", "2026Q3" });
var capital = Table("DXCM_Liquidity_Capital_Structure");
var liquidityLabels = new[] { "Current Ratio x", "Cash + ST Securities", "Current Debt",
    "Noncurrent Debt", "Known Note Net Position", "Selected Debt Total (if complete)" };
for (int i = 0; i < liquidityLabels.Length; i++) {
    int row = 19 + i;
    capitalWs.Cell(row, 2).Value = liquidityLabels[i];
    string[] periods = [.. years, "2026Q3"];
    for (int j = 0; j < periods.Length; j++) {
        var d = capital.FirstOrDefault(x => x.GetValueOrDefault("Period") == periods[j]);
        Source(capitalWs.Cell(row, j + 3), d is null ? null : Num(d, liquidityLabels[i]),
            liquidityLabels[i].EndsWith(" x") ? Multiple : Number);
    }
    Shade(capitalWs, row, 8);
}
capitalWs.Cell("B27").Value = "Known Note Net Position excludes unidentified obligations. 2026Q3 current debt is missing, NOT zero.";
capitalWs.Cell("B27").Style.Font.FontColor = muted;
capitalWs.Column(2).Width = 38;
capitalWs.Columns(3, 8).Width = 18;

var summaryWs = wb.Worksheet("Summary");
Title(summaryWs, "DEXCOM | Fundamental Research", $"Historical research snapshot through 2026 Q3  •  Filing cutoff: {cutoff}");
if (isDemo) {
    summaryWs.Range("B5:H5").Style.Fill.BackgroundColor = amber;
    summaryWs.Cell("B5").Value = "SYNTHETIC TEST DATA — NOT SEC ACTUALS / NOT FOR INVESTMENT USE";
    summaryWs.Cell("B5").Style.Font.Bold = true;
    summaryWs.Cell("B5").Style.Font.FontColor = XLColor.FromHtml("#8A4A00");
}
Section(summaryWs, 7, "FINANCIAL SNAPSHOT", 6);
var q3row = qRows["2026Q3"];
var summaryKpis = new[] { (8, "2026Q3 quarterly revenue", $"'Quarterly Momentum'!C{q3row}", Number),
    (9, "September 2026 TTM revenue", $"'Quarterly Momentum'!G{q3row}", Number),
    (10, "TTM revenue YoY", $"'Quarterly Momentum'!H{q3row}", Percent),
    (11, "2026Q3 operating margin", $"'Quarterly Momentum'!F{q3row}", Percent),
    (12, "FY2025 free cash flow", "'Annual Financials'!G22", Number),
    (13, "FY2025 operating margin", "'Annual Financials'!G39", Percent),
    (14, "2026Q3 current ratio", "'Capital & EPS'!H19", Multiple) };
foreach (var (row, label, formula, format) in summaryKpis) {
    summaryWs.Cell(row, 2).Value = label;
    Formula(summaryWs.Cell(row, 4), formula, format);
    summaryWs.Cell(row, 4).Style.Font.Bold = true;
    summaryWs.Cell(row, 4).Style.Font.FontSize = 12;
    Shade(summaryWs, row, 6);
}
Section(summaryWs, 17, "RESEARCH OBSERVATIONS", 9);
var observations = new[] {
    "Quarterly revenue YoY and matching TTM growth should be compared against seasonality and channel mix.",
    "Review inventory, reserves and operating cash conversion before projecting higher earnings quality.",
    "Share-count changes and nonoperating investment gains can distort EPS comparisons.",
    "Valuation, price target, and buy/sell recommendation have NOT been performed.",
    "Historical extracts are not point-in-time ML training data without original filing availability."
};
for (int i = 0; i < observations.Length; i++) {
    summaryWs.Cell(18 + i, 2).Value = observations[i];
    summaryWs.Cell(18 + i, 2).Style.Font.FontColor = muted;
}
var figures = Path.Combine(input, "figures");
foreach (var (name, cell, height) in new[] { ("DXCM_Fundamental_Dashboard.png", "B25", 490),
                                         ("DXCM_9M_Operating_Income_Bridge.png", "B55", 360) }) {
    var file = Path.Combine(figures, name);
    if (File.Exists(file)) {
        var picture = summaryWs.AddPicture(file).MoveTo(summaryWs.Cell(cell));
        picture.Scale(height == 490 ? 0.60 : 0.55);
    }
}
summaryWs.Column(2).Width = 46;
summaryWs.Column(4).Width = 22;

var auditWs = wb.Worksheet("Audit & Sources");
Title(auditWs, "DXCM | Source Integrity and Calculation Audit", "Validation counts and SHA-256 lineage for the supplied research snapshot");
Headers(auditWs, 7, new[] { "Pipeline", "Checks", "Failed" });
auditWs.Cell("B8").Value = "Module 01 financial data";
auditWs.Cell("C8").Value = qa01.Count;
auditWs.Cell("D8").Value = 0;
auditWs.Cell("B9").Value = "Module 02 financial analysis";
auditWs.Cell("C9").Value = qa02.Count;
auditWs.Cell("D9").Value = 0;
Section(auditWs, 12, "MODULE 02 INDIVIDUAL CHECKS", 6);
Headers(auditWs, 13, new[] { "Check", "Actual", "Expected", "Residual", "Status" });
for (int i = 0; i < qa02.Count; i++) {
    var row = 14 + i;
    var item = qa02[i];
    auditWs.Cell(row, 2).Value = item.GetValueOrDefault("Check") ?? "";
    Source(auditWs.Cell(row, 3), Num(item, "Actual"));
    Source(auditWs.Cell(row, 4), Num(item, "Expected"));
    Source(auditWs.Cell(row, 5), Num(item, "Residual"), "0.00;(0.00);–");
    auditWs.Cell(row, 6).Value = item.GetValueOrDefault("Status") ?? "";
    Shade(auditWs, row, 6);
}
var hashHeader = 16 + qa02.Count;
Section(auditWs, hashHeader, "SOURCE FILE INTEGRITY", 7);
Headers(auditWs, hashHeader + 1, new[] { "CSV File", "SHA-256", "Verification" });
for (int i = 0; i < integrity.Count; i++) {
    int row = hashHeader + i + 2;
    auditWs.Cell(row, 2).Value = integrity[i].Name;
    auditWs.Cell(row, 3).Value = integrity[i].SHA;
    auditWs.Cell(row, 4).Value = integrity[i].Status;
}
auditWs.Column(2).Width = 61;
auditWs.Column(3).Width = 68;
auditWs.Column(4).Width = 20;
auditWs.SheetView.FreezeRows(7);

var sourceLineage = Table("DXCM_SEC_Source_Lineage")
    .Where(x => !string.IsNullOrWhiteSpace(x.GetValueOrDefault("Accession")))
    .Take(20).ToList();
int lineageTitle = hashHeader + integrity.Count + 5;
Section(auditWs, lineageTitle, "SEC SAMPLE SOURCE LINEAGE | FULL LINEAGE RETAINED IN CSV", 8);
Headers(auditWs, lineageTitle + 1, new[] { "Metric", "Period", "US-GAAP Tag", "Form", "Filed", "Accession" });
for (int i = 0; i < sourceLineage.Count; i++) {
    var r = lineageTitle + 2 + i;
    var item = sourceLineage[i];
    foreach (var (col, field) in new[] { (2, "Metric"), (3, "Period"), (4, "US_GAAP_Tag"),
        (5, "Form"), (6, "Filed"), (7, "Accession") }) auditWs.Cell(r, col).Value = item.GetValueOrDefault(field) ?? "";
}
auditWs.Column(4).Width = 38;
auditWs.Column(7).Width = 30;

foreach (var sheet in wb.Worksheets) {
    sheet.Style.Alignment.Vertical = XLAlignmentVerticalValues.Center;
    sheet.PageSetup.PageOrientation = XLPageOrientation.Landscape;
    sheet.PageSetup.FitToPages(1, 0);
}
Directory.CreateDirectory(Path.GetDirectoryName(output)!);
wb.CalculateMode = XLCalculateMode.Auto;
wb.SaveAs(output);
Console.WriteLine($"Report created: {output}");
Console.WriteLine($"Module 01: {qa01.Count} PASS; Module 02: {qa02.Count} PASS; synthetic={isDemo}");
return 0;

static List<Dictionary<string, string>> ReadCsv(string path) {
    if (!File.Exists(path)) throw new FileNotFoundException("Missing required validated CSV", path);
    using var parser = new TextFieldParser(path);
    parser.TextFieldType = FieldType.Delimited;
    parser.SetDelimiters(",");
    parser.HasFieldsEnclosedInQuotes = true;
    var headers = parser.ReadFields() ?? throw new InvalidDataException($"Empty CSV: {path}");
    var result = new List<Dictionary<string, string>>();
    while (!parser.EndOfData) {
        var values = parser.ReadFields();
        if (values is null) continue;
        if (values.Length != headers.Length)
            throw new InvalidDataException($"Unexpected field count in {path}");
        result.Add(headers.Select((header, idx) => new { header, value = values[idx] })
            .ToDictionary(item => item.header, item => item.value, StringComparer.Ordinal));
    }
    return result;
}
