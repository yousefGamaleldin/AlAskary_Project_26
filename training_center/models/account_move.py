from odoo import models, fields


# The invoice line is account.move.line, not the sale order line.
# The value copied in _prepare_invoice_line has to land on a real column.
class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    training_course_id = fields.Many2one(
        'training.course',
        string='Course',
    )
