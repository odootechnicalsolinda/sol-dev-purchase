from odoo import models, fields, api


class HrAdministrationFee(models.Model):
    _name = 'hr.administration.fee'
    _description = 'Hr Administration Fee'

    name = fields.Char('Name')
    value = fields.Float('Value')