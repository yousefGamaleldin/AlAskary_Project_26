from odoo import models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _get_minimum_supplier_qty(self, line):
        # Take the highest Minimum Quantity among the product's vendors.
        quantities = []
        for seller in line.product_id.seller_ids:
            if seller.minimum_quantity:
                quantities.append(seller.minimum_quantity)
        if not quantities:
            return 0.0
        return max(quantities)

    def _confirmation_error_message(self):
        self.ensure_one()
        error = super()._confirmation_error_message()
        if error:
            return error

        for line in self.order_line:
            if line.display_type or not line.product_id:
                continue
            min_qty = self._get_minimum_supplier_qty(line)
            if min_qty and line.product_uom_qty < min_qty:
                return (
                    "Cannot confirm this order. The requested quantity is below "
                    "the supplier's minimum purchase quantity of %s units."
                    % min_qty
                )
        return False
