# -*- coding: utf-8 -*-
from odoo import models, fields


class FleetDailyTrucking(models.Model):
    """
    Daily trip log for trucking operations.
    Each record = one trip leg on a given date.

    Image reference: Image 2 — list view with columns:
    Date, Route, Trip, Driver, Vehicle Number, Equipment, Type, Material,
    Container Sequence, Price, Sales, Cost, Profit,
    Customer, Invoice Remaining, Vendor.

    The top filter section (Date / Route / Order Info) is implemented
    as standard Odoo search filters, not as stored fields.
    """

    _name = 'fleet.daily.trucking'
    _description = 'Fleet Daily Trucking'
    _rec_name = 'display_name'
    _order = 'date desc, trip_number'

    # ── Display name (computed for _rec_name) ─────────────────────────────────
    display_name = fields.Char(
        string='Reference',
        compute='_compute_display_name',
        store=True,
    )

    def _compute_display_name(self):
        for rec in self:
            rec.display_name = f"{rec.date or ''} / {rec.route or ''} / Trip #{rec.trip_number or ''}"

    # ── Trip identity ─────────────────────────────────────────────────────────
    date = fields.Date(
        string='Date',
        required=True,
        default=fields.Date.context_today,
    )
    route_id = fields.Many2one('fleet.trucking.route', string='Route')
        # help='e.g. "DLI - BCS", "MFI - DLI".',
        # tariff/cost can be auto-filled from the routing master.
    trip_number = fields.Integer(
        string='Trip',
        default=1,
        help='Sequential trip number for the day on this route.',
        # IDEA: auto-increment per (route, date) using a sequence.
    )
    order_info = fields.Char(
        string='Order Number',
        help='Incoming order reference or job order number.',
    )

    # ── Vehicle & driver ──────────────────────────────────────────────────────
    driver = fields.Char(
        string='Driver',
        help='Driver name, e.g. "FAUZI".',
        # IDEA: replace with Many2one → res.partner or hr.employee
        # to link driver records and enable payroll / performance tracking.
    )
    vehicle_number = fields.Char(
        string='Vehicle Number',
        help='Vehicle plate number, e.g. "A 9166 TZ".',
        # IDEA: replace with Many2one → fleet.vehicle.
    )
    equipment = fields.Char(
        string='Equipment',
        help='Equipment code, e.g. "C-07".',
    )

    # ── Cargo & container ─────────────────────────────────────────────────────
    truck_type_id = fields.Many2one('fleet.truck.type', string='Truck Type')
    material = fields.Char(
        string='Material',
        help='Cargo type, e.g. "PRODUCT", "RM" (Raw Material).',
        # IDEA: Selection [('product','PRODUCT'),('rm','RM'),('empty','EMPTY')]
    )
    container_sequence = fields.Integer(
        string='Container Sequence',
        help='Container sequence / count for this trip.',
    )

    # ── Financials ────────────────────────────────────────────────────────────
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id,
    )
    price = fields.Monetary(
        string='Price',
        currency_field='currency_id',
        help='Rate quoted/agreed for this trip.',
    )
    sales = fields.Monetary(
        string='Sales',
        currency_field='currency_id',
        help='Actual sales amount invoiced to customer.',
    )
    cost = fields.Monetary(
        string='Cost',
        currency_field='currency_id',
        help='Actual cost paid to vendor/driver.',
    )
    profit = fields.Monetary(
        string='Profit',
        currency_field='currency_id',
        help='Sales subtracted by Cost',
        compute=lambda self: self.sales - self.cost,
        store=True
    )

    # ── Parties ───────────────────────────────────────────────────────────────
    customer_partner_id = fields.Many2one('res.partner', string='Customer Partner')
    invoice_remaining = fields.Monetary(
        string='Invoice Remaining',
        currency_field='currency_id',
        help='Outstanding invoice amount not yet paid by customer.',
        # IDEA: compute from linked account.move records.
    )
    supplier_partner_id = fields.Many2one('res.partner', string='Supplier Partner')

    # ── Notes ─────────────────────────────────────────────────────────────────
    notes = fields.Text(string='Notes')
