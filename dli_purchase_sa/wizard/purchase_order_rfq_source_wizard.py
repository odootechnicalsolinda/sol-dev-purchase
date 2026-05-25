from odoo import _, api, fields, models


class PurchaseOrderRFQSourceWizard(models.TransientModel):
    _name = "purchase.order.rfq.source.wizard"
    _description = "Create Purchase Order from RFQ Sources"

    order_ids = fields.Many2many(
        comodel_name="purchase.order",
        string="RFQ Sources",
        readonly=True,
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Vendor",
        readonly=True,
    )
    rfq_source_note = fields.Text(
        string="Notes",
        compute="_compute_rfq_source_note",
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        orders = self.env["purchase.order"].browse(self.env.context.get("active_ids", []))
        orders._validate_rfq_sources(require_multiple=True)
        res.update({
            "order_ids": [fields.Command.set(orders.ids)],
            "partner_id": orders.partner_id.id,
        })
        return res

    @api.depends("order_ids")
    def _compute_rfq_source_note(self):
        for wizard in self:
            if wizard.order_ids:
                lines = []
                for order in wizard.order_ids:
                    lines.append(f"• {order.name} ({len(order.order_line)} lines)")
                wizard.rfq_source_note = _(
                    "The following RFQs will be used as source documents for a single Purchase Order:\n%s\n\n"
                    "After processing:\n"
                    "- A new Purchase Order will be created and confirmed.\n"
                    "- Source RFQs will remain in their current state.\n",
                    "\n".join(lines),
                )
            else:
                wizard.rfq_source_note = False

    def action_create_purchase_order(self):
        self.ensure_one()
        new_order = self.order_ids._create_purchase_order_from_rfq_sources()
        new_order.button_confirm()
        return self.order_ids._get_related_purchase_order_action(
            name=_("Purchase Order"),
            orders=new_order,
            action_xml_id="purchase.purchase_form_action",
        )
