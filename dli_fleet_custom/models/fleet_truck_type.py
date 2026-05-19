from odoo import api, fields, models


class FleetTruckType(models.Model):
    _name = 'fleet.truck.type'
    _description = 'Fleet Truck Type'

    code = fields.Char('Code')
    name = fields.Char('Name')
