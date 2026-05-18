from odoo import models, fields, api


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

    @api.depends('shift_price', 'daytime_price')
    def _compute_amount(self):
        for line in self:
            line.amount = line.shift_price + line.daytime_price