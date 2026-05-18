# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class dli_fleet_custom(models.Model):
#     _name = 'dli_fleet_custom.dli_fleet_custom'
#     _description = 'dli_fleet_custom.dli_fleet_custom'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100
