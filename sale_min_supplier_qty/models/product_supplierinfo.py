from odoo import fields, models


class ProductSupplierinfo(models.Model):
    _inherit = 'product.supplierinfo'

    # Separate from Odoo's min_qty (used on purchase orders).
    # This one is what we check when confirming a sales order.
    minimum_quantity = fields.Float(
        string='Minimum Quantity',
        digits='Product Unit',
    )
