# -*- coding: utf-8 -*-
from odoo import models, fields, api
from datetime import timedelta


class LoadingActivityLine(models.Model):
    """
    One trip/container line within a Loading Activity session.

    Image reference: Image 3 — Tab Line columns:
    Destination, Date, Cont Sequence, Driver, Vehicle No,
    New/Old Loading Bridge, Container Parking Start, Container Parking Finish.
    """
    _name = 'fleet.loading.activity.line'
    _description = 'Loading Activity Line'
    _order = 'date, id'

    activity_id = fields.Many2one(
        comodel_name='fleet.loading.activity',
        string='Activity',
        required=True,
        ondelete='cascade',
    )

    # ── Line fields ───────────────────────────────────────────────────────────
    path_id = fields.Many2one(
        'fleet.routing.path',
        string='Routing Path',
        help='Route/destination for this container move.',
    )
    date = fields.Date(
        string='Date',
        default=fields.Date.context_today,
    )
    container_sequence = fields.Integer(
        string='Container Sequence',
        help='Container sequence number.',
    )
    driver = fields.Char(
        string='Driver',
        # IDEA: Many2one → hr.employee or res.partner
    )
    vehicle_number = fields.Char(
        string='Vehicle Number',
        help='Vehicle license plate.',
        # IDEA: Many2one → fleet.vehicle
    )
    loading_bridge = fields.Selection(
        selection=[
            ('new', 'New'),
            ('old', 'Old'),
        ],
        string='New / Old Loading Bridge',
        help='Whether a new or old loading bridge was used.',
    )
    container_parking_start = fields.Datetime(
        string='Container Parking Start',
        help='Date-time the container entered the parking area.',
    )
    container_parking_finish = fields.Datetime(
        string='Container Parking Finish',
        help='Date-time the container left the parking area.',
    )
    container_parking_duration = fields.Integer(
        'Container Parking Duration',
        compute='_compute_container_parking_duration',
        inverse='_inverse_container_parking_duration',
        help='compute parking duration = finish - start for billing purposes.',
    )

    @api.depends('container_parking_start', 'container_parking_finish')
    def _compute_container_parking_duration(self):
        for record in self:
            if record.container_parking_start and record.container_parking_finish:
                # Subtracting dates returns a timedelta object
                delta = record.container_parking_finish - record.container_parking_start
                # Adding 1 ensures that if start and finish are the same day, duration is 1 day
                record.container_parking_duration = delta.days + 1
            else:
                record.container_parking_duration = 0

    def _inverse_container_parking_duration(self):
        for record in self:
            if record.container_parking_start:
                # If duration is set to 0 or negative, finish_date matches start_date
                days_to_add = max(0, record.container_parking_duration - 1)
                record.container_parking_finish = record.container_parking_start + timedelta(days=days_to_add)