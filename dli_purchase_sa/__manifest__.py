{
    'name': 'DLI Purchase Custom',
    'version': '19.0.1.0.0',
    'license': 'LGPL-3',
    'summary': 'Penambahan Filed Custom Untuk Purchase Order',
    'description': """
        Custom modul Purchase DLI
        =========================

        Custom pada modul purchase guna mengakomodir kebutuhan DLI.

        """,
    'author': 'Solusi Integrasi Persada',
    'website': 'https://www.solinda.co.id/',
    'category': 'Purchases',
    'depends': [
        'purchase', 'sale','hr'
    ],
    'data': [
        'views/purchase_order_views.xml',
    ],
    'installable': True,
}
