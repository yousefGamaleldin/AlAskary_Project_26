from odoo import api, models
from odoo.exceptions import ValidationError


class ResPartner(models.Model):
    _inherit = 'res.partner'

    def _is_customer(self):
        # customer_rank is set when the contact is used as a customer.
        # Opening Sales > Customers also puts res_partner_search_mode in the context.
        return bool(self.customer_rank) or self.env.context.get('res_partner_search_mode') == 'customer'

    @api.constrains('phone', 'customer_rank')
    def _check_customer_phone(self):
        # Vendors are skipped. Only customers need a unique phone.
        for partner in self:
            if not partner._is_customer():
                continue

            phone = (partner.phone or '').strip()
            if not phone:
                raise ValidationError(
                    'A phone number is required for customer "%s".' % partner.display_name
                )

            # active_test=False so an archived customer still blocks the same number.
            duplicate = self.with_context(active_test=False).search([
                ('id', '!=', partner.id),
                ('customer_rank', '>', 0),
                ('phone', '=', partner.phone),
            ], limit=1)
            if duplicate:
                raise ValidationError(
                    'The phone number %s is already used by customer "%s".'
                    % (partner.phone, duplicate.display_name)
                )
