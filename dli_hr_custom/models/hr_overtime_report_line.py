from odoo import models, fields, api


class HrOvertimeReportLine(models.Model):
    _name = 'hr.overtime.report.line'
    _description = 'HR Overtime Report Line'


    report_id = fields.Many2one('hr.overtime.report', ondelete='cascade')
    item = fields.Char(string='Item')
    shift = fields.Float(string='Shift')
    shift_price = fields.Float(string='Shift Price')
    daytime = fields.Float(string='Daytime')
    daytime_price = fields.Float(string='Daytime Price')
    warehouse = fields.Char(string='Warehouse')
    amount = fields.Float(string='Amount', compute='_compute_amount', store=True)

    @api.depends('shift_price', 'daytime_price')
    def _compute_amount(self):
        for line in self:
            line.amount = line.shift_price + line.daytime_price