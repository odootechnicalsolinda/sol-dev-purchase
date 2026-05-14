import logging

from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.tools import split_every

_logger = logging.getLogger(__name__)


class SaleOrder(models.Model):
    _inherit = "sale.order"

    # === Quotation Source Fields === #
    quotation_source_order_ids = fields.Many2many(
        comodel_name="sale.order",
        relation="sale_order_quotation_source_rel",
        column1="sale_order_id",
        column2="quotation_source_id",
        string="Source Quotations",
        help="Quotations that were used as source documents for this Sales Order.",
    )
    quotation_source_order_count = fields.Integer(
        string="Source Quotation Count",
        compute="_compute_quotation_source_order_count",
    )
    generated_sale_order_ids = fields.Many2many(
        comodel_name="sale.order",
        relation="sale_order_quotation_source_rel",
        column1="quotation_source_id",
        column2="sale_order_id",
        string="Generated Sales Orders",
        help="Sales Orders generated from this Quotation.",
    )
    generated_sale_order_count = fields.Integer(
        string="Generated Sales Order Count",
        compute="_compute_generated_sale_order_count",
    )
    is_isolate = fields.Boolean(
        string="Isolate Quotation",
        default=True,
        help="When enabled, confirming a Quotation creates a separate Sales Order and keeps the Quotation unchanged.",
    )

    @api.depends("quotation_source_order_ids")
    def _compute_quotation_source_order_count(self):
        for order in self:
            order.quotation_source_order_count = len(order.quotation_source_order_ids)

    @api.depends("generated_sale_order_ids")
    def _compute_generated_sale_order_count(self):
        for order in self:
            order.generated_sale_order_count = len(order.generated_sale_order_ids)

    # === Sequence Isolation === #

    @api.model_create_multi
    def create(self, vals_list):
        """Use separate sequences for Quotations and Sales Orders."""
        for vals in vals_list:
            if vals.get("name", _("New")) == _("New"):
                seq_date = (
                    fields.Datetime.context_timestamp(self, fields.Datetime.to_datetime(vals["date_order"]))
                    if "date_order" in vals
                    else None
                )
                sequence_code = "sale.order" if vals.get("is_isolate") is False else "sale.quotation"
                vals["name"] = self.env["ir.sequence"].with_company(vals.get("company_id")).next_by_code(
                    sequence_code, sequence_date=seq_date
                ) or _("New")
        return super().create(vals_list)

    # === Quotation Source Actions === #

    def action_view_source_quotations(self):
        """Open the source quotations used to create this SO."""
        self.ensure_one()
        return self._get_related_sale_order_action(
            name=_("Source Quotations"),
            orders=self.quotation_source_order_ids,
            action_xml_id="sale.action_quotations_with_onboarding",
        )

    def action_view_generated_sales_orders(self):
        """Open the Sales Orders generated from this Quotation."""
        self.ensure_one()
        return self._get_related_sale_order_action(
            name=_("Generated Sales Orders"),
            orders=self.generated_sale_order_ids,
            action_xml_id="sale.action_orders",
        )

    def _get_related_sale_order_action(self, name, orders, action_xml_id):
        """Return a sale.order action following the same pattern as action_view_invoice."""
        action = self.env["ir.actions.actions"]._for_xml_id(action_xml_id)
        action["name"] = name

        if len(orders) > 1:
            action["domain"] = [("id", "in", orders.ids)]
        elif len(orders) == 1:
            form_view = [(self.env.ref("sale.view_order_form").id, "form")]
            if "views" in action:
                action["views"] = form_view + [
                    (view_id, view_type) for view_id, view_type in action["views"] if view_type != "form"
                ]
            else:
                action["views"] = form_view
            action["res_id"] = orders.id
        else:
            return {"type": "ir.actions.act_window_close"}

        action["context"] = {"create": False}
        return action

    def action_create_so_from_quotation_sources(self):
        """Create SO directly for one quotation, or open wizard for multiple sources."""
        orders = self.browse(self.env.context.get("active_ids", []))
        if not orders:
            raise UserError(_("Please select at least 1 Quotation as source document."))
        if len(orders) == 1:
            return orders.action_confirm()
        return {
            "name": _("Create Sales Order from Quotation Sources"),
            "type": "ir.actions.act_window",
            "res_model": "sale.order.quotation.source.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "active_ids": orders.ids,
                "active_model": "sale.order",
            },
        }

    def action_confirm(self):
        """Create new SO(s) when confirming isolated Quotation(s)."""
        non_isolated_orders = self.filtered(lambda order: not order.is_isolate)
        isolated_quotations = self - non_isolated_orders

        result = True
        if non_isolated_orders:
            result = super(SaleOrder, non_isolated_orders).action_confirm()

        generated_orders = self.env["sale.order"]
        if isolated_quotations:
            generated_order = isolated_quotations._create_sale_order_from_quotation_sources(cancel_expired=True)
            if generated_order:
                generated_orders |= generated_order

        for order in generated_orders:
            order.action_confirm()

        if len(generated_orders) == 1:
            return self._get_related_sale_order_action(
                name=_("Sales Order"),
                orders=generated_orders,
                action_xml_id="sale.action_orders",
            )
        return result

    def _create_sale_order_from_quotation_sources(self, cancel_expired=False):
        """Create one Sales Order from one or multiple quotation source(s)."""
        self._validate_quotation_sources(cancel_expired=cancel_expired)
        sources = self.filtered(lambda order: order.state in ("draft", "sent"))
        if not sources:
            return self.env["sale.order"]

        return sources._copy_to_sale_order_from_sources()

    def _validate_quotation_sources(self, require_multiple=False, cancel_expired=False):
        if require_multiple and len(self) < 2:
            raise UserError(_("Please select at least 2 Quotations as source documents."))

        invalid_state_orders = self.filtered(lambda order: order.state not in ("draft", "sent"))
        if invalid_state_orders:
            raise UserError(
                _(
                    "The following orders are not in Quotation state and cannot be used as sources:\n%s",
                    ", ".join(invalid_state_orders.mapped("name")),
                )
            )

        partners = self.mapped("partner_id")
        if len(partners) > 1:
            raise UserError(
                _(
                    "All selected Quotation Sources must belong to the same customer.\nFound customers: %s",
                    ", ".join(partners.mapped("name")),
                )
            )

        today = fields.Date.today()
        expired_orders = self.filtered(lambda order: order.validity_date and order.validity_date < today)
        if expired_orders and cancel_expired:
            expired_orders.with_context(disable_cancel_warning=True)._action_cancel()
            for order in expired_orders:
                order.message_post(body=_("Quotation cancelled: validity date expired."))
        elif expired_orders:
            raise UserError(
                _(
                    "The following Quotation Sources have expired and cannot be used:\n%s",
                    ", ".join(expired_orders.mapped(lambda order: f"{order.name} (expired: {order.validity_date})")),
                )
            )

        active_sources = self - expired_orders
        for source in active_sources:
            error_msg = source._confirmation_error_message()
            if error_msg:
                raise UserError(error_msg)
        active_sources.order_line._validate_analytic_distribution()

    def _copy_to_sale_order_from_sources(self):
        sources = self
        base_order = sources[0]
        if len(sources) == 1:
            new_order = base_order.copy(
                {
                    "state": "draft",
                    "name": _("New"),
                    "origin": base_order.name,
                    "validity_date": False,
                    "is_isolate": False,
                    "quotation_source_order_ids": [fields.Command.set(base_order.ids)],
                }
            )
        else:
            new_order = self.env["sale.order"].create(sources._prepare_sale_order_from_sources_vals())
            new_order.quotation_source_order_ids = [fields.Command.set(sources.ids)]

        new_order.message_post(
            body=_(
                "This Sales Order was created from the following Quotation Sources: %s",
                ", ".join(sources.mapped("name")),
            )
        )
        for source in sources:
            source.message_post(
                body=_(
                    "Sales Order %s was created from this Quotation Source.",
                    new_order.name,
                )
            )
        return new_order

    def _prepare_sale_order_from_sources_vals(self):
        sources = self
        base_order = sources[0]
        return {
            "partner_id": base_order.partner_id.id,
            "partner_invoice_id": base_order.partner_invoice_id.id,
            "partner_shipping_id": base_order.partner_shipping_id.id,
            "pricelist_id": base_order.pricelist_id.id,
            "currency_id": base_order.currency_id.id,
            "payment_term_id": base_order.payment_term_id.id,
            "fiscal_position_id": base_order.fiscal_position_id.id,
            "company_id": base_order.company_id.id,
            "user_id": base_order.user_id.id,
            "team_id": base_order.team_id.id,
            "warehouse_id": base_order.warehouse_id.id if hasattr(base_order, "warehouse_id") else False,
            "is_isolate": False,
            "note": sources._combine_quotation_source_notes(),
            "origin": ", ".join(sources.mapped("name")),
            "order_line": sources._prepare_sale_order_lines_from_sources(),
        }

    def _prepare_sale_order_lines_from_sources(self):
        order_line_vals = []
        sequence = 10
        for source in self:
            order_line_vals.append(
                fields.Command.create(
                    {
                        "display_type": "line_section",
                        "name": _("Source: %s", source.name),
                        "sequence": sequence,
                    }
                )
            )
            sequence += 1
            for line in source.order_line:
                order_line_vals.append(fields.Command.create(line._prepare_source_sale_order_line_vals(sequence)))
                sequence += 1
        return order_line_vals

    def _combine_quotation_source_notes(self):
        return "\n".join(self.filtered("note").mapped("note")) or False

    # === Auto-close Expired Quotations === #

    def action_close_expired(self):
        """Manual button to close (cancel) expired quotations."""
        expired_orders = self.filtered(
            lambda o: o.state in ("draft", "sent") and o.validity_date and o.validity_date < fields.Date.today()
        )
        if not expired_orders:
            raise UserError(_("No expired Quotations found in the selection."))

        expired_orders._action_cancel()
        for order in expired_orders:
            order.message_post(body=_("Quotation closed: validity date expired."))
        return True

    @api.model
    def _cron_close_expired_quotations(self):
        """Cron job to auto-cancel all expired quotations.

        Processes in batches of 50 with commit per batch to handle large volumes
        without timeout or memory issues.
        """
        today = fields.Date.today()
        expired_orders = self.search(
            [
                ("state", "in", ("draft", "sent")),
                ("validity_date", "!=", False),
                ("validity_date", "<", today),
            ]
        )

        if not expired_orders:
            _logger.info("Cron close expired quotations: no expired quotations found.")
            return

        _logger.info(
            "Cron close expired quotations: found %d expired quotation(s) to close.",
            len(expired_orders),
        )

        cron = self.env["ir.cron"]
        closed_count = 0

        cron._commit_progress(remaining=len(expired_orders))

        for batch in split_every(50, expired_orders.ids, self.browse):
            batch._action_cancel()
            for order in batch:
                order.message_post(body=_("Quotation auto-closed by system: validity date expired."))
            closed_count += len(batch)
            cron._commit_progress(len(batch), remaining=max(len(expired_orders) - closed_count, 0))

        _logger.info(
            "Cron close expired quotations: successfully closed %d quotation(s).",
            closed_count,
        )
