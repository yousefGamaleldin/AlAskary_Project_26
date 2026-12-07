from odoo import models
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _confirmation_error_message(self):
        # super() first so the other confirm checks still run.
        self.ensure_one()
        error = super()._confirmation_error_message()
        if error:
            return error
        for line in self.order_line:
            course = line.training_course_id
            if not course:
                continue
            if course.seats < line.product_uom_qty:
                return (
                    'No seats left for course "%s". This quotation cannot be confirmed.'
                    % course.name
                )
        return False

    def action_confirm(self):
        # super() is the real confirm. After it, take a seat for each sold course.
        result = super().action_confirm()
        for order in self:
            if order.state != 'sale':
                continue
            for line in order.order_line:
                course = line.training_course_id
                if course:
                    course.seats = course.seats - int(line.product_uom_qty)
        return result
