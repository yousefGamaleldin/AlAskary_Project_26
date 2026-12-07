# AbstractModel has no table the user can open. It only holds methods.
# Odoo looks for this class when the Course Sheet PDF is printed.
from odoo import models


# The name is fixed: report. + module name + . + template id.
# Template id is report_course, module is training_center.
# One character off and Odoo ignores this class and prints the template with no total.
class ReportCourse(models.AbstractModel):
    _name = 'report.training_center.report_course'
    _description = 'Course Sheet'

    # docids is the list of course ids the user chose in the Print menu.
    # data is extra values a wizard can pass. This report does not use it.
    def _get_report_values(self, docids, data=None):
        # browse builds the recordset from those ids. search is not needed:
        # the Print menu already chose the rows.
        courses = self.env['training.course'].browse(docids)
        # mapped('price') reads price on every course and returns the numbers.
        # sum adds them. The template receives the result as total_price.
        total_price = sum(courses.mapped('price'))
        # Every key in this dict becomes a variable inside the QWeb template.
        return {
            'doc_ids': docids,
            'doc_model': 'training.course',
            'docs': courses,
            'total_price': total_price,
        }
