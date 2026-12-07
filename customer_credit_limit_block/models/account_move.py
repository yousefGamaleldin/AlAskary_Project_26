from odoo import models
from odoo.exceptions import UserError

from odoo.addons.customer_credit_limit_block.models.sale_order import CREDIT_LIMIT_MESSAGE


class AccountMove(models.Model):
    _inherit = 'account.move'

    def _credit_limit_exceeded(self):
        self.ensure_one()
        # Customer invoices / credit notes only. Vendor bills are ignored.
        if self.move_type not in ('out_invoice', 'out_refund'):
            return False
        if not self.company_id.account_use_credit_limit:
            return False
        partner = self.partner_id.commercial_partner_id
        if not partner.credit_limit:
            return False
        # This invoice is already inside credit_to_invoice, so take it back out
        # before adding amount_total, otherwise we count it twice.
        already_counted = self._get_partner_credit_warning_exclude_amount()
        used = partner.credit + partner.credit_to_invoice - already_counted + self.amount_total
        return used > partner.credit_limit

    def action_post(self):
        for move in self:
            if move._credit_limit_exceeded():
                raise UserError(CREDIT_LIMIT_MESSAGE)
        return super().action_post()
