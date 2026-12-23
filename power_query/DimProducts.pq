// DimProducts — Cleans products_raw.csv: trims text, splits Category | Subcategory, normalizes price columns
let
    Source = Csv.Document(
        File.Contents(DataFolderPath & "\raw\products_raw.csv"),
        [Delimiter = ",", Columns = 6, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    TrimmedName = Table.TransformColumns(PromotedHeaders, {{"ProductName", Text.Trim, type text}}),
    SplitCategory = Table.SplitColumn(
        TrimmedName,
        "Category_Subcategory",
        Splitter.SplitTextByDelimiter(" | ", QuoteStyle.Csv),
        {"Category", "Subcategory"}
    ),
    CleanPriceText = (val as any) as number =>
        let
            txt = Text.Trim(Text.From(val)),
            noCur = Text.Replace(Text.Replace(Text.Replace(txt, "EUR", ""), "€", ""), " ", ""),
            normalized = Text.Replace(noCur, ",", ".")
        in
            Number.FromText(normalized, "en-US"),
    ParsedPrices = Table.TransformColumns(
        SplitCategory,
        {
            {"UnitCost", CleanPriceText, type number},
            {"ListPrice", CleanPriceText, type number}
        }
    ),
    Typed = Table.TransformColumnTypes(
        ParsedPrices,
        {
            {"ProductID", type text},
            {"ProductName", type text},
            {"Category", type text},
            {"Subcategory", type text},
            {"Brand", type text}
        }
    )
in
    Typed
