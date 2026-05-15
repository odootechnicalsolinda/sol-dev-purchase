# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class dli_hr_custom(models.Model):
#     _name = 'dli_hr_custom.dli_hr_custom'
#     _description = 'dli_hr_custom.dli_hr_custom'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100
