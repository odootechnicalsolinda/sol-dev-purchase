# -*- coding: utf-8 -*-
from odoo import models, fields, api


class FleetTruckChassis(models.Model):
    """
    Master record for chassis/container rental tracking.
    Stores chassis details, rental period, and rate information.

    Image reference: Image 4 — fields:
    Chasis, Container No, Customer, Star Date, Finish Date,
    Status, Quantity Days, Daily Rate, Unit Price.
    """
    _name = 'fleet.truck.chassis'
    _description = 'Fleet Truck Chassis'
    _rec_name = 'chassis'
    _order = 'chassis'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # ── Identification ────────────────────────────────────────────────────────
    chassis = fields.Char(
        string='Chassis',
        required=True,
        help='Chassis identifier/plate number.',
        # IDEA: Make unique=True once data is clean.
    )
    container_number = fields.Char(
        string='Container Number',
        help='Container number linked to this chassis.',
        # IDEA: Many2one → a dedicated Container model if container
        tracking=True,
    )
    partner_id = fields.Many2one('res.partner', string='Customer',
        help='Customer who is renting or using this chassis.',
    )

    # ── Rental period ─────────────────────────────────────────────────────────
    start_date = fields.Date(
        string='Start Date',
        help='Date the chassis rental/usage started.',
    )
    finish_date = fields.Date(
        string='Finish Date',
        help='Date the chassis rental/usage finished or is expected to finish.',
    )

    # ── Status ────────────────────────────────────────────────────────────────
    status = fields.Char(
        string='Status',
        help='Free-text status',
    )
    state = fields.Selection([
            ('active', 'Active'),
            ('returned', 'Returned'),
            ('on_hold', 'On Hold'),
            ('broken', 'Broken'),
            ('lost', 'Lost')
        ], string='state',
        default='active',
        tracking=True)

    # ── Rate & billing ────────────────────────────────────────────────────────
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id,
    )
    quantity_days = fields.Integer(
        string='Quantity Days',
        help='Number of rental days.',
        compute='_compute_quantity_days',
        store=True,
    )
    daily_rate = fields.Monetary(
        string='Daily Rate',
        help='Rate charged per day for this chassis.',
        currency_field='currency_id',
    )
    unit_price = fields.Monetary(
        string='Unit Price',
        help='Total price for the rental period.',
        currency_field='currency_id',
        compute='_compute_unit_price',
        store=True,
    )

    # ── Notes ─────────────────────────────────────────────────────────────────
    notes = fields.Text(string='Notes')

    _sql_constraints = [
        ("chassis_unique", "unique(chassis)", "Chassis already exists!"),
    ]

    @api.depends('start_date', 'finish_date')
    def _compute_quantity_days(self):
        for rec in self:
            if rec.start_date and rec.finish_date:
                rec.quantity_days = (rec.finish_date - rec.start_date).days + 1
            else:
                rec.quantity_days = 0

    @api.depends('quantity_days', 'daily_rate')
    def _compute_unit_price(self):
        for rec in self:
            rec.unit_price = rec.quantity_days * rec.daily_rate
