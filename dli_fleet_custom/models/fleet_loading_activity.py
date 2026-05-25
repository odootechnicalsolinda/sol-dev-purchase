# -*- coding: utf-8 -*-
from odoo import models, fields


class FleetLoadingActivity(models.Model):
    """
    Header record for a loading/unloading activity session.
    Contains one or more line items (destinations/trips) per session.

    Image reference: Image 3 — form header (Loading Activity, Type, Customer,
    Status, Month) with a Tab Line table below (Destination, Date, Cont Sequence,
    Driver, Vehicle No, New/Old Loading Bridge, Container Parking Start/Finish).
    """
    _name = 'fleet.loading.activity'
    _description = 'Loading Activity'
    _rec_name = 'name'
    _order = 'month desc, name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # ── Header ────────────────────────────────────────────────────────────────
    name = fields.Char(
        string='Loading Activity',
        required=True,
        copy=False,
        default='New',
        help='Reference number for this activity session.',
        # IDEA: auto-generate using ir.sequence, e.g. "LA/2026/05/001"
    )
    loading_activity_type = fields.Selection(
        selection=[
            ('loading', 'Loading'),
            ('unloading', 'Unloading'),
            ('loading_unloading', 'Loading / Unloading'),
        ],
        string='Loading Activity',
        default='loading_unloading',
        required=True,
    )
    truck_type_id = fields.Many2one(
        'fleet.truck.type',
        string='Truck Type',
        help='Container/equipment type for this activity.',
    )
    partner_id = fields.Many2one(
        'res.partner',
        string='Customer',
        help='Customer name or code.',
    )
    month = fields.Char(
        string='Month',
        help='Operating month, e.g. "May 2026".',
        # IDEA: replace with fields.Date and group_by month in list view,
        # or use a Many2one to a period/month master.
    )

    # ── State / lifecycle ─────────────────────────────────────────────────────
    state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('in_progress', 'In Progress'),
            ('done', 'Done'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        required=True,
        tracking=True,
        help=(
            'Draft       — record created, not yet validated.\n'
            'Confirmed   — activity approved and scheduled.\n'
            'In Progress — loading/unloading physically ongoing.\n'
            'Done        — completed and ready for billing.\n'
            'Cancelled   — void, no further action.'
        ),
    )

    # ── Tab Line (one2many) ───────────────────────────────────────────────────
    line_ids = fields.One2many(
        comodel_name='fleet.loading.activity.line',
        inverse_name='activity_id',
        string='Activity Lines',
    )

    # ── Notes ─────────────────────────────────────────────────────────────────
    notes = fields.Text(string='Notes')

    def action_confirm_activity(self):
        self.write({'state': 'confirmed'})

    def action_reset_activity(self):
        self.write({'state': 'draft'})

    def action_set_progress(self):
        self.write({'state': 'in_progress'})

    def action_set_done(self):
        self.write({'state': 'done'})

    def action_cancel_activity(self):
        self.write({'state': 'cancelled'})