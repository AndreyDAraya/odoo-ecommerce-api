# -*- coding: utf-8 -*-
import json
import logging

from odoo import http
from odoo.http import request, Response

_logger = logging.getLogger(__name__)


class EcommerceApiController(http.Controller):
    """Main API controller for e-commerce mobile app."""

    def _json_response(self, data, status=200):
        """Return a JSON response with proper headers."""
        return Response(
            json.dumps(data),
            status=status,
            headers={'Content-Type': 'application/json'},
        )

    def _error_response(self, message, status=400):
        """Return an error JSON response."""
        return self._json_response({'error': message, 'success': False}, status)

    # -------------------------------------------------------------------------
    # PRODUCTS
    # -------------------------------------------------------------------------

    @http.route('/api/v1/products', type='http', auth='public', methods=['GET'], csrf=False)
    def get_products(self, **kwargs):
        """Get list of products with pagination and filters."""
        try:
            limit = int(kwargs.get('limit', 20))
            offset = int(kwargs.get('offset', 0))
            category_id = kwargs.get('category_id')
            search = kwargs.get('search', '')

            domain = [('sale_ok', '=', True), ('active', '=', True)]

            if category_id:
                domain.append(('categ_id', '=', int(category_id)))

            if search:
                domain.append(('name', 'ilike', search))

            products = request.env['product.template'].sudo().search(
                domain, limit=limit, offset=offset, order='name asc'
            )
            total = request.env['product.template'].sudo().search_count(domain)

            products_data = []
            for product in products:
                products_data.append(self._serialize_product(product))

            return self._json_response({
                'success': True,
                'data': products_data,
                'pagination': {
                    'total': total,
                    'limit': limit,
                    'offset': offset,
                },
            })
        except Exception as e:
            _logger.error("Error fetching products: %s", str(e))
            return self._error_response(str(e), 500)

    @http.route('/api/v1/products/<int:product_id>', type='http', auth='public', methods=['GET'], csrf=False)
    def get_product_detail(self, product_id, **kwargs):
        """Get product detail by ID."""
        try:
            product = request.env['product.template'].sudo().browse(product_id)

            if not product.exists():
                return self._error_response('Product not found', 404)

            return self._json_response({
                'success': True,
                'data': self._serialize_product(product, full=True),
            })
        except Exception as e:
            _logger.error("Error fetching product %s: %s", product_id, str(e))
            return self._error_response(str(e), 500)

    @http.route('/api/v1/categories', type='http', auth='public', methods=['GET'], csrf=False)
    def get_categories(self, **kwargs):
        """Get product categories."""
        try:
            categories = request.env['product.category'].sudo().search([])

            categories_data = []
            for cat in categories:
                categories_data.append({
                    'id': cat.id,
                    'name': cat.name,
                    'parent_id': cat.parent_id.id if cat.parent_id else None,
                    'parent_name': cat.parent_id.name if cat.parent_id else None,
                })

            return self._json_response({
                'success': True,
                'data': categories_data,
            })
        except Exception as e:
            _logger.error("Error fetching categories: %s", str(e))
            return self._error_response(str(e), 500)

    # -------------------------------------------------------------------------
    # CART
    # -------------------------------------------------------------------------

    @http.route('/api/v1/cart', type='http', auth='user', methods=['GET'], csrf=False)
    def get_cart(self, **kwargs):
        """Get current user's cart."""
        try:
            user = request.env.user
            cart = request.env['ecommerce.cart'].sudo().search([
                ('user_id', '=', user.id),
                ('state', '=', 'draft'),
            ], limit=1)

            if not cart:
                return self._json_response({
                    'success': True,
                    'data': {'items': [], 'total': 0.0},
                })

            return self._json_response({
                'success': True,
                'data': self._serialize_cart(cart),
            })
        except Exception as e:
            _logger.error("Error fetching cart: %s", str(e))
            return self._error_response(str(e), 500)

    @http.route('/api/v1/cart/add', type='json', auth='user', methods=['POST'], csrf=False)
    def add_to_cart(self, **kwargs):
        """Add product to cart."""
        try:
            data = request.jsonrequest
            product_id = data.get('product_id')
            quantity = data.get('quantity', 1)

            if not product_id:
                return {'error': 'Product ID required', 'success': False}

            user = request.env.user
            cart = request.env['ecommerce.cart'].sudo().search([
                ('user_id', '=', user.id),
                ('state', '=', 'draft'),
            ], limit=1)

            if not cart:
                cart = request.env['ecommerce.cart'].sudo().create({
                    'user_id': user.id,
                })

            cart.add_item(product_id, quantity)

            return {'success': True, 'data': self._serialize_cart(cart)}
        except Exception as e:
            _logger.error("Error adding to cart: %s", str(e))
            return {'error': str(e), 'success': False}

    @http.route('/api/v1/cart/update', type='json', auth='user', methods=['PUT'], csrf=False)
    def update_cart_item(self, **kwargs):
        """Update cart item quantity."""
        try:
            data = request.jsonrequest
            line_id = data.get('line_id')
            quantity = data.get('quantity', 1)

            if not line_id:
                return {'error': 'Line ID required', 'success': False}

            line = request.env['ecommerce.cart.line'].sudo().browse(line_id)
            if not line.exists():
                return {'error': 'Cart item not found', 'success': False}

            if quantity <= 0:
                line.unlink()
            else:
                line.quantity = quantity

            return {'success': True, 'message': 'Cart updated'}
        except Exception as e:
            _logger.error("Error updating cart: %s", str(e))
            return {'error': str(e), 'success': False}

    # -------------------------------------------------------------------------
    # ORDERS
    # -------------------------------------------------------------------------

    @http.route('/api/v1/orders', type='http', auth='user', methods=['GET'], csrf=False)
    def get_orders(self, **kwargs):
        """Get user's order history."""
        try:
            user = request.env.user
            partner = user.partner_id

            orders = request.env['sale.order'].sudo().search([
                ('partner_id', '=', partner.id),
                ('state', 'not in', ['draft', 'cancel']),
            ], order='date_order desc', limit=50)

            orders_data = []
            for order in orders:
                orders_data.append({
                    'id': order.id,
                    'name': order.name,
                    'date': str(order.date_order),
                    'state': order.state,
                    'total': order.amount_total,
                    'currency': order.currency_id.name,
                    'items_count': len(order.order_line),
                })

            return self._json_response({
                'success': True,
                'data': orders_data,
            })
        except Exception as e:
            _logger.error("Error fetching orders: %s", str(e))
            return self._error_response(str(e), 500)

    @http.route('/api/v1/orders', type='json', auth='user', methods=['POST'], csrf=False)
    def create_order(self, **kwargs):
        """Create order from cart."""
        try:
            user = request.env.user
            partner = user.partner_id

            cart = request.env['ecommerce.cart'].sudo().search([
                ('user_id', '=', user.id),
                ('state', '=', 'draft'),
            ], limit=1)

            if not cart or not cart.line_ids:
                return {'error': 'Cart is empty', 'success': False}

            order_lines = []
            for line in cart.line_ids:
                order_lines.append((0, 0, {
                    'product_id': line.product_id.id,
                    'product_uom_qty': line.quantity,
                    'price_unit': line.product_id.list_price,
                }))

            order = request.env['sale.order'].sudo().create({
                'partner_id': partner.id,
                'order_line': order_lines,
            })

            order.action_confirm()
            cart.state = 'done'

            return {
                'success': True,
                'data': {
                    'order_id': order.id,
                    'order_name': order.name,
                    'total': order.amount_total,
                },
            }
        except Exception as e:
            _logger.error("Error creating order: %s", str(e))
            return {'error': str(e), 'success': False}

    # -------------------------------------------------------------------------
    # HELPERS
    # -------------------------------------------------------------------------

    def _serialize_product(self, product, full=False):
        """Serialize product to dictionary."""
        base_url = request.env['ir.config_parameter'].sudo().get_param('web.base.url')

        data = {
            'id': product.id,
            'name': product.name,
            'price': product.list_price,
            'currency': product.currency_id.name,
            'image_url': f"{base_url}/web/image/product.template/{product.id}/image_512",
            'category_id': product.categ_id.id,
            'category_name': product.categ_id.name,
        }

        if full:
            data.update({
                'description': product.description_sale or '',
                'qty_available': product.qty_available,
                'default_code': product.default_code or '',
            })

        return data

    def _serialize_cart(self, cart):
        """Serialize cart to dictionary."""
        items = []
        total = 0.0

        for line in cart.line_ids:
            item_total = line.quantity * line.product_id.list_price
            total += item_total
            items.append({
                'id': line.id,
                'product_id': line.product_id.id,
                'product_name': line.product_id.name,
                'quantity': line.quantity,
                'price': line.product_id.list_price,
                'subtotal': item_total,
            })

        return {
            'id': cart.id,
            'items': items,
            'total': total,
            'items_count': len(items),
        }
