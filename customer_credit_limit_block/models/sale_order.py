from odoo import models


CREDIT_LIMIT_MESSAGE = (
    'Customer credit limit exceeded. You cannot proceed with this transaction'
)


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _credit_limit_exceeded(self):
        # Standard Odoo only shows a warning. We actually block confirm.
        self.ensure_one()
        if not self.company_id.account_use_credit_limit:
            return False
        partner = self.partner_id.commercial_partner_id
        if not partner.credit_limit:
            return False
        used = partner.credit + partner.credit_to_invoice + self.amount_total
        return used > partner.credit_limit

    def _confirmation_error_message(self):
        self.ensure_one()
        error = super()._confirmation_error_message()
        if error:
            return error
        if self._credit_limit_exceeded():
            return CREDIT_LIMIT_MESSAGE
        return False
