from odoo import models, fields, api


class HrOvertimeReport(models.Model):
    _name = 'hr.overtime.report'
    _description = 'HR Overtime Report'

    def _default_admin_fee(self):
        """ Set default admin fee.
        """
        admin_fee_id = self.env["hr.administration.fee"].search([], limit=1)
        return admin_fee_id.id if admin_fee_id else False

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

    fee_id = fields.Many2one('hr.administration.fee', string='Administration Fee', default=_default_admin_fee)
    fee_name = fields.Char('Fee Name', related='fee_id.name')
    fee_value = fields.Float('Fee Value', related='fee_id.value')

    total_amount = fields.Float(string='Total', compute='_compute_totals', store=True)
    admin_fee = fields.Float(string='Administration Fee', compute='_compute_totals', store=True)
    total_paid = fields.Float(string='Paid', compute='_compute_totals', store=True)

    state = fields.Selection([
        ('draft', 'Draft'),
        ('approved', 'Approved')
    ], default='draft', string='Status')

    # ----------------------------------------------------------------
    # Server-side write protection
    # ----------------------------------------------------------------

    def _check_user_can_write(self):
        """Raise if the current user (non-manager/admin) tries to edit
        a record that is no longer in draft state."""
        is_manager = self.env.user.has_group('dli_hr_custom.group_overtime_manager')
        is_admin = self.env.user.has_group('dli_hr_custom.group_overtime_admin')
        if is_manager or is_admin:
            return
        # User group: only draft records are editable
        for rec in self:
            if rec.state != 'draft':
                raise UserError(
                    "You can only edit overtime records that are in Draft state. "
                    "Record '%s' is currently '%s'." % (rec.name, rec.state)
                )

    def write(self, vals):
        # Skip state-change writes triggered by approve/invoice actions
        if set(vals.keys()) != {'state'}:
            self._check_user_can_write()
        return super().write(vals)

    @api.depends('fee_id', 'fee_value', 'line_ids.amount')
    def _compute_totals(self):
        for reg in self:
            total = sum(line.amount for line in reg.line_ids)
            reg.total_amount = total
            reg.admin_fee = total * reg.fee_value/100
            reg.total_paid = total + reg.admin_fee

    def action_approve(self):
        if not self.env.user.has_group('dli_hr_custom.group_overtime_manager'):
            raise UserError("Only Managers or Administrators can approve overtime reports.")
        self.write({'state': 'approved'})

    def action_create_invoice(self):
        if not self.env.user.has_group('dli_hr_custom.group_overtime_manager'):
            raise UserError("Only Managers or Administrators can create invoices.")

        # Logika pembuatan vendor bill atau customer invoice (account.move)

        self.ensure_one()

        # Menyiapkan baris invoice (invoice lines)
        invoice_lines = []

        # 1. Tambahkan baris dari detail overtime
        for line in self.line_ids:
            invoice_lines.append((0, 0, {
                'name': f"Overtime: {line.product_id.name if line.product_id else ''} - {line.warehouse}",
                'quantity': 1,
                'price_unit': line.amount,
            }))

        # 2. Tambahkan baris untuk Admin Fee
        invoice_lines.append((0, 0, {
            'name': f"{self.fee_name} ({self.fee_value}%)",
            'quantity': 1,
            'price_unit': self.admin_fee,
        }))

        # Membuat record invoice (account.move)
        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice', # Customer Invoice
            'partner_id': self.partner_id.id,
            'invoice_date': fields.Date.today(),
            'invoice_line_ids': invoice_lines,
            # Field custom jika ingin mencatat referensi balik
            'narration': f"Overtime Report for Month: {dict(self._fields['month'].selection).get(self.month)}",
        })

        # Return action untuk membuka invoice yang baru dibuat
        return {
            'name': 'Customer Invoice',
            'view_mode': 'form',
            'res_model': 'account.move',
            'res_id': invoice.id,
            'type': 'ir.actions.act_window',
        }
