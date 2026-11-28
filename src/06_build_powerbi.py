"""Build the Sales Performance Power BI project from the cleaned CSV."""
import argparse
import base64
import json
import zlib
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "powerbi"
NAME = "MarginScope"
MODEL = OUT / f"{NAME}.SemanticModel"
REPORT = OUT / f"{NAME}.Report"
DEFINITION = REPORT / "definition"
MS = "https://developer.microsoft.com/json-schemas/fabric/"
FORMATS = {"money": "#,0.00;(#,0.00);0.00", "count": "#,0", "percent": "0.0%"}
TYPES = {
    "string": ("text", None),
    "int64": ("Int64.Type", "Int64.Type"),
    "decimal": ("Currency.Type", "Currency.Type"),
    "dateTime": ("date", "type date"),
}
FACT = {
    "order_id": "string", "date_key": "int64", "product_id": "string",
    "region": "string", "customer_id": "string", "quantity": "int64",
    "sales_amount": "decimal", "profit": "decimal", "return_flag": "string",
}
DIM_DATE = {"date_key": "int64", "full_date": "dateTime", "year": "int64", "month": "string"}
DIM_PRODUCT = {"product_id": "string", "product_name": "string", "category": "string", "product_label": "string"}
DIM_REGION = {"region_name": "string"}
DIM_CUSTOMER = {"customer_id": "string"}
TOP_SALES = """
VAR CurrentLabel = SELECTEDVALUE('Dim Product'[product_label])
VAR Candidates =
    FILTER(
        ADDCOLUMNS(ALLSELECTED('Dim Product'[product_label]), "CandidateSales", [Total Sales]),
        NOT ISBLANK([CandidateSales])
    )
VAR TopProducts = TOPN(10, Candidates, [CandidateSales], DESC, 'Dim Product'[product_label], ASC)
RETURN IF(CONTAINS(TopProducts, 'Dim Product'[product_label], CurrentLabel), [Total Sales])
""".strip()
MEASURES = {
    "Total Sales": ("SUM('Fact Sales'[sales_amount])", "money"),
    "Total Profit": ("SUM('Fact Sales'[profit])", "money"),
    "Total Orders": ("DISTINCTCOUNT('Fact Sales'[order_id])", "count"),
    "Fact Rows": ("COUNTROWS('Fact Sales')", "count"),
    "Units Sold": ("SUM('Fact Sales'[quantity])", "count"),
    "Profit Margin %": ("DIVIDE([Total Profit], [Total Sales])", "percent"),
    "Average Order Value": ("DIVIDE([Total Sales], [Total Orders])", "money"),
    "Return Rate %": ("""DIVIDE(CALCULATE([Total Orders], 'Fact Sales'[return_flag] = "Y"), [Total Orders])""", "percent"),
    "Top 10 Sales": (TOP_SALES, "money"),
    "Returned Orders": ('CALCULATE([Total Orders], \'Fact Sales\'[return_flag] = "Y")', "count"),
    "Returned Order Sales": ('CALCULATE([Total Sales], \'Fact Sales\'[return_flag] = "Y")', "money"),
}


