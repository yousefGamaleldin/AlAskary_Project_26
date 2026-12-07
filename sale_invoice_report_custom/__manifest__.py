{
    'name': 'Custom Sales Order and Invoice Reports',
    'summary': 'Custom sales order and invoice PDFs matching the Elaskary design (no building, Description, or UoM)',
    'version': '1.1.0',
    'author': 'Youssef Gamaleldin',
    'category': 'Sales',
    'depends': ['sale', 'account'],
    'data': [
        'report/report_common.xml',
        'report/sale_report_templates.xml',
        'report/invoice_report_templates.xml',
    ],
    'license': 'LGPL-3',
}
