{
    "name": "Purchase (DLI)",
    "version": "1.0.1",
    "category": "Purchase/Purchase",
    "summary": "RFQ Sources & Isolated Purchase Orders",
    "description": """
    Isolate RFQs and Purchase Orders with separate sequences.
    Confirming an RFQ creates a new Purchase Order while keeping the RFQ unchanged.
    Create one Purchase Order from multiple RFQ Sources (same vendor, still valid).
    Auto-close expired RFQs (cron job + manual button + batch processing).
    """,
    "author": "Dia Logistics Indonesia",
    "depends": ["purchase"],
    "data": [
        "security/ir.model.access.csv",
        "data/ir_sequence.xml",
        "data/ir_cron.xml",
        "wizard/purchase_order_rfq_source_wizard_views.xml",
        "wizard/purchase_order_po_source_wizard_views.xml",
        "views/purchase_order_views.xml",
    ],
    "installable": True,
    "auto_install": False,
    "license": "OPL-1",
}
