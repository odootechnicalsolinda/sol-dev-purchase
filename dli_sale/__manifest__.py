{
    "name": "Sale (DLI)",
    "version": "1.0.0",
    "category": "Sales/Sales",
    "summary": "Quotation Sources & Auto-close Expired Quotations",
    "description": """
    Isolate Quotations and Sales Orders with separate sequences.
    Confirming a Quotation creates a new Sales Order while keeping the Quotation unchanged.
    Create one Sales Order from multiple Quotation Sources (same customer, still valid), generating 1 Delivery and 1 Invoice.
    Auto-close expired Quotations (cron job + manual button + batch processing).
    """,
    "author": "Dia Logistics Indonesia",
    "depends": ["mail", "sale_stock"],
    "data": [
        "security/ir.model.access.csv",
        "data/ir_sequence.xml",
        "data/ir_cron.xml",
        "wizard/sale_order_quotation_source_wizard_views.xml",
        "views/sale_order_views.xml",
        "views/sale_budget_target_views.xml",
    ],
    "installable": True,
    "auto_install": False,
    "license": "OPL-1",
}
