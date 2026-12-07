from odoo import models, fields


class Tag(models.Model):
    _name = 'training.tag'
    _description = 'Course Tags'
    _rec_name = 'name'

    name = fields.Char(string='Name', required=True)
    color = fields.Integer(string='Color')
