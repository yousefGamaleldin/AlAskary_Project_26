from odoo import fields, models


class SaleDiscountLimit(models.Model):
    _name = 'sale.discount.limit'
    _description = 'Sales Discount Limit by Group'
    _rec_name = 'group_id'

    # One row per security group. Salesperson 10%, Manager 100% in data/.
    group_id = fields.Many2one(
        'res.groups',
        string='Group',
        required=True,
        ondelete='cascade',
    )
    max_discount = fields.Float(
        string='Maximum Discount (%)',
        required=True,
        default=10.0,
    )

    _group_uniq = models.Constraint(
        'unique(group_id)',
        'A discount limit already exists for this group.',
    )