def save(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def schema(path):
    return {"$schema": MS + path + "/schema.json"}


def report_schema(kind, version):
    return schema(f"item/report/definition/{kind}/{version}")


def table(name, data, fields):
    rows = data[list(fields)].astype(object).where(pd.notna(data[list(fields)]), None).values.tolist()
    compressed = zlib.compressobj(level=9, wbits=-15)
    raw = json.dumps(rows, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    payload = base64.b64encode(compressed.compress(raw) + compressed.flush()).decode("ascii")
    # Short chunks avoid the editor line limit. Desktop loads these into the model on refresh.
    chunks = [payload[i:i + 2000] for i in range(0, len(payload), 2000)]
    names = ", ".join(json.dumps(k) for k in fields)
    converters = ", ".join("{" + json.dumps(k) + ", " + TYPES[v][1] + "}"
                           for k, v in fields.items() if TYPES[v][1])
    expression = [
        "let",
        "    Encoded = Text.Combine({",
        ",\n".join('        "' + part + '"' for part in chunks),
        "    }),",
        '    Rows = Json.Document(Binary.Decompress(Binary.FromText(Encoded, BinaryEncoding.Base64), Compression.Deflate)),',
        "    Source = Table.FromRows(Rows, {" + names + "}),",
        '    Typed = Table.TransformColumnTypes(Source, {' + converters + '}, "en-US")' if converters else "    Typed = Source",
        "in Typed",
    ]
    cols = []
    for key, kind in fields.items():
        col = dict(name=key, dataType=kind, sourceColumn=key, summarizeBy="none")
        if kind == "dateTime":
            col.update(formatString="yyyy-MM-dd", dataCategory="PaddedDateTableDates")
        cols.append(col)
    t = dict(name=name, columns=cols, partitions=[
        dict(name=name, mode="import", source=dict(type="m", expression=expression))
    ])
    if name == "Dim Date":
        t["dataCategory"] = "Time"
        next(col for col in cols if col["name"] == "full_date")["isKey"] = True
    if name == "Fact Sales":
        t["measures"] = [dict(name=n, expression=dax, formatString=FORMATS[fmt])
                         for n, (dax, fmt) in MEASURES.items()]
    return t


def build_model(template):
    if template:
        frame = pd.DataFrame(columns=FACT)
        dims = [(name, pd.DataFrame(columns=fields), fields) for name, fields in [
            ("Dim Date", DIM_DATE), ("Dim Product", DIM_PRODUCT),
            ("Dim Region", DIM_REGION), ("Dim Customer", DIM_CUSTOMER),
        ]]
    else:
        frame = pd.read_csv(ROOT / "data/clean/sales_clean.csv", dtype={"order_id": str, "customer_id": str})
        dates = pd.Series(pd.date_range(f"{frame.year.min()}-01-01", f"{frame.year.max()}-12-31"))
        calendar = pd.DataFrame({
            "date_key": dates.dt.strftime("%Y%m%d").astype(int),
            "full_date": dates.dt.strftime("%Y-%m-%d"),
            "year": dates.dt.year, "month": dates.dt.strftime("%Y-%m"),
        })
        product = frame[["product_id", "product_name", "product_category"]].drop_duplicates("product_id")
        product = product.rename(columns={"product_category": "category"})
        product["product_label"] = product["category"] + " - " + product["product_name"]
        dims = [
            ("Dim Date", calendar, DIM_DATE), ("Dim Product", product, DIM_PRODUCT),
            ("Dim Region", frame[["region"]].drop_duplicates().rename(columns={"region": "region_name"}), DIM_REGION),
            ("Dim Customer", frame[["customer_id"]].drop_duplicates(), DIM_CUSTOMER),
        ]
    relations = [
        dict(name=f"Sales_{fc}", fromTable="Fact Sales", fromColumn=fc,
             toTable=t, toColumn=tc, crossFilteringBehavior="oneDirection")
        for fc, t, tc in [
            ("date_key", "Dim Date", "date_key"), ("product_id", "Dim Product", "product_id"),
            ("region", "Dim Region", "region_name"), ("customer_id", "Dim Customer", "customer_id"),
        ]
    ]
    save(MODEL / "model.bim", {
        "name": NAME, "compatibilityLevel": 1567, "model": {
            "culture": "en-US", "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "tables": [table("Fact Sales", frame, FACT)] + [table(*dim) for dim in dims],
            "relationships": relations,
        },
    })


def field(ref):
    entity, prop = ref.split(".", 1)
    kind = "Measure" if entity == "Fact Sales" and prop in MEASURES else "Column"
    return {kind: {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def visual(key, kind, title, rect, roles, sort=None, page="Overview"):
    x, y, width, height = rect
    state = {}
    for role, refs in roles.items():
        projections = []
        for index, ref in enumerate(refs):
            item = dict(field=field(ref), queryRef=ref, nativeQueryRef=ref.split(".", 1)[1])
            if role == "Category" and len(refs) > 1:
                item["active"] = index == 0
            projections.append(item)
        state[role] = {"projections": projections}
    def literal(value):
        return {"expr": {"Literal": {"Value": value}}}
    properties = {"show": literal("true"), "text": literal("'" + title.replace("'", "''") + "'"), "fontSize": literal("13D")}
    query = {"queryState": state}
    if sort:
        query["sortDefinition"] = {"sort": [{"field": field(sort[0]), "direction": sort[1]}], "isDefaultSort": True}
    save(DEFINITION / "pages" / page / "visuals" / key / "visual.json", dict(
        **report_schema("visualContainer", "2.1.0"), name=key,
        position=dict(x=x, y=y, z=y, width=width, height=height, tabOrder=x + y),
        visual=dict(visualType=kind, query=query, visualContainerObjects={"title": [{"properties": properties}]},
                    drillFilterOtherVisuals=True),
    ))


def build_report():
    save(OUT / f"{NAME}.pbip", dict(**schema("pbip/pbipProperties/1.0.0"), version="1.0",
         artifacts=[{"report": {"path": REPORT.name}}], settings={"enableAutoRecovery": True}))
    save(MODEL / "definition.pbism", dict(**schema("item/semanticModel/definitionProperties/1.0.0"), version="1.0", settings={}))
    save(REPORT / "definition.pbir", dict(**schema("item/report/definitionProperties/2.0.0"), version="4.0",
         datasetReference={"byPath": {"path": "../" + MODEL.name}}))
    save(DEFINITION / "version.json", dict(**report_schema("versionMetadata", "1.0.0"), version="2.0.0"))
    theme = json.loads((OUT / "Sales_Dashboard_Theme.json").read_text(encoding="utf-8"))
    save(REPORT / "StaticResources/RegisteredResources/Sales.json", theme)
    save(DEFINITION / "report.json", dict(**report_schema("report", "2.1.0"),
        themeCollection={"customTheme": {"name": "Sales", "reportVersionAtImport": "5.55", "type": "RegisteredResources"}},
        resourcePackages=[dict(name="RegisteredResources", type="RegisteredResources",
                           items=[dict(name="Sales", path="Sales.json", type="CustomTheme")])]))
    save(DEFINITION / "pages/pages.json", dict(**report_schema("pagesMetadata", "1.0.0"),
         pageOrder=["Overview"], activePageName="Overview"))
    save(DEFINITION / "pages/Overview/page.json", dict(**report_schema("page", "2.0.0"),
         name="Overview", displayName="MarginScope | Sales overview", displayOption="FitToPage", width=1280, height=830))
    for idx, (label, ref) in enumerate([
        ("Region", "Dim Region.region_name"), ("Category", "Dim Product.category"), ("Year", "Dim Date.year"),
    ]):
        visual("slicer" + str(idx), "slicer", label, (20 + idx * 418, 12, 399, 112), {"Values": [ref]})
    kpis = ["Total Sales", "Total Profit", "Total Orders", "Units Sold", "Profit Margin %"]
    for idx, kpi in enumerate(kpis):
        visual("kpi" + str(idx), "card", kpi, (20 + idx * 250, 135, 240, 95), {"Values": ["Fact Sales." + kpi]})
    sales = "Fact Sales.Total Sales"
    month = "Dim Date.month"
    visual("trend", "lineChart", "Monthly Trend | Drill to day", (20, 245, 750, 295),
           {"Category": [month, "Dim Date.full_date"], "Y": [sales]}, (month, "Ascending"))
    visual("region", "clusteredBarChart", "Regional Sales", (785, 245, 475, 295),
           {"Category": ["Dim Region.region_name"], "Y": [sales]}, (sales, "Descending"))
    top_sales = "Fact Sales.Top 10 Sales"
    visual("top10", "tableEx", "Top 10 Products by Sales", (20, 555, 750, 255),
           {"Values": ["Dim Product.product_label", top_sales]}, (top_sales, "Descending"))
    visual("category", "clusteredBarChart", "Profit by Category", (785, 555, 475, 255),
           {"Category": ["Dim Product.category"], "Y": ["Fact Sales.Total Profit"]}, ("Fact Sales.Total Profit", "Descending"))



def build_returns_page():
    save(DEFINITION / "pages/pages.json", dict(**report_schema("pagesMetadata", "1.0.0"),
         pageOrder=["Overview", "Returns"], activePageName="Returns"))
    save(DEFINITION / "pages/Returns/page.json", dict(**report_schema("page", "2.0.0"),
         name="Returns", displayName="Returns and profit margin", displayOption="FitToPage", width=1280, height=830))
    for idx, (label, ref) in enumerate([
        ("Region", "Dim Region.region_name"), ("Category", "Dim Product.category"), ("Year", "Dim Date.year"),
    ]):
        visual("filter" + str(idx), "slicer", label, (20 + idx * 418, 12, 399, 112),
               {"Values": [ref]}, page="Returns")
    for idx, kpi in enumerate(["Total Sales", "Total Profit", "Total Orders", "Returned Orders", "Return Rate %"]):
        visual("returnKpi" + str(idx), "card", kpi, (20 + idx * 250, 135, 240, 95),
               {"Values": ["Fact Sales." + kpi]}, page="Returns")
    visual("returnTrend", "lineChart", "Return rate by month | drill to day", (20,245,750,295),
           {"Category": ["Dim Date.month", "Dim Date.full_date"], "Y": ["Fact Sales.Return Rate %"]},
           ("Dim Date.month", "Ascending"), page="Returns")
    visual("regionReturns", "clusteredBarChart", "Regional return rate", (785,245,475,295),
           {"Category": ["Dim Region.region_name"], "Y": ["Fact Sales.Return Rate %"]}, page="Returns")
    visual("categoryMargin", "clusteredBarChart", "Weighted profit margin by category", (20,555,750,255),
           {"Category": ["Dim Product.category"], "Y": ["Fact Sales.Profit Margin %"]}, page="Returns")
    visual("returnSales", "tableEx", "Sales value of returned orders", (785,555,475,255),
           {"Values": ["Dim Product.category", "Fact Sales.Returned Orders", "Fact Sales.Returned Order Sales"]}, page="Returns")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", action="store_true", help="Build an empty model for source distribution")
    args = parser.parse_args()
    build_model(args.template)
    build_report()
    build_returns_page()
    print("Open powerbi/MarginScope.pbip in Power BI Desktop and select Refresh.")
