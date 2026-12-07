{
    'name': 'Sales Order Discount Limit',
    'version': '1.0',
    'author': 'Youssef Gamaleldin',
    'depends': ['sale'],
    'data': [
        'security/ir.model.access.csv',
        'data/sale_discount_limit_data.xml',
        'views/sale_discount_limit_views.xml',
    ],
}
