from odoo import fields, models


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    def _prepare_source_sale_order_line_vals(self, sequence):
        self.ensure_one()
        if self.display_type:
            return {
                "display_type": self.display_type,
                "name": self.name,
                "sequence": sequence,
            }
        return {
            "product_id": self.product_id.id,
            "product_uom_qty": self.product_uom_qty,
            "product_uom_id": self.product_uom_id.id if self.product_uom_id else False,
            "price_unit": self.price_unit,
            "discount": self.discount,
            "name": self.name,
            "sequence": sequence,
            "tax_ids": [fields.Command.set(self.tax_ids.ids)],
            "customer_lead": self.customer_lead,
        }
