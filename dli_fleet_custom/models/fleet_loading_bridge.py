# -*- coding: utf-8 -*-
from odoo import models, fields


class FleetLoadingBridge(models.Model):
    """
    Master data for loading bridge price rates.
    Allows multiple records (e.g. different bridges or rate periods).

    Image reference: Image 5 — Master Data Loading Bridge with:
    Loading price = Rp400,000 | Unloading price = Rp200,000.

    Design note: Kept as multi-record master (not singleton config) so that
    the user/admin can define different rates per bridge location or period.
    """
    _name = 'fleet.loading.bridge'
    _description = 'Fleet Loading Bridge'
    _rec_name = 'name'
    _order = 'name'

    # ── Identity ──────────────────────────────────────────────────────────────
    name = fields.Char(
        string='Bridge Name / Reference',
        required=True,
        help='Identifier for this loading bridge record, e.g. "Gate 1 - Jan 2026".',
        # IDEA: Could be linked to a physical location model if the company
        # operates multiple port gates or warehouses.
    )

    # ── Pricing ───────────────────────────────────────────────────────────────
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id,
        required=True,
    )
    loading_price = fields.Monetary(
        string='Loading Price',
        currency_field='currency_id',
        help='Fee charged per container for loading activity.',
    )
    unloading_price = fields.Monetary(
        string='Unloading Price',
        currency_field='currency_id',
        help='Fee charged per container for unloading activity.',
    )

    # ── Validity / applicability ───────────────────────────────────────────────
    date_from = fields.Date(
        string='Valid From',
        help='Start date from which this rate is effective.',
        # IDEA: Add a constraint so date_from < date_to.
    )
    date_to = fields.Date(
        string='Valid To',
        help='End date until which this rate is effective.',
    )
    active = fields.Boolean(
        string='Active',
        default=True,
        help='Uncheck to archive this rate without deleting it.',
    )

    # ── Notes ─────────────────────────────────────────────────────────────────
    notes = fields.Text(string='Notes')
