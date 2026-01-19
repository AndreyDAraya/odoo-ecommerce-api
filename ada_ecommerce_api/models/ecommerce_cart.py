# -*- coding: utf-8 -*-
from odoo import api, fields, models


class EcommerceCart(models.Model):
    """Shopping cart model for e-commerce."""

    _name = 'ecommerce.cart'
    _description = 'E-commerce Shopping Cart'

    user_id = fields.Many2one(
        'res.users',
        string='User',
        required=True,
        ondelete='cascade',
    )
    line_ids = fields.One2many(
        'ecommerce.cart.line',
        'cart_id',
        string='Cart Items',
    )
    state = fields.Selection([
        ('draft', 'Active'),
        ('done', 'Converted to Order'),
    ], default='draft', string='State')
    create_date = fields.Datetime(string='Created On', readonly=True)

    def add_item(self, product_id, quantity=1):
        """Add product to cart or update quantity if exists."""
        self.ensure_one()
        product = self.env['product.product'].browse(product_id)

        if not product.exists():
            return False

        existing_line = self.line_ids.filtered(
            lambda l: l.product_id.id == product_id
        )

        if existing_line:
            existing_line.quantity += quantity
        else:
            self.env['ecommerce.cart.line'].create({
                'cart_id': self.id,
                'product_id': product_id,
                'quantity': quantity,
            })

        return True

    def clear_cart(self):
        """Remove all items from cart."""
        self.ensure_one()
        self.line_ids.unlink()


class EcommerceCartLine(models.Model):
    """Shopping cart line item."""

    _name = 'ecommerce.cart.line'
    _description = 'E-commerce Cart Line'

    cart_id = fields.Many2one(
        'ecommerce.cart',
        string='Cart',
        required=True,
        ondelete='cascade',
    )
    product_id = fields.Many2one(
        'product.product',
        string='Product',
        required=True,
    )
    quantity = fields.Integer(string='Quantity', default=1)

    @api.depends('product_id', 'quantity')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = line.quantity * line.product_id.list_price

    subtotal = fields.Float(
        string='Subtotal',
        compute='_compute_subtotal',
        store=True,
    )
