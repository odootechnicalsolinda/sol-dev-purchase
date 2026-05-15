from odoo import models, fields, api


class HrOvertimeReport(models.Model):
    _name = 'hr.overtime.report'
    _description = 'HR Overtime Report'

    name = fields.Char(string='Reference', default='New', copy=False, readonly=True)
    month = fields.Selection([
        ('01', 'January'), ('02', 'February'), ('03', 'March'),
        ('04', 'April'), ('05', 'May'), ('06', 'June'),
        ('07', 'July'), ('08', 'August'), ('09', 'September'),
        ('10', 'October'), ('11', 'November'), ('12', 'December')
    ], string='Month', required=True)

    site_id = fields.Many2one('hr.site.location', string='Site', required=True) # Buat master site terpisah
    customer_id = fields.Many2one('res.partner', string='Customer', required=True)
    line_ids = fields.One2many('hr.overtime.report.line', 'report_id', string='Overtime Lines')

    total_amount = fields.Float(string='Total', compute='_compute_totals', store=True)
    admin_fee = fields.Float(string='Administration Fee (12.5%)', compute='_compute_totals', store=True)
    total_paid = fields.Float(string='Paid', compute='_compute_totals', store=True)

    state = fields.Selection([
        ('draft', 'Draft'),
        ('approved', 'Approved')
    ], default='draft', string='Status')

    @api.depends('line_ids.amount')
    def _compute_totals(self):
        for reg in self:
            total = sum(line.amount for line in reg.line_ids)
            reg.total_amount = total
            reg.admin_fee = total * 0.125
            reg.total_paid = total + reg.admin_fee

    def action_approve(self):
        self.write({'state': 'approved'})

    def action_create_invoice(self):
        # Logika pembuatan vendor bill atau customer invoice (account.move)
        pass
