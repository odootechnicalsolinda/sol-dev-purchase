from odoo import models, fields


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    dli_department_id = fields.Many2one(
        'hr.department',
        string='Department'
    )

    dli_type = fields.Selection([
        ('trucking', 'TRUCKING'),
        ('shipping', 'SHIPPING'),
    ], string='Type')

    dli_shipper_name = fields.Char(
        string='Shipper Name'
    )

    dli_consignee_name = fields.Char(
        string='Consignee Name'
    )

    dli_pickup_address = fields.Char(
        string='Pick Up Address'
    )

    dli_delivery_address = fields.Char(
        string='Delivery Address'
    )

    dli_port_destination = fields.Char(
        string='Port Of Destination'
    )

    dli_port_landing = fields.Char(
        string='Port Of Landing'
    )

    dli_remark = fields.Text(
        string='Remark'
    )

    dli_sale_order_ids = fields.Many2many(
        'sale.order',
        string='Reference SO'
    )