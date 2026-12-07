from odoo import models


class SaleOrder(models.Model):
    # analytic.mixin gives us the Analytic Distribution widget (JSON field).
    _name = 'sale.order'
    _inherit = ['sale.order', 'analytic.mixin']

    def action_update_analytic(self):
        # Copy the header distribution onto existing product lines.
        # New lines already get it from _compute_analytic_distribution.
        for order in self:
            for line in order.order_line:
                if not line.display_type:
                    line.analytic_distribution = order.analytic_distribution
        return True
