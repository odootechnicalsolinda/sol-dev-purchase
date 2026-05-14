from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class SaleBudgetTarget(models.Model):
    _name = "sale.budget.target"
    _description = "Sales & Cost Budget Target"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _mail_post_access = "read"
    _order = "year desc, partner_id"
    _rec_name = "display_name"

    _unique_partner_year_company = models.UniqueIndex(
        "(partner_id, year, company_id)",
        "Budget target already exists for this customer and year!",
    )

    # === FIELDS === #
    active = fields.Boolean(default=True, tracking=True)
    display_name = fields.Char(compute="_compute_display_name", store=True)
    partner_id = fields.Many2one(
        "res.partner",
        string="Customer",
        required=True,
        domain="[('parent_id', '=', False)]",
        index=True,
        tracking=True,
    )
    year = fields.Selection(
        selection="_get_year_selection",
        string="Year",
        required=True,
        default=lambda self: str(fields.Date.today().year),
        tracking=True,
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
        tracking=True,
    )
    currency_id = fields.Many2one(
        "res.currency",
        string="Currency",
        related="company_id.currency_id",
    )
    user_id = fields.Many2one(
        "res.users",
        string="Responsible",
        default=lambda self: self.env.user,
        domain="[('share', '=', False)]",
        tracking=True,
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("done", "Done"),
            ("cancelled", "Cancelled"),
        ],
        default="draft",
        required=True,
        tracking=True,
    )
    note = fields.Text(string="Notes", tracking=True)

    # Target Sales (per month)
    sales_m1 = fields.Monetary(string="Sales Jan", help="Target Sales January", tracking=True)
    sales_m2 = fields.Monetary(string="Sales Feb", help="Target Sales February", tracking=True)
    sales_m3 = fields.Monetary(string="Sales Mar", help="Target Sales March", tracking=True)
    sales_m4 = fields.Monetary(string="Sales Apr", help="Target Sales April", tracking=True)
    sales_m5 = fields.Monetary(string="Sales May", help="Target Sales May", tracking=True)
    sales_m6 = fields.Monetary(string="Sales Jun", help="Target Sales June", tracking=True)
    sales_m7 = fields.Monetary(string="Sales Jul", help="Target Sales July", tracking=True)
    sales_m8 = fields.Monetary(string="Sales Aug", help="Target Sales August", tracking=True)
    sales_m9 = fields.Monetary(string="Sales Sep", help="Target Sales September", tracking=True)
    sales_m10 = fields.Monetary(string="Sales Oct", help="Target Sales October", tracking=True)
    sales_m11 = fields.Monetary(string="Sales Nov", help="Target Sales November", tracking=True)
    sales_m12 = fields.Monetary(string="Sales Dec", help="Target Sales December", tracking=True)
    sales_total = fields.Monetary(
        string="Total Sales",
        compute="_compute_sales_total",
        store=True,
    )

    # Target Cost
    cost_m1 = fields.Monetary(string="Cost Jan", help="Target Cost January", tracking=True)
    cost_m2 = fields.Monetary(string="Cost Feb", help="Target Cost February", tracking=True)
    cost_m3 = fields.Monetary(string="Cost Mar", help="Target Cost March", tracking=True)
    cost_m4 = fields.Monetary(string="Cost Apr", help="Target Cost April", tracking=True)
    cost_m5 = fields.Monetary(string="Cost May", help="Target Cost May", tracking=True)
    cost_m6 = fields.Monetary(string="Cost Jun", help="Target Cost June", tracking=True)
    cost_m7 = fields.Monetary(string="Cost Jul", help="Target Cost July", tracking=True)
    cost_m8 = fields.Monetary(string="Cost Aug", help="Target Cost August", tracking=True)
    cost_m9 = fields.Monetary(string="Cost Sep", help="Target Cost September", tracking=True)
    cost_m10 = fields.Monetary(string="Cost Oct", help="Target Cost October", tracking=True)
    cost_m11 = fields.Monetary(string="Cost Nov", help="Target Cost November", tracking=True)
    cost_m12 = fields.Monetary(string="Cost Dec", help="Target Cost December", tracking=True)
    cost_total = fields.Monetary(
        string="Total Cost",
        compute="_compute_cost_total",
        store=True,
    )

    # Gross Profit
    profit_total = fields.Monetary(
        string="Gross Profit",
        compute="_compute_profit_total",
        store=True,
    )

    # === COMPUTE === #
    @api.depends("partner_id", "year")
    def _compute_display_name(self):
        for rec in self:
            if rec.partner_id and rec.year:
                rec.display_name = f"{rec.partner_id.name} - {rec.year}"
            else:
                rec.display_name = _("New Budget Target")

    @api.depends(
        "sales_m1",
        "sales_m2",
        "sales_m3",
        "sales_m4",
        "sales_m5",
        "sales_m6",
        "sales_m7",
        "sales_m8",
        "sales_m9",
        "sales_m10",
        "sales_m11",
        "sales_m12",
    )
    def _compute_sales_total(self):
        for rec in self:
            rec.sales_total = sum(rec[f"sales_m{i}"] for i in range(1, 13))

    @api.depends(
        "cost_m1",
        "cost_m2",
        "cost_m3",
        "cost_m4",
        "cost_m5",
        "cost_m6",
        "cost_m7",
        "cost_m8",
        "cost_m9",
        "cost_m10",
        "cost_m11",
        "cost_m12",
    )
    def _compute_cost_total(self):
        for rec in self:
            rec.cost_total = sum(rec[f"cost_m{i}"] for i in range(1, 13))

    @api.depends("sales_total", "cost_total")
    def _compute_profit_total(self):
        for rec in self:
            rec.profit_total = rec.sales_total - rec.cost_total

    @api.model
    def _get_year_selection(self):
        current_year = fields.Date.today().year
        return [(str(y), str(y)) for y in range(current_year - 3, current_year + 6)]

    @api.constrains("year")
    def _check_year(self):
        for rec in self:
            if not rec.year.isdigit() or len(rec.year) != 4:
                raise ValidationError(_("Year must be a valid 4-digit year."))

    # --- Actions ---
    def action_confirm(self):
        self.write({"state": "confirmed"})

    def action_draft(self):
        self.write({"state": "draft"})

    def action_done(self):
        self.write({"state": "done"})

    def action_cancel(self):
        self.write({"state": "cancelled"})
