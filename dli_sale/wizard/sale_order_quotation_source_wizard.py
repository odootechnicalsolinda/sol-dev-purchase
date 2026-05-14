from odoo import _, api, fields, models


class SaleOrderQuotationSourceWizard(models.TransientModel):
    _name = "sale.order.quotation.source.wizard"
    _description = "Create Sales Order from Quotation Sources"

    order_ids = fields.Many2many(
        comodel_name="sale.order",
        string="Quotation Sources",
        readonly=True,
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Customer",
        readonly=True,
    )
    quotation_source_note = fields.Text(
        string="Notes",
        compute="_compute_quotation_source_note",
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        orders = self.env["sale.order"].browse(self.env.context.get("active_ids", []))
        orders._validate_quotation_sources(require_multiple=True)
        res.update({
            "order_ids": [fields.Command.set(orders.ids)],
            "partner_id": orders.partner_id.id,
        })
        return res

    @api.depends("order_ids")
    def _compute_quotation_source_note(self):
        for wizard in self:
            if wizard.order_ids:
                lines = []
                for order in wizard.order_ids:
                    lines.append(f"• {order.name} ({len(order.order_line)} lines)")
                wizard.quotation_source_note = _(
                    "The following Quotations will be used as source documents for a single Sales Order:\n%s\n\n"
                    "After processing:\n"
                    "- A new confirmed Sales Order will be created.\n"
                    "- Source Quotations will remain in their current state.\n"
                    "- One Delivery and one Invoice will be generated from the created SO.",
                    "\n".join(lines),
                )
            else:
                wizard.quotation_source_note = False

    def action_create_sales_order(self):
        """Create a single Sales Order from selected quotation sources."""
        self.ensure_one()
        new_order = self.order_ids._create_sale_order_from_quotation_sources()
        new_order.action_confirm()
        return self.order_ids._get_related_sale_order_action(
            name=_("Sales Order"),
            orders=new_order,
            action_xml_id="sale.action_orders",
        )
