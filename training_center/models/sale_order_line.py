from odoo import models, fields, api


# No _name. This opens Odoo's sale.order.line and adds a column
# to its table.
class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    # Only confirmed courses that still have a free seat.
    training_course_id = fields.Many2one(
        'training.course',
        string='Course',
        domain=[('state', '=', 'confirmed'), ('seats', '>', 0)],
    )

    # Follows the course. The salesperson cannot type it.
    instructor_id = fields.Many2one(
        related='training_course_id.instructor_id',
        string='Instructor',
        readonly=True,
    )

    # Runs on the screen when the course is picked.
    # It does not run when a record is created from code.
    @api.onchange('training_course_id')
    def _onchange_training_course_id(self):
        if self.training_course_id:
            self.product_id = self.training_course_id.product_id
            self.price_unit = self.training_course_id.price
            self.name = self.training_course_id.name

    # The other direction: pick the product, fill the course.
    @api.onchange('product_id')
    def _onchange_product_id_set_course(self):
        if not self.product_id:
            self.training_course_id = False
            return
        course = self.env['training.course'].search([
            ('product_id', '=', self.product_id.id),
        ], limit=1)
        self.training_course_id = course
        if course:
            self.price_unit = course.price

    # Picking the product writes the product price after the course onchange.
    # super() does that. Then the course price is put back.
    def _reset_price_unit(self):
        super()._reset_price_unit()
        if self.training_course_id:
            self.price_unit = self.training_course_id.price

    # super() builds the invoice line. One extra key copies the course.
    def _prepare_invoice_line(self, **kwargs):
        vals = super()._prepare_invoice_line(**kwargs)
        vals['training_course_id'] = self.training_course_id.id
        return vals
