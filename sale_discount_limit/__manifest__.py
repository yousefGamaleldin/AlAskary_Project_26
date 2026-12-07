{
    'name': 'Sales Order Discount Limit',
    'summary': 'Configurable maximum line discount by user group',
    'version': '1.0.0',
    'author': 'Youssef Gamaleldin',
    'category': 'Sales',
    'depends': ['sale'],
    'data': [
        'security/ir.model.access.csv',
        'data/sale_discount_limit_data.xml',
        'views/sale_discount_limit_views.xml',
    ],
    'license': 'LGPL-3',
}
