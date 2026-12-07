from odoo import models, fields, _, api
from odoo.exceptions import UserError, ValidationError


# class Course: a Python name. Odoo does not use it.
# models.Model: this class gets its own database table.
# _name: the real model name. This is what creates the table training_course.
# _description: a plain label for people. Odoo warns if it is missing.
# _inherit: a list of mixins to install on this same table. No second table.
# A mixin is a ready box of fields and methods. It has no table of its own.
# mail.thread: Odoo's mixin for messages and followers. You only write the name.
# mail.activity.mixin: Odoo's mixin for activities, such as "call the client on Tuesday".
# Both names live in the mail app, so 'mail' must be in depends.
# _rec_name: which field is shown as the record's title. Here it is name.
class Course(models.Model):
    _name = 'training.course'
    _description = 'Training Course'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'

    name = fields.Char(string='Course Name', required=True)
    description = fields.Text(string='Course Description', required=True)
    price = fields.Float(string='Course Price', help='This is the price of the course')
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('done', 'Done'),
            ('canceled', 'Canceled'),
        ],
        string='Status',
        default='draft',
        # tracking=True: every change of this field is written in the chatter.
        tracking=True,
    )



    is_online = fields.Boolean(string='Is Online?', default=False)
    location = fields.Char(string='Course Location')

    seats = fields.Integer(string='Seats')
    # The course is sold as this product. A sale order line can only
    # hold a product, so the quotation uses this link.
    product_id = fields.Many2one(
        'product.product',
        string='Sales Product',
        domain=[('type', '=', 'service')],
    )

    instructor_id = fields.Many2one(
        'training.instructor',
        string='Instructor',
        ondelete='restrict',
        domain=[('available_for_online', '=', False)],
    )

    tag_ids = fields.Many2many(
        'training.tag',
        string='Course Tags',
    )

    total_revenue = fields.Float(string='Total Revenue', compute='_compute_total_revenue', store=True)

    display_title = fields.Char(string='Display Title', compute='_compute_display_title')

    instructor_email = fields.Char(string='Instructor Email', related='instructor_id.email')

    inst_hiring_date = fields.Date(string = 'Instructor Hiring Date', related='instructor_id.hiring_date')

    last_updated = fields.Datetime(string='Last Updated', readonly=True)
    previous_price = fields.Float(string='Previous Price', readonly=True)

    student_ids = fields.Many2many('res.partner', string='Students', domain=[('is_student','=',True)])



    @api.model
    def _default_start_date(self):
        return fields.Date.today()


    start_date = fields.Date(string='Start Date', default=_default_start_date)
    end_date = fields.Date(string='End Date')
    code = fields.Char(string='Code', readonly=True)

    _name_uniq = models.Constraint(
        'unique (name)',
        'The course name must be unique.',
    )
    _price_positive = models.Constraint(
        'CHECK (price >= 0)',
        'The price cannot be negative.',
    )


    @api.depends('price', 'seats')
    def _compute_total_revenue(self):
        for course in self:
            course.total_revenue = course.price * course.seats

    @api.depends('name', 'instructor_id.name')
    def _compute_display_title(self):
        for course in self:
            if course.name and course.instructor_id.name:
                course.display_title = course.name + '-' + course.instructor_id.name
            else:
                course.display_title = ''

    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        for course in self:
            if course.end_date and course.start_date:
                if course.end_date < course.start_date:
                    raise ValidationError(
                        _('The end date cannot be before the start date.')
                    )

    @api.constrains('seats')
    def _check_seats(self):
        for course in self:
            if course.seats < 0:
                raise ValidationError(_('Seats cannot be negative.'))
            # After a sale the remaining seats can be 0. A new draft still needs at least one.
            if course.state == 'draft' and (not course.seats or course.seats <= 0):
                raise ValidationError(_('A course must have at least one seat.'))

    @api.constrains('seats', 'instructor_id')
    def _check_max_class_size(self):
        for course in self:
            instructor = course.instructor_id
            if instructor and instructor.max_class_size and course.seats > instructor.max_class_size:
                raise ValidationError(
                    _("The number of seats cannot exceed the instructor's maximum class size.")
                )

    @api.onchange('instructor_id')
    def _onchange_instructor(self):
        if self.instructor_id:
            self.price = self.instructor_id.default_rate
            if len(self.instructor_id.course_ids) >= 3:
                return {
                    'warning': {
                        'title': _('Busy instructor'),
                        'message': _('This instructor already teaches 3 or more courses.'),
                    }
                }

    @api.onchange('seats')
    def _onchange_seats(self):
        if self.seats and self.seats > 100:
            return {
                'warning': {
                    'title': _('Large class'),
                    'message': _('Rooms usually hold 100 people or fewer.'),
                }
            }

    def write(self, vals):
        if 'price' in vals:
            for course in self:
                if course.state == 'done':
                    raise UserError(
                        _('Cannot change the price of a finished course.')
                    )
            for course in self:
                course_vals = dict(vals)
                if course.price != course_vals['price']:
                    course_vals['previous_price'] = course.price
                course_vals['last_updated'] = fields.Datetime.now()
                super(Course, course).write(course_vals)
            return True
        vals['last_updated'] = fields.Datetime.now()
        return super().write(vals)

    def _create_sales_product(self):
        # One service product per course. Draft never calls this.
        self.ensure_one()
        if self.product_id:
            self.product_id.write({
                'name': self.name,
                'list_price': self.price,
                'type': 'service',
                'sale_ok': True,
            })
            return self.product_id
        return self.env['product.product'].create({
            'name': self.name,
            'type': 'service',
            'list_price': self.price,
            'sale_ok': True,
            'purchase_ok': False,
        })

    def action_confirm(self):
        for course in self:
            if course.state != 'draft':
                raise UserError(
                    _('You can only confirm a course that is in Draft. '
                      'This course "%s" is currently in "%s".')
                    % (course.name, course.state)
                )
            product = course._create_sales_product()
            course.write({
                'product_id': product.id,
                'state': 'confirmed',
            })

    def action_done(self):
        for course in self:
            if course.state != 'confirmed':
                raise UserError(
                    _('You can only mark a course as Done after it has been Confirmed. '
                      'This course "%s" is currently in "%s".')
                    % (course.name, course.state)
                )
            course.state = 'done'

    # The cron in data/cron.xml calls this once a day. self is the model, with no row selected.
    # Confirmed courses whose end date is already past become Done.
    @api.model
    def _cron_expire_courses(self):
        today = fields.Date.today()
        courses = self.search([
            ('state', '=', 'confirmed'),
            ('end_date', '!=', False),
            ('end_date', '<', today),
        ])
        courses.action_done()

    def action_cancel(self):
        for course in self:
            if course.state not in ('draft', 'confirmed'):
                raise UserError(
                    _('You can only cancel a course that is in Draft or Confirmed. '
                      'This course "%s" is currently in "%s".')
                    % (course.name, course.state)
                )
            course.state = 'canceled'

    def unlink(self):
        for course in self:
            if course.state != 'draft':
                raise UserError(
                    _('Only draft courses can be deleted. '
                      'This course "%s" is currently in "%s".')
                    % (course.name, course.state)
                )
        return super().unlink()


    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('location'):
                vals['location'] = 'Cairo'
            vals['code'] = 'CRS-' + str(fields.Date.today())
        return super().create(vals_list)