from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    activate_customer = fields.Boolean(string='Activate Customer')

    def _is_customer_vals(self, vals):
        # New customers come from Sales > Customers (context) or with customer_rank.
        if vals.get('customer_rank'):
            return True
        return self.env.context.get('res_partner_search_mode') == 'customer'

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if self._is_customer_vals(vals):
                # Archived until someone ticks Activate Customer.
                vals['active'] = bool(vals.get('activate_customer'))
        return super().create(vals_list)

    def write(self, vals):
        # Keep active in sync with the checkbox. Vendors don't have this field on the form.
        if 'activate_customer' in vals:
            vals = dict(vals)
            vals['active'] = bool(vals.get('activate_customer'))
        return super().write(vals)
