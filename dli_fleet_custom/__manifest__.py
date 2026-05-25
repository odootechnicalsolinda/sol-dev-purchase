# -*- coding: utf-8 -*-
{
    'name': "Fleet Custom (DLI)",

    'summary': """
        Fleet Custom Module logistics
        PT. Dia Logistics Indonesia""",

    'description': """
        Fleet Custom Module logistics PT. Dia Logistics Indonesia
    """,

    'author': "PT. Dia Logistics Indonesia",
    'website': "https://www.mclc.co.jp/english/corporate/overseas_group/indonesia/index.html",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/19.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Human Resources/Logistics',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'fleet', 'accountant'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',

        'views/views.xml',
        'views/fleet_menu_items.xml',
        'views/fleet_truck_type_views.xml',
        'views/fleet_routing_path_views.xml',
        'views/fleet_trucking_route_views.xml',
        'views/fleet_daily_trucking_views.xml',
        'views/fleet_loading_activity_views.xml',
        'views/fleet_truck_chassis_views.xml',
        'views/fleet_loading_bridge_views.xml',

        'views/templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],

    'license': "LGPL-3",
}
