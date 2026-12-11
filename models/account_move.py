# -*- encoding: utf-8 -*-

from odoo import api, fields, Command, models, _
from odoo.exceptions import UserError, ValidationError

import logging

class AccountMove(models.Model):
    _inherit = 'account.move'
    
    def crear_gasto(self, empleado_id):
        Expense = self.env['hr.expense']
        resultado = self.env['hr.expense']
        
        for f in self:
            if f.state == 'posted' and f.invoice_date:
                anteriores = Expense.search([('factura_id','=',f.id)])
            
                if len(anteriores) > 0:
                    raise ValidationError('La factura {} ya fue utilizada en otro gasto, no puede ser utilizada dos veces.'.format(f.name))
                
                productos = self.env['product.product'].search([('can_be_expensed', '=', True), '|', ('company_id', '=', False), ('company_id', '=', f.company_id.id)])
                
                if len(productos) == 0:
                    raise ValidationError('No existe productos para gastos.')
                
                values = {
                    'name': f.name,
                    'date': f.invoice_date,
                    'employee_id': empleado_id,
                    'factura_id': f.id,
                    'currency_id': f.currency_id.id,
                    'total_amount_currency': f.amount_total,
                    'tax_ids': [Command.clear()],
                    'product_id': productos[0].id,
                }
                
                exp = Expense.create(values)
                resultado |= exp

        return resultado
