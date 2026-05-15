from odoo import models, fields, api


class HrSiteLocation(models.Model):
    _name = 'hr.site.location'
    _description = 'HR Site Location'

    code = fields.Char('Code')
    name = fields.Char('Name')