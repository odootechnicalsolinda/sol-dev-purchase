# -*- coding: utf-8 -*-
from odoo import models, fields


class FleetTruckingRoute(models.Model):
    """
    Master data for trucking routes (destinations).
    Each record defines one valid lane with its tariff and associated vendor.

    Image reference: Image 1 — top form section (Destination, Type, Cust,
    Vendor Trucking, Cost, Tariff) with a list below showing all routes.
    """
    _name = 'fleet.routing.master'
    _description = 'Routing Master'
    _rec_name = 'destination'
    _order = 'destination'

    # ── Core fields ───────────────────────────────────────────────────────────
    destination = fields.Char(
        string='Destination',
        required=True,
        help='Route label, e.g. "MFI - DLI" or "DLI - MFI".',
    )
    type = fields.Char(
        string='Type',
        help='Equipment type, e.g. "40 FEET", "20 FEET".',
        # IDEA: convert to Selection field once the full list of types is known,
        # e.g. [('20ft','20 FEET'),('40ft','40 FEET'),('flatrack','FLATRACK')]
    )
    truck_type_id = fields.Many2one('fleet.truck.type', string='Truck Type')
    cust = fields.Char(
        string='Customer (Cust)',
        help='Customer code or short name associated with this route.',
        # IDEA: replace with Many2one → res.partner (type=customer)
        # once master customer data is available.
    )
    tariff = fields.Monetary(
        string='Tariff',
        currency_field='currency_id',
        help='Selling tariff charged to the customer for this route.',
    )
    cost = fields.Monetary(
        string='Cost',
        currency_field='currency_id',
        help='Actual cost/vendor rate for this route.',
    )
    vendor_trucking = fields.Char(
        string='Vendor Trucking',
        help='Name of the trucking vendor, e.g. "TAS SAMUDRA LOGISTIK".',
        # IDEA: replace with Many2one → res.partner (type=supplier)
        # to enable proper vendor management and invoice matching.
    )
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id,
    )

    # ── Notes ─────────────────────────────────────────────────────────────────
    notes = fields.Text(string='Notes')
