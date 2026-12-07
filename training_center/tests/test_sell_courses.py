from odoo.exceptions import UserError
from odoo.fields import Command
from odoo.tests import TransactionCase, tagged
from odoo.addons.sale.tests.common import SaleCommon


class CourseCase(TransactionCase):

    def _make_instructor(self):
        return self.env['training.instructor'].create({
            'name': 'Session 10 Instructor',
            'default_rate': 500,
            'max_class_size': 50,
        })

    def _make_course(self, seats=5, price=1500, state='draft'):
        course = self.env['training.course'].create({
            'name': 'Python Basics %s' % self.env['training.course'].search_count([]),
            'description': 'A beginner course',
            'price': price,
            'seats': seats,
            'instructor_id': self._make_instructor().id,
        })
        if state == 'confirmed':
            course.action_confirm()
        return course


@tagged('post_install', '-at_install')
class TestCourseProduct(CourseCase):

    def test_draft_creates_no_product(self):
        course = self._make_course()
        self.assertFalse(course.product_id)

    def test_confirm_creates_service_product(self):
        course = self._make_course(price=1500)
        course.action_confirm()
        self.assertTrue(course.product_id)
        self.assertEqual(course.product_id.name, course.name)
        self.assertEqual(course.product_id.type, 'service')
        self.assertEqual(course.product_id.list_price, 1500)
        self.assertTrue(course.product_id.sale_ok)
        self.assertEqual(course.state, 'confirmed')

    def test_chatter_tracks_stage_change(self):
        course = self._make_course()
        course.action_confirm()
        self.assertTrue(course.message_ids)

        instructor = course.instructor_id
        instructor.state = 'confirmed'
        self.assertTrue(instructor.message_ids)


@tagged('post_install', '-at_install')
class TestSaleCourseLine(SaleCommon, CourseCase):

    def test_course_fills_product_price_and_instructor(self):
        course = self._make_course(state='confirmed', price=1500)
        line = self.env['sale.order.line'].new({
            'order_id': self.empty_order.id,
            'training_course_id': course.id,
        })
        line._onchange_training_course_id()
        self.assertEqual(line.product_id, course.product_id)
        self.assertEqual(line.price_unit, 1500)
        self.assertEqual(line.instructor_id, course.instructor_id)

    def test_product_fills_course(self):
        course = self._make_course(state='confirmed')
        line = self.env['sale.order.line'].new({
            'order_id': self.empty_order.id,
            'product_id': course.product_id.id,
        })
        line._onchange_product_id_set_course()
        self.assertEqual(line.training_course_id, course)

    def test_full_and_done_courses_not_offered(self):
        full = self._make_course(seats=2, state='confirmed')
        full.seats = 0
        done = self._make_course(state='confirmed')
        done.action_done()
        offered = self.env['training.course'].search([
            ('state', '=', 'confirmed'),
            ('seats', '>', 0),
        ])
        self.assertNotIn(full, offered)
        self.assertNotIn(done, offered)

    def test_confirm_blocked_when_no_seats(self):
        course = self._make_course(seats=1, state='confirmed')
        course.seats = 0
        order = self.env['sale.order'].create({
            'partner_id': self.partner.id,
            'order_line': [Command.create({
                'product_id': course.product_id.id,
                'training_course_id': course.id,
                'product_uom_qty': 1,
                'price_unit': course.price,
            })],
        })
        with self.assertRaises(UserError) as error:
            order.action_confirm()
        self.assertIn('No seats left', str(error.exception))
        self.assertEqual(order.state, 'draft')

    def test_confirm_takes_a_seat(self):
        course = self._make_course(seats=5, state='confirmed')
        order = self.env['sale.order'].create({
            'partner_id': self.partner.id,
            'order_line': [Command.create({
                'product_id': course.product_id.id,
                'training_course_id': course.id,
                'product_uom_qty': 2,
                'price_unit': course.price,
            })],
        })
        order.action_confirm()
        self.assertEqual(order.state, 'sale')
        self.assertEqual(course.seats, 3)

    def test_invoice_line_keeps_course(self):
        course = self._make_course(seats=5, state='confirmed')
        order = self.env['sale.order'].create({
            'partner_id': self.partner.id,
            'order_line': [Command.create({
                'product_id': course.product_id.id,
                'training_course_id': course.id,
                'product_uom_qty': 1,
                'price_unit': course.price,
            })],
        })
        order.action_confirm()
        invoice = order._create_invoices()
        self.assertEqual(invoice.invoice_line_ids.training_course_id, course)
