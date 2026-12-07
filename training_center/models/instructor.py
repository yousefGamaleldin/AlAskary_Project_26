from odoo import models, fields, api


class Instructor(models.Model):
    _name = 'training.instructor'
    _description = 'Instructor'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'

    name = fields.Char(string='Name', required=True)
    gender = fields.Selection(
        [
            ('male', 'Male'),
            ('female', 'Female'),
        ],
        string='Gender',
    )
    active = fields.Boolean(string='Active', default=True)
    hiring_date = fields.Date(string='Hiring Date')
    notes = fields.Text(string='Notes')
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('done', 'Done'),
        ],
        string='Status',
        default='draft',
        tracking=True,
    )

    course_ids = fields.One2many(
        'training.course',
        'instructor_id',
        string='Courses',
    )

    course_count = fields.Integer(string='Courses', compute='_compute_course_count')

    email = fields.Char(string = 'Email')
    default_rate = fields.Float(string='Default Rate')
    max_class_size = fields.Integer(string='Max Class Size')
    confirmed_course_count = fields.Integer(
        string='Confirmed Courses',
        compute='_compute_confirmed_course_count',
    )
    total_revenue = fields.Float(
        string='Total Revenue',
        compute='_compute_total_revenue',
    )

    days_with_us = fields.Integer(string='Days with us', compute='_compute_days_with_us')

    available_for_online = fields.Boolean(string='Is Available For Online?', default=False)

    @api.depends('hiring_date')
    def _compute_days_with_us(self):
        today=fields.Date.context_today(self)
        for instructor in self:
            if instructor.hiring_date:
                instructor.days_with_us = (today - instructor.hiring_date).days
            else:
                instructor.days_with_us = 0

    @api.depends('course_ids')
    def _compute_course_count(self):
        for instructor in self:
            instructor.course_count = len(instructor.course_ids)

    @api.depends('course_ids.state')
    def _compute_confirmed_course_count(self):
        for instructor in self:
            instructor.confirmed_course_count = len(
                instructor.course_ids.filtered(lambda course: course.state == 'confirmed')
            )

    @api.depends('course_ids.price', 'course_ids.seats')
    def _compute_total_revenue(self):
        for instructor in self:
            instructor.total_revenue = sum(instructor.course_ids.mapped('total_revenue'))






    def action_view_courses(self):
        self.ensure_one()
        return self.course_ids._get_records_action(
            name='Courses',
            context={'default_instructor_id': self.id},
        )
