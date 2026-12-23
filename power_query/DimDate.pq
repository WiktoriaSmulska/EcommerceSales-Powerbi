// DimDate — Dedicated Calendar Table (2024-01-01 to 2025-12-31)
let
    StartDate = #date(2024, 1, 1),
    EndDate = #date(2025, 12, 31),
    DayCount = Duration.Days(EndDate - StartDate) + 1,
    DateList = List.Dates(StartDate, DayCount, #duration(1, 0, 0, 0)),
    ToTable = Table.FromList(DateList, Splitter.SplitByNothing(), {"Date"}, null, ExtraValues.Error),
    TypedDate = Table.TransformColumnTypes(ToTable, {{"Date", type date}}),
    AddedYear = Table.AddColumn(TypedDate, "Year", each Date.Year([Date]), Int64.Type),
    AddedQuarter = Table.AddColumn(AddedYear, "Quarter", each "Q" & Text.From(Date.QuarterOfYear([Date])), type text),
    AddedMonthNum = Table.AddColumn(AddedQuarter, "MonthNum", each Date.Month([Date]), Int64.Type),
    AddedMonthName = Table.AddColumn(AddedMonthNum, "MonthName", each Date.ToText([Date], "MMM", "en-US"), type text),
    AddedYearMonth = Table.AddColumn(AddedMonthName, "YearMonth", each Date.ToText([Date], "yyyy-MM"), type text),
    AddedDayOfWeek = Table.AddColumn(AddedYearMonth, "DayOfWeek", each Date.ToText([Date], "ddd", "en-US"), type text),
    AddedIsWeekend = Table.AddColumn(AddedDayOfWeek, "IsWeekend", each Date.DayOfWeek([Date], Day.Monday) >= 5, type logical)
in
    AddedIsWeekend
