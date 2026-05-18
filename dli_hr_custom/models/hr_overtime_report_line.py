from odoo import models, fields, api
from odoo.exceptions import ValidationError


class HrOvertimeReportLine(models.Model):
    _name = 'hr.overtime.report.line'
    _description = 'HR Overtime Report Line'


    report_id = fields.Many2one('hr.overtime.report', ondelete='cascade')
    # item = fields.Char(string='Item')
    product_id = fields.Many2one('product.product', string='Item')
    product_tmpl_id = fields.Many2one('product.template', string='Template',
                                      related='product_id.product_tmpl_id')
    shift = fields.Float(string='Shift')
    shift_price = fields.Float(string='Shift Price')
    daytime = fields.Float(string='Daytime')
    daytime_price = fields.Float(string='Daytime Price')
    warehouse = fields.Float(string='Warehouse')
    amount = fields.Float(string='Amount', compute='_compute_amount', store=True)

    @api.constrains('shift', 'shift_price')
    def _constrains_float_fields(self):
        for rec in self:
            if rec.shift == 0.0:
                raise ValidationError('Must fill Shift!')
            if rec.shift_price == 0.0:
                raise ValidationError('Must fill Shift Price field!')
            if rec.report_id.show_daytime_fields:
                if rec.daytime == 0.0:
                    raise ValidationError('Must fill Daytime!')
                if rec.daytime_price == 0.0:
                    raise ValidationError('Must fill Daytime Price field!')

    @api.depends('shift_price', 'daytime_price')
    def _compute_amount(self):
        for line in self:
            line.amount = line.shift_price + line.daytime_price