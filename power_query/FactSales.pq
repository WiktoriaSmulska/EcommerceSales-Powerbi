// FactSales — Appends orders_2024 + orders_2025, fills down SalesChannel, deduplicates, cleans prices/dates, merges Returns & UnitCost
let
    LoadOrders = (fileName as text) as table =>
        let
            Raw = Csv.Document(
                File.Contents(DataFolderPath & "\raw\" & fileName),
                [Delimiter = ",", Columns = 9, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
            ),
            Promoted = Table.PromoteHeaders(Raw, [PromoteAllScalars = true])
        in
            Promoted,

    Orders2024 = LoadOrders("orders_2024.csv"),
    Orders2025 = LoadOrders("orders_2025.csv"),
    AppendedOrders = Table.Combine({Orders2024, Orders2025}),

    EmptyToNull = Table.ReplaceValue(AppendedOrders, "", null, Replacer.ReplaceValue, {"SalesChannel"}),
    FilledChannel = Table.FillDown(EmptyToNull, {"SalesChannel"}),
    Deduplicated = Table.Distinct(FilledChannel, {"OrderLineID"}),

    ParseMixedDate = (txt as text) as date =>
        if Text.Contains(txt, "/") then
            Date.FromText(txt, [Format = "dd/MM/yyyy", Culture = "en-GB"])
        else
            Date.FromText(txt, [Format = "yyyy-MM-dd", Culture = "en-US"]),

    CleanPriceText = (val as any) as number =>
        let
            txt = Text.Trim(Text.From(val)),
            noCur = Text.Replace(Text.Replace(Text.Replace(txt, "EUR", ""), "€", ""), " ", ""),
            normalized = Text.Replace(noCur, ",", ".")
        in
            Number.FromText(normalized, "en-US"),

    ParsedDatesAndPrices = Table.TransformColumns(
        Deduplicated,
        {
            {"OrderDate", ParseMixedDate, type date},
            {"UnitPrice", CleanPriceText, type number}
        }
    ),
    TypedBase = Table.TransformColumnTypes(
        ParsedDatesAndPrices,
        {
            {"OrderLineID", type text},
            {"OrderID", type text},
            {"ProductID", type text},
            {"CustomerID", type text},
            {"SalesChannel", type text},
            {"Quantity", Int64.Type},
            {"DiscountPct", type number}
        },
        "en-US"
    ),

    // Merge UnitCost from DimProducts (Left Outer Join)
    MergedProducts = Table.NestedJoin(TypedBase, {"ProductID"}, DimProducts, {"ProductID"}, "Prod", JoinKind.LeftOuter),
    ExpandedCost = Table.ExpandTableColumn(MergedProducts, "Prod", {"UnitCost"}, {"UnitCost"}),

    // Merge Returns table (Left Outer Join)
    ReturnsRaw = Csv.Document(
        File.Contents(DataFolderPath & "\raw\returns.csv"),
        [Delimiter = ",", Columns = 3, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    ReturnsTable = Table.PromoteHeaders(ReturnsRaw, [PromoteAllScalars = true]),
    MergedReturns = Table.NestedJoin(ExpandedCost, {"OrderLineID"}, ReturnsTable, {"OrderLineID"}, "Ret", JoinKind.LeftOuter),
    ExpandedReturn = Table.ExpandTableColumn(MergedReturns, "Ret", {"ReturnID"}, {"ReturnID"}),

    AddedNetSales = Table.AddColumn(ExpandedReturn, "NetSales", each Number.Round([Quantity] * [UnitPrice] * (1 - [DiscountPct]), 2), type number),
    AddedCostAmount = Table.AddColumn(AddedNetSales, "CostAmount", each Number.Round([Quantity] * [UnitCost], 2), type number),
    AddedProfit = Table.AddColumn(AddedCostAmount, "Profit", each Number.Round([NetSales] - [CostAmount], 2), type number),
    AddedIsReturned = Table.AddColumn(AddedProfit, "IsReturned", each [ReturnID] <> null, type logical),

    CleanedColumns = Table.RemoveColumns(AddedIsReturned, {"UnitCost", "ReturnID"})
in
    CleanedColumns
