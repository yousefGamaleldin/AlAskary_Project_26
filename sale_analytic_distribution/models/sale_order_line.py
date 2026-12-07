from odoo import api, models


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    @api.depends('order_id.partner_id', 'product_id', 'order_id.analytic_distribution')
    def _compute_analytic_distribution(self):
        # Odoo already computes a default. If the SO has a header value, use that.
        super()._compute_analytic_distribution()
        for line in self:
            if line.display_type:
                continue
            if line.order_id.analytic_distribution:
                line.analytic_distribution = line.order_id.analytic_distribution
