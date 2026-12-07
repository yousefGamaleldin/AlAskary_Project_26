# TransientModel is a real table. Odoo deletes its rows on its own after a while.
from odoo import fields, models


# One class. This is the popup. It holds the question, then prints the PDF.
class CourseReportWizard(models.TransientModel):
    _name = 'training.course.report.wizard'
    _description = 'Course Report Wizard'

    # required=True blocks Print while either date is empty.
    date_from = fields.Date(string='From', required=True)
    date_to = fields.Date(string='To', required=True)
    # A Selection stores one key. Leave it empty to include every status.
    # The keys are the same ones stored on training.course.state.
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('done', 'Done'),
            ('canceled', 'Canceled'),
        ],
        string='Status',
    )

    # The courses this print should contain.
    def _get_courses(self):
        # A wizard form is one record. ensure_one() stops the method if it is not.
        self.ensure_one()
        # The menu opened this popup. Find courses whose start date falls in the range.
        domain = [
            ('start_date', '>=', self.date_from),
            ('start_date', '<=', self.date_to),
        ]
        # An empty Selection is False, so this line is skipped and every status is included.
        if self.state:
            domain.append(('state', '=', self.state))
        return self.env['training.course'].search(domain)

    # The Print button name="action_print" calls this.
    def action_print(self):
        self.ensure_one()
        courses = self._get_courses()
        # env.ref loads the report action by its XML id.
        # report_action builds the PDF. Those courses become docs in the template.
        return self.env.ref(
            'training_center.action_report_course'
        ).report_action(courses)
