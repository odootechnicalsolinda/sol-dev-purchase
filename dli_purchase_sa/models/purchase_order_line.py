from odoo import fields, models


class PurchaseOrderLine(models.Model):
    _inherit = "purchase.order.line"

    def _prepare_source_purchase_order_line_vals(self, sequence):
        self.ensure_one()
        if self.display_type:
            return {
                "display_type": self.display_type,
                "name": self.name,
                "sequence": sequence,
                "product_qty": 0.0,
                "price_unit": 0.0,
                "product_uom_id": False,
                "date_planned": False,
            }
        return {
            "product_id": self.product_id.id,
            "product_qty": self.product_qty,
            "product_uom_id": self.product_uom_id.id if self.product_uom_id else False,
            "price_unit": self.price_unit,
            "discount": self.discount,
            "name": self.name,
            "sequence": sequence,
            "tax_ids": [fields.Command.set(self.tax_ids.ids)],
            "date_planned": self.date_planned,
        }

    def _prepare_source_rfq_line_vals(self, sequence):
        self.ensure_one()
        if self.display_type:
            return {
                "display_type": self.display_type,
                "name": self.name,
                "sequence": sequence,
                "product_qty": 0.0,
                "price_unit": 0.0,
                "product_uom_id": False,
                "date_planned": False,
            }
        return {
            "product_id": self.product_id.id,
            "product_qty": self.product_qty,
            "product_uom_id": self.product_uom_id.id if self.product_uom_id else False,
            "price_unit": self.price_unit,
            "discount": self.discount,
            "name": self.name,
            "sequence": sequence,
            "tax_ids": [fields.Command.set(self.tax_ids.ids)],
            "date_planned": self.date_planned,
        }
