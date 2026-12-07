from odoo import api, models


class StockQuant(models.Model):
    _inherit = 'stock.quant'

    def _get_low_stock_users(self):
        # Task says Warehouse Manager and Purchasing Officer only.
        warehouse = self.env.ref('stock.group_stock_manager')
        purchase = self.env.ref('purchase.group_purchase_manager')
        users = (warehouse | purchase).all_user_ids
        return users.filtered(lambda u: u.active and not u.share)

    def _notify_low_stock(self, products):
        users = self._get_low_stock_users()
        if not users:
            return

        for product in products:
            rules = self.env['stock.warehouse.orderpoint'].search([
                ('product_id', '=', product.id),
                ('active', '=', True),
            ])
            if not rules:
                continue

            min_qty = min(rules.mapped('product_min_qty'))
            on_hand = product.qty_available
            if on_hand > min_qty:
                continue

            # Don't spam: skip if a Low Stock Warning activity is already open.
            already = self.env['mail.activity'].sudo().search([
                ('res_model', '=', 'product.product'),
                ('res_id', '=', product.id),
                ('summary', '=', 'Low Stock Warning'),
                ('user_id', 'in', users.ids),
            ], limit=1)
            if already:
                continue

            body = (
                'Low Stock Warning:<br/>'
                'Product %s has reached the minimum stock level.<br/>'
                'On Hand: %s<br/>'
                'Minimum: %s'
                % (product.display_name, on_hand, min_qty)
            )
            product.message_notify(
                body=body,
                subject='Low Stock Warning',
                partner_ids=users.mapped('partner_id').ids,
            )
            for user in users:
                product.activity_schedule(
                    act_type_xmlid='mail.mail_activity_data_warning',
                    user_id=user.id,
                    summary='Low Stock Warning',
                    note=body,
                )

    def write(self, vals):
        result = super().write(vals)
        if 'quantity' in vals:
            self._notify_low_stock(self.mapped('product_id'))
        return result

    @api.model_create_multi
    def create(self, vals_list):
        quants = super().create(vals_list)
        quants._notify_low_stock(quants.mapped('product_id'))
        return quants
