{
    'name': 'Training Center',
    'summary': 'Manage training courses, sessions, and attendees',
    'description': 'This module allows you to manage training centers and we use it to learn Odoo development',
    'author': 'Youssef Gamaleldin',
    # mail brings the chatter. sale is the quotation.
    # account is the invoice. Left out, the model name is unknown at startup.
    'depends': ['base', 'mail', 'account', 'sale', 'base_automation'],
    'data': [
        # The wizard needs an access line, or users cannot open the popup.
        'security/ir.model.access.csv',
        'views/course_views.xml',
        'views/instructor_views.xml',
        'views/tags_views.xml',
        'views/partner_views.xml',
        # Left out of this list, the Python works and the screens stay unchanged.
        'views/sale_order_views.xml',
        'data/demo_data.xml',
        'data/server_actions.xml',
        'data/automated_actions.xml',
        'data/cron.xml',
        # The report action, the paper format, and the QWeb template.
        'report/course_report_templates.xml',
        'report/sale_report_templates.xml',
        # The popup and the Print Courses menu. Loaded after the root menu exists.
        'wizard/course_report_wizard_views.xml',
    ],
    'application': True,
}
