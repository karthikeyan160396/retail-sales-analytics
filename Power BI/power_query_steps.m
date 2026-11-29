// Get Data > Text/CSV for each file in /model, then in Power Query (Transform Data):
// fact_sales
let
    Source   = Csv.Document(File.Contents("C:\path\model\fact_sales.csv"), [Delimiter=",", Encoding=65001, PromoteHeaders=true]),
    Typed    = Table.TransformColumnTypes(Source, {{"order_date", type date}, {"quantity", Int64.Type},
                                                   {"discount", type number}, {"returned", Int64.Type}}),
    NoDupes  = Table.Distinct(Typed, {"order_id"}),
    NoNulls  = Table.SelectRows(NoDupes, each [order_id] <> null and [customer_id] <> null and [product_id] <> null)
in NoNulls
// dim_product: set list_price and unit_cost to Fixed decimal number; dim_date: set date column to Date type.
