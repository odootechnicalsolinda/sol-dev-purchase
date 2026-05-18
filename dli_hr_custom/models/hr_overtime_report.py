from odoo import models, fields, api


class HrOvertimeReport(models.Model):
    _name = 'hr.overtime.report'
    _description = 'HR Overtime Report'

    name = fields.Char(string='Name', default='New', copy=False) #, readonly=False
    month = fields.Selection([
        ('01', 'January'), ('02', 'February'), ('03', 'March'),
        ('04', 'April'), ('05', 'May'), ('06', 'June'),
        ('07', 'July'), ('08', 'August'), ('09', 'September'),
        ('10', 'October'), ('11', 'November'), ('12', 'December')
    ], string='Month', required=True)

    site_id = fields.Many2one('hr.site.location', string='Site', required=True) # Buat master site terpisah
    partner_id = fields.Many2one('res.partner', string='Customer', required=True)
    line_ids = fields.One2many('hr.overtime.report.line', 'report_id', string='Overtime Lines')

    show_daytime_fields = fields.Boolean('Show Daytime Fields', related='site_id.must_fill_daytime')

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

        self.ensure_one()

        # Menyiapkan baris invoice (invoice lines)
        invoice_lines = []

        # 1. Tambahkan baris dari detail overtime
        for line in self.line_ids:
            invoice_lines.append((0, 0, {
                'name': f"Overtime: {line.item} - {line.warehouse}",
                'quantity': 1,
                'price_unit': line.amount,
            }))

        # 2. Tambahkan baris untuk Admin Fee
        invoice_lines.append((0, 0, {
            'name': 'Administration Fee (12.5%)',
            'quantity': 1,
            'price_unit': self.admin_fee,
        }))

        # Membuat record invoice (account.move)
        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice', # Customer Invoice
            'partner_id': self.customer_id.id,
            'invoice_date': fields.Date.today(),
            'invoice_line_ids': invoice_lines,
            # Field custom jika ingin mencatat referensi balik
            'narration': f"Overtime Report for Month: {self.month}",
        })

        # Return action untuk membuka invoice yang baru dibuat
        return {
            'name': 'Customer Invoice',
            'view_mode': 'form',
            'res_model': 'account.move',
            'res_id': invoice.id,
            'type': 'ir.actions.act_window',
        }
