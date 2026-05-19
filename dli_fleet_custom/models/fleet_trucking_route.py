# -*- coding: utf-8 -*-
from odoo import models, fields


class FleetTruckingRoute(models.Model):
    """
    Master data for trucking routes.
    Each record defines one valid lane with its tariff and associated vendor.

    Image reference: Image 1 — top form section
        - Destination,
        - Type, Cust,
        - Vendor Trucking,
        - Cost,
        - Tariff
    """

    _name = 'fleet.trucking.route'
    _description = 'Fleet Trucking Route'
    _rec_name = 'path_id'
    _order = 'path_id'

    # ── Core fields ───────────────────────────────────────────────────────────
    path_id = fields.Many2one('fleet.routing.path', string='Routing Path')
        # help='Route label, e.g. "MFI - DLI" or "DLI - MFI".',
    truck_type_id = fields.Many2one('fleet.truck.type', string='Truck Type')
        # help='Equipment type, e.g. "40 FEET", "20 FEET".',
        # # e.g. [('20ft','20 FEET'),('40ft','40 FEET'),('flatrack','FLATRACK')]
    customer_partner_id = fields.Many2one('res.partner', string='Customer Partner')
        # help='Customer code or short name associated with this route.',
        # # Many2one → res.partner (type=customer)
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
    supplier_partner_id = fields.Many2one('res.partner', string='Supplier Partner')
        # help='Name of the trucking vendor, e.g. "TAS SAMUDRA LOGISTIK".',
        # # Many2one → res.partner (type=supplier)
    vendor_trucking = fields.Char(
        string='Vendor Trucking',
        help='Name of the trucking vendor, e.g. "TAS SAMUDRA LOGISTIK".',
        # IDEA: replace with Many2one → res.partner (type=supplier)
        # to enable proper vendor management and invoice matching.
    )
    supplier_partner_id = fields.Many2one('res.partner', string='Supplier Partner')
        # help='Name of the trucking vendor, e.g. "TAS SAMUDRA LOGISTIK".',
        # # Many2one → res.partner (type=supplier)
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id,
    )

    # ── Notes ─────────────────────────────────────────────────────────────────
    notes = fields.Text(string='Notes')
