from odoo import models, fields

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    product_name = fields.Char(string="Product Name")
    pol = fields.Char(string="POL")
    pod = fields.Char(string="POD")
    consignee_name = fields.Char(string="Consignee Name")
    total_packaging = fields.Char(string="Total Packaging")
    total_gw = fields.Char(string="Total GW")
    total_volume = fields.Char(string="Total Volume")
    shipping_mark = fields.Char(string="Shipping Mark")
    equipment = fields.Char(string="Equipment")
    shipper_name = fields.Char(string="Shipper Name")
