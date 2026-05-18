import logging

from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.tools import split_every

_logger = logging.getLogger(__name__)


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    rfq_source_order_ids = fields.Many2many(
        comodel_name="purchase.order",
        relation="purchase_order_rfq_source_rel",
        column1="purchase_order_id",
        column2="rfq_source_id",
        string="Source RFQs",
        help="RFQs that were used as source documents for this Purchase Order.",
    )
    rfq_source_order_count = fields.Integer(
        string="Source RFQ Count",
        compute="_compute_rfq_source_order_count",
    )
    generated_purchase_order_ids = fields.Many2many(
        comodel_name="purchase.order",
        relation="purchase_order_rfq_source_rel",
        column1="rfq_source_id",
        column2="purchase_order_id",
        string="Generated Purchase Orders",
        help="Purchase Orders generated from this RFQ.",
    )
    generated_purchase_order_count = fields.Integer(
        string="Generated Purchase Order Count",
        compute="_compute_generated_purchase_order_count",
    )
    po_source_order_ids = fields.Many2many(
        comodel_name="purchase.order",
        relation="purchase_order_po_source_rel",
        column1="purchase_order_id",
        column2="po_source_id",
        string="Source POs",
        help="Purchase Orders that were used as source documents for this RFQ.",
    )
    po_source_order_count = fields.Integer(
        string="Source PO Count",
        compute="_compute_po_source_order_count",
    )
    generated_rfq_ids = fields.Many2many(
        comodel_name="purchase.order",
        relation="purchase_order_po_source_rel",
        column1="po_source_id",
        column2="purchase_order_id",
        string="Generated RFQs",
        help="RFQs generated from this Purchase Order.",
    )
    generated_rfq_count = fields.Integer(
        string="Generated RFQ Count",
        compute="_compute_generated_rfq_count",
    )
    is_isolate = fields.Boolean(
        string="Isolate RFQ",
        default=True,
        help="When enabled, confirming an RFQ creates a separate Purchase Order and keeps the RFQ unchanged.",
    )
    validity_date = fields.Date(
        string="Validity Date",
        help="Last date this RFQ can be used to generate Purchase Orders.",
    )

    @api.depends("rfq_source_order_ids")
    def _compute_rfq_source_order_count(self):
        for order in self:
            order.rfq_source_order_count = len(order.rfq_source_order_ids)

    @api.depends("generated_purchase_order_ids")
    def _compute_generated_purchase_order_count(self):
        for order in self:
            order.generated_purchase_order_count = len(order.generated_purchase_order_ids)

    @api.depends("po_source_order_ids")
    def _compute_po_source_order_count(self):
        for order in self:
            order.po_source_order_count = len(order.po_source_order_ids)

    @api.depends("generated_rfq_ids")
    def _compute_generated_rfq_count(self):
        for order in self:
            order.generated_rfq_count = len(order.generated_rfq_ids)

    @api.model_create_multi
    def create(self, vals_list):
        """Use separate sequences for RFQs and Purchase Orders."""
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                seq_date = (
                    fields.Datetime.context_timestamp(self, fields.Datetime.to_datetime(vals["date_order"]))
                    if "date_order" in vals
                    else None
                )
                sequence_code = "purchase.order" if vals.get("is_isolate") is False else "purchase.rfq"
                vals["name"] = self.env["ir.sequence"].with_company(vals.get("company_id")).next_by_code(
                    sequence_code, sequence_date=seq_date
                ) or "/"
        return super().create(vals_list)

    def action_view_source_rfqs(self):
        self.ensure_one()
        return self._get_related_purchase_order_action(
            name=_("Source RFQs"),
            orders=self.rfq_source_order_ids,
            action_xml_id="purchase.purchase_rfq",
        )

    def action_view_generated_purchase_orders(self):
        self.ensure_one()
        return self._get_related_purchase_order_action(
            name=_("Generated Purchase Orders"),
            orders=self.generated_purchase_order_ids,
            action_xml_id="purchase.purchase_form_action",
        )

    def action_view_source_pos(self):
        self.ensure_one()
        return self._get_related_purchase_order_action(
            name=_("Source POs"),
            orders=self.po_source_order_ids,
            action_xml_id="purchase.purchase_form_action",
        )

    def action_view_generated_rfqs(self):
        self.ensure_one()
        return self._get_related_purchase_order_action(
            name=_("Generated RFQs"),
            orders=self.generated_rfq_ids,
            action_xml_id="purchase.purchase_rfq",
        )

    def _get_related_purchase_order_action(self, name, orders, action_xml_id):
        action = self.env["ir.actions.actions"]._for_xml_id(action_xml_id)
        action["name"] = name

        if len(orders) > 1:
            action["domain"] = [("id", "in", orders.ids)]
        elif len(orders) == 1:
            form_view = [(self.env.ref("purchase.purchase_order_form").id, "form")]
            if "views" in action:
                action["views"] = form_view + [(view_id, view_type) for view_id, view_type in action["views"] if view_type != "form"]
            else:
                action["views"] = form_view
            action["res_id"] = orders.id
        else:
            return {"type": "ir.actions.act_window_close"}

        action["context"] = {"create": False}
        return action

    def action_create_po_from_rfq_sources(self):
        """Create PO directly for one RFQ, or open wizard for multiple RFQ sources."""
        orders = self.browse(self.env.context.get("active_ids", []))
        if not orders:
            raise UserError(_("Please select at least 1 RFQ as source document."))
        if len(orders) == 1:
            return orders.button_confirm()
        return {
            "name": _("Create Purchase Order from RFQ Sources"),
            "type": "ir.actions.act_window",
            "res_model": "purchase.order.rfq.source.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "active_ids": orders.ids,
                "active_model": "purchase.order",
            },
        }

    def action_create_rfq_from_po_sources(self):
        """Create RFQ directly for one PO, or open wizard for multiple PO sources."""
        orders = self.browse(self.env.context.get("active_ids", []))
        if not orders:
            raise UserError(_("Please select at least 1 Purchase Order as source document."))
        if len(orders) == 1:
            new_rfq = orders._create_rfq_from_po_sources()
            return self._get_related_purchase_order_action(
                name=_("RFQ"),
                orders=new_rfq,
                action_xml_id="purchase.purchase_rfq",
            )
        return {
            "name": _("Create RFQ from PO Sources"),
            "type": "ir.actions.act_window",
            "res_model": "purchase.order.po.source.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "active_ids": orders.ids,
                "active_model": "purchase.order",
            },
        }

    def button_confirm(self):
        """Create new PO(s) when confirming isolated RFQ(s)."""
        non_isolated_orders = self.filtered(lambda order: not order.is_isolate)
        isolated_rfqs = self - non_isolated_orders

        result = True
        if non_isolated_orders:
            result = super(PurchaseOrder, non_isolated_orders).button_confirm()

        generated_orders = self.env["purchase.order"]
        for rfq in isolated_rfqs:
            generated_order = rfq._create_purchase_order_from_rfq_sources(cancel_expired=True)
            if generated_order:
                generated_orders |= generated_order

        if generated_orders:
            generated_result = generated_orders.button_confirm()
            if isinstance(generated_result, dict):
                result = generated_result

        if len(generated_orders) == 1:
            return self._get_related_purchase_order_action(
                name=_("Purchase Order"),
                orders=generated_orders,
                action_xml_id="purchase.purchase_form_action",
            )
        return result

    def _create_purchase_order_from_rfq_sources(self, cancel_expired=False):
        """Create one Purchase Order from one or multiple RFQ source(s)."""
        self._validate_rfq_sources(cancel_expired=cancel_expired)
        sources = self.filtered(lambda order: order.state in ("draft", "sent"))
        if not sources:
            return self.env["purchase.order"]
        return sources._copy_to_purchase_order_from_sources()

    def _validate_rfq_sources(self, require_multiple=False, cancel_expired=False):
        if require_multiple and len(self) < 2:
            raise UserError(_("Please select at least 2 RFQs as source documents."))

        invalid_state_orders = self.filtered(lambda order: order.state not in ("draft", "sent"))
        if invalid_state_orders:
            raise UserError(_(
                "The following orders are not in RFQ state and cannot be used as sources:\n%s",
                ", ".join(invalid_state_orders.mapped("name")),
            ))

        vendors = self.mapped("partner_id")
        if len(vendors) > 1:
            raise UserError(_(
                "All selected RFQ Sources must belong to the same vendor.\nFound vendors: %s",
                ", ".join(vendors.mapped("name")),
            ))

        today = fields.Date.today()
        expired_orders = self.filtered(lambda order: order.validity_date and order.validity_date < today)
        if expired_orders and cancel_expired:
            expired_orders.button_cancel()
            for order in expired_orders:
                order.message_post(body=_("RFQ cancelled: validity date expired."))
        elif expired_orders:
            raise UserError(_(
                "The following RFQ Sources have expired and cannot be used:\n%s",
                ", ".join(expired_orders.mapped(lambda order: f"{order.name} (expired: {order.validity_date})")),
            ))

        active_sources = self - expired_orders
        for source in active_sources:
            error_msg = source._confirmation_error_message()
            if error_msg:
                raise UserError(error_msg)
        active_sources.order_line._validate_analytic_distribution()

    def _copy_to_purchase_order_from_sources(self):
        sources = self
        base_order = sources[0]
        if len(sources) == 1:
            new_order = base_order.copy({
                "state": "draft",
                "name": "New",
                "origin": base_order.name,
                "date_approve": False,
                "is_isolate": False,
                "validity_date": False,
                "rfq_source_order_ids": [fields.Command.set(base_order.ids)],
                "po_source_order_ids": False,
                "generated_rfq_ids": False,
                "generated_purchase_order_ids": False,
            })
        else:
            new_order = self.env["purchase.order"].create(sources._prepare_purchase_order_from_sources_vals())
            new_order.rfq_source_order_ids = [fields.Command.set(sources.ids)]

        new_order.message_post(body=_(
            "This Purchase Order was created from the following RFQ Sources: %s",
            ", ".join(sources.mapped("name")),
        ))
        for source in sources:
            source.message_post(body=_(
                "Purchase Order %s was created from this RFQ Source.",
                new_order.name,
            ))
        return new_order

    def _prepare_purchase_order_from_sources_vals(self):
        sources = self
        base_order = sources[0]
        return {
            "partner_id": base_order.partner_id.id,
            "partner_ref": base_order.partner_ref,
            "currency_id": base_order.currency_id.id,
            "payment_term_id": base_order.payment_term_id.id,
            "fiscal_position_id": base_order.fiscal_position_id.id,
            "dest_address_id": base_order.dest_address_id.id,
            "company_id": base_order.company_id.id,
            "user_id": base_order.user_id.id,
            "is_isolate": False,
            "note": sources._combine_rfq_source_notes(),
            "origin": ", ".join(sources.mapped("name")),
            "order_line": sources._prepare_purchase_order_lines_from_sources(),
        }

    def _prepare_purchase_order_lines_from_sources(self):
        order_line_vals = []
        sequence = 10
        for source in self:
            order_line_vals.append(fields.Command.create({
                "display_type": "line_section",
                "name": _("Source: %s", source.name),
                "sequence": sequence,
                "product_qty": 0.0,
                "price_unit": 0.0,
                "product_uom_id": False,
                "date_planned": False,
            }))
            sequence += 1
            for line in source.order_line:
                order_line_vals.append(fields.Command.create(line._prepare_source_purchase_order_line_vals(sequence)))
                sequence += 1
        return order_line_vals

    def _combine_rfq_source_notes(self):
        return "\n".join(self.filtered("note").mapped("note")) or False

    def _create_rfq_from_po_sources(self):
        """Create one RFQ from one or multiple PO source(s)."""
        self._validate_po_sources()
        sources = self.filtered(lambda order: order.state == "purchase")
        if not sources:
            return self.env["purchase.order"]
        return sources._copy_to_rfq_from_sources()

    def _validate_po_sources(self, require_multiple=False):
        if require_multiple and len(self) < 2:
            raise UserError(_("Please select at least 2 Purchase Orders as source documents."))

        invalid_state_orders = self.filtered(lambda order: order.state != "purchase")
        if invalid_state_orders:
            raise UserError(_(
                "The following orders are not in Purchase Order state and cannot be used as sources:\n%s",
                ", ".join(invalid_state_orders.mapped("name")),
            ))

        vendors = self.mapped("partner_id")
        if len(vendors) > 1:
            raise UserError(_(
                "All selected PO Sources must belong to the same vendor.\nFound vendors: %s",
                ", ".join(vendors.mapped("name")),
            ))

        for source in self:
            error_msg = source._confirmation_error_message()
            if error_msg:
                raise UserError(error_msg)
        self.order_line._validate_analytic_distribution()

    def _copy_to_rfq_from_sources(self):
        sources = self
        base_order = sources[0]
        if len(sources) == 1:
            new_rfq = base_order.copy({
                "state": "draft",
                "name": "New",
                "origin": base_order.name,
                "date_approve": False,
                "is_isolate": True,
                "validity_date": False,
                "po_source_order_ids": [fields.Command.set(base_order.ids)],
                "rfq_source_order_ids": False,
                "generated_purchase_order_ids": False,
                "generated_rfq_ids": False,
            })
        else:
            new_rfq = self.env["purchase.order"].create(sources._prepare_rfq_from_sources_vals())
            new_rfq.po_source_order_ids = [fields.Command.set(sources.ids)]

        new_rfq.message_post(body=_(
            "This RFQ was created from the following PO Sources: %s",
            ", ".join(sources.mapped("name")),
        ))
        for source in sources:
            source.message_post(body=_(
                "RFQ %s was created from this PO Source.",
                new_rfq.name,
            ))
        return new_rfq

    def _prepare_rfq_from_sources_vals(self):
        sources = self
        base_order = sources[0]
        return {
            "partner_id": base_order.partner_id.id,
            "partner_ref": base_order.partner_ref,
            "currency_id": base_order.currency_id.id,
            "payment_term_id": base_order.payment_term_id.id,
            "fiscal_position_id": base_order.fiscal_position_id.id,
            "dest_address_id": base_order.dest_address_id.id,
            "company_id": base_order.company_id.id,
            "user_id": base_order.user_id.id,
            "is_isolate": True,
            "note": sources._combine_po_source_notes(),
            "origin": ", ".join(sources.mapped("name")),
            "order_line": sources._prepare_rfq_lines_from_sources(),
        }

    def _prepare_rfq_lines_from_sources(self):
        order_line_vals = []
        sequence = 10
        for source in self:
            order_line_vals.append(fields.Command.create({
                "display_type": "line_section",
                "name": _("Source: %s", source.name),
                "sequence": sequence,
                "product_qty": 0.0,
                "price_unit": 0.0,
                "product_uom_id": False,
                "date_planned": False,
            }))
            sequence += 1
            for line in source.order_line:
                order_line_vals.append(fields.Command.create(line._prepare_source_rfq_line_vals(sequence)))
                sequence += 1
        return order_line_vals

    def _combine_po_source_notes(self):
        return "\n".join(self.filtered("note").mapped("note")) or False

    def action_close_expired(self):
        expired_orders = self.filtered(
            lambda order: order.state in ("draft", "sent") and order.validity_date and order.validity_date < fields.Date.today()
        )
        if not expired_orders:
            raise UserError(_("No expired RFQs found in the selection."))

        expired_orders.button_cancel()
        for order in expired_orders:
            order.message_post(body=_("RFQ closed: validity date expired."))
        return True

    @api.model
    def _cron_close_expired_rfqs(self):
        today = fields.Date.today()
        expired_orders = self.search([
            ("state", "in", ("draft", "sent")),
            ("validity_date", "!=", False),
            ("validity_date", "<", today),
        ])
        if not expired_orders:
            _logger.info("Cron close expired RFQs: no expired RFQs found.")
            return

        _logger.info("Cron close expired RFQs: found %d expired RFQ(s) to close.", len(expired_orders))
        cron = self.env["ir.cron"]
        closed_count = 0

        if self.env.get("ir_cron"):
            cron._commit_progress(remaining=len(expired_orders))

        for batch in split_every(50, expired_orders.ids, self.browse):
            batch.button_cancel()
            for order in batch:
                order.message_post(body=_("RFQ auto-closed by system: validity date expired."))
            closed_count += len(batch)
            if self.env.get("ir_cron"):
                remaining_time = cron._commit_progress(len(batch), remaining=max(len(expired_orders) - closed_count, 0))
                if not remaining_time:
                    break

        _logger.info("Cron close expired RFQs: successfully closed %d RFQ(s).", closed_count)
