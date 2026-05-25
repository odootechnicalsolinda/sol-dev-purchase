{
    'name': 'Sale Goods Description',
    'version': '19.0.1.0.0',
    'summary': 'Adds Description Of Goods tab in Sales Quotation',
    'description': """
        Modul ini menambahkan tab Description Of Goods di form Sales Quotation Odoo 18.
        Field yang tersedia:
        - Product Name
        - POL
        - POD
        - Consignee Name
        - Total Packaging
        - Total GW
        - Total Volume
        - Shipping Mark
        - Equipment
        - Shipper Name
    """,
    'author': 'PT. DIA Logistics Indonesia',
    'website': 'https://www.example.com',
    'category': 'Sales',
    'depends': ['sale'],
    'data': [
        'views/sale_order_view.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
