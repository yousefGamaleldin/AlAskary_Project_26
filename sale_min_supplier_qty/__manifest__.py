{
    'name': 'Minimum Supplier Quantity Validation',
    'summary': 'Block sales confirmation when the ordered quantity is below the supplier minimum',
    'version': '1.0.0',
    'author': 'Youssef Gamaleldin',
    'category': 'Sales',
    'depends': ['sale', 'purchase'],
    'data': [
        'views/product_supplierinfo_views.xml',
    ],
    'license': 'LGPL-3',
}
