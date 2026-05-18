# -*- coding: utf-8 -*-
{
    'name': "HR Custom (DLI)",

    'summary': """
        HR Custom Module overtime
        PT. Dia Logistics Indonesia""",

    'description': """
        HR Custom Module overtime PT. Dia Logistics Indonesia
    """,

    'author': "PT. Dia Logistics Indonesia",
    'website': "https://www.mclc.co.jp/english/corporate/overseas_group/indonesia/index.html",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/19.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Human Resources/Overtime',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'hr_attendance', 'hr_payroll_account'],

    # always loaded
    'data': [
        'security/res_groups.xml',
        'security/ir.model.access.csv',
        'security/record_rules.xml',

        # 'views/views.xml',
        'views/hr_site_location_views.xml',
        'views/hr_administration_fee_views.xml',
        'views/hr_overtime_report_views.xml',
        'views/hr_overtime_report_line_views.xml',

        # 'views/templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],

    'license': "LGPL-3",
}
