from odoo import api, fields, models


class FleetRoutingPath(models.Model):
    _name = 'fleet.routing.path'
    _description = 'Fleet Routing Path'

    name = fields.Char('Name', compute='_compute_name', store=True)
    departure = fields.Char('Departure')
    destination = fields.Char('Destination')

    @api.depends('departure', 'destination')
    def _compute_name(self):
        for rec in self:
            front = rec.departure or ''
            ending = rec.destination or ''
            rec.name = front + ' - ' + ending