from odoo import models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _get_user_max_discount(self):
        # Look at every limit row whose group the current user belongs to
        # and take the highest one (manager has both salesman + manager).
        max_discount = 0.0
        user_groups = self.env.user.group_ids
        limits = self.env['sale.discount.limit'].sudo().search([])
        for limit in limits:
            if limit.group_id in user_groups and limit.max_discount > max_discount:
                max_discount = limit.max_discount
        return max_discount

    def _confirmation_error_message(self):
        # Hook used by action_confirm. super() first so Task 01 still runs.
        self.ensure_one()
        error = super()._confirmation_error_message()
        if error:
            return error

        max_discount = self._get_user_max_discount()
        for line in self.order_line:
            if line.display_type or not line.discount:
                continue
            if line.discount > max_discount:
                return (
                    'Discount of %.2f%% on line "%s" exceeds your maximum allowed '
                    'discount of %.2f%%.'
                    % (line.discount, line.name or line.product_id.display_name, max_discount)
                )
        return False
