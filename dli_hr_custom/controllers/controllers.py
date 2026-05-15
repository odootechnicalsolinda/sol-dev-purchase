# -*- coding: utf-8 -*-
# from odoo import http


# class DliHrCustom(http.Controller):
#     @http.route('/dli_hr_custom/dli_hr_custom', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/dli_hr_custom/dli_hr_custom/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('dli_hr_custom.listing', {
#             'root': '/dli_hr_custom/dli_hr_custom',
#             'objects': http.request.env['dli_hr_custom.dli_hr_custom'].search([]),
#         })

#     @http.route('/dli_hr_custom/dli_hr_custom/objects/<model("dli_hr_custom.dli_hr_custom"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('dli_hr_custom.object', {
#             'object': obj
#         })
