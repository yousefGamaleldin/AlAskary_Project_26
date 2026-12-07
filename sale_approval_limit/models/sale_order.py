from odoo import fields, models
from odoo.exceptions import AccessError, UserError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    # selection_add keeps the original states and inserts ours before 'sale'
    # so the status bar still ends with Sales Order.
    state = fields.Selection(
        selection_add=[
            ('waiting_approval', 'Waiting Approval'),
            ('sale',),
        ],
        ondelete={'waiting_approval': 'set default'},
    )

    def _get_approval_limit(self):
        # Stored in ir.config_parameter so you can change it without code.
        value = self.env['ir.config_parameter'].sudo().get_param(
            'sale_approval_limit.amount', '10000'
        )
        return float(value or 10000)

    def _needs_approval(self):
        # Exactly 10000 is allowed. Only amounts above the limit wait.
        return self.amount_total > self._get_approval_limit()

    def action_confirm(self):
        # Manager Approval comes back here with sale_approval_force.
        # In that case skip the waiting step and confirm normally.
        if self.env.context.get('sale_approval_force'):
            return super().action_confirm()

        for order in self:
            if order._needs_approval():
                # Still run the other confirm checks (discount, credit, ...).
                error = order._confirmation_error_message()
                if error:
                    raise UserError(error)
                order.state = 'waiting_approval'
            else:
                super(SaleOrder, order).action_confirm()
        return True

    def action_manager_approve(self):
        # Button is already hidden for non-managers. This is the extra guard.
        if not self.env.user.has_group('sales_team.group_sale_manager'):
            raise AccessError('Only a Sales Administrator can approve this quotation.')

        waiting = self.filtered(lambda o: o.state == 'waiting_approval')
        if not waiting:
            raise UserError('Only quotations waiting for approval can be approved.')

        return waiting.with_context(sale_approval_force=True).action_confirm()
