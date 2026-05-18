# -*- coding: utf-8 -*-
# from odoo import http


# class DliFleetCustom(http.Controller):
#     @http.route('/dli_fleet_custom/dli_fleet_custom', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/dli_fleet_custom/dli_fleet_custom/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('dli_fleet_custom.listing', {
#             'root': '/dli_fleet_custom/dli_fleet_custom',
#             'objects': http.request.env['dli_fleet_custom.dli_fleet_custom'].search([]),
#         })

#     @http.route('/dli_fleet_custom/dli_fleet_custom/objects/<model("dli_fleet_custom.dli_fleet_custom"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('dli_fleet_custom.object', {
#             'object': obj
#         })
