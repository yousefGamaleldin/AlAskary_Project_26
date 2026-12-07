{
    'name': 'Sales Order Approval Limit',
    'summary': 'Require manager approval when a quotation total exceeds a configured limit',
    'version': '1.0.0',
    'author': 'Youssef Gamaleldin',
    'category': 'Sales',
    'depends': ['sale'],
    'data': [
        'data/ir_config_parameter.xml',
        'views/sale_order_views.xml',
    ],
    'license': 'LGPL-3',
}
