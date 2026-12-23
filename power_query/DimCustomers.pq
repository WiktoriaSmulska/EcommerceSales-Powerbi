// DimCustomers — Cleans customers_raw.csv: trims whitespace and normalizes City casing
let
    Source = Csv.Document(
        File.Contents(DataFolderPath & "\raw\customers_raw.csv"),
        [Delimiter = ",", Columns = 5, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    CleanedCity = Table.TransformColumns(
        PromotedHeaders,
        {{"City", each Text.Proper(Text.Trim(_)), type text}}
    ),
    Typed = Table.TransformColumnTypes(
        CleanedCity,
        {
            {"CustomerID", type text},
            {"CustomerSegment", type text},
            {"Country", type text},
            {"City", type text},
            {"SignupDate", type date}
        },
        "en-US"
    )
in
    Typed
