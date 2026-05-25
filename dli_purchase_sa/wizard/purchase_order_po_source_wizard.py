from odoo import _, api, fields, models


class PurchaseOrderPOSourceWizard(models.TransientModel):
    _name = "purchase.order.po.source.wizard"
    _description = "Create RFQ from PO Sources"

    order_ids = fields.Many2many(
        comodel_name="purchase.order",
        string="PO Sources",
        readonly=True,
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Vendor",
        readonly=True,
    )
    po_source_note = fields.Text(
        string="Notes",
        compute="_compute_po_source_note",
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        orders = self.env["purchase.order"].browse(self.env.context.get("active_ids", []))
        orders._validate_po_sources(require_multiple=True)
        res.update({
            "order_ids": [fields.Command.set(orders.ids)],
            "partner_id": orders.partner_id.id,
        })
        return res

    @api.depends("order_ids")
    def _compute_po_source_note(self):
        for wizard in self:
            if wizard.order_ids:
                lines = []
                for order in wizard.order_ids:
                    lines.append(f"• {order.name} ({len(order.order_line)} lines)")
                wizard.po_source_note = _(
                    "The following Purchase Orders will be used as source documents for a single RFQ:\n%s\n\n"
                    "After processing:\n"
                    "- A new RFQ will be created.\n"
                    "- Source Purchase Orders will remain in their current state.\n",
                    "\n".join(lines),
                )
            else:
                wizard.po_source_note = False

    def action_create_rfq(self):
        self.ensure_one()
        new_rfq = self.order_ids._create_rfq_from_po_sources()
        return self.order_ids._get_related_purchase_order_action(
            name=_("RFQ"),
            orders=new_rfq,
            action_xml_id="purchase.purchase_rfq",
        )
