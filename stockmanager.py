from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.popup import Popup
from kivy.properties import StringProperty, NumericProperty, ObjectProperty, BooleanProperty
from kivy.uix.modalview import ModalView
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.recycleview import RecycleView
from kivy.uix.recyclegridlayout import RecycleGridLayout
from kivy.uix.behaviors import FocusBehavior
from kivy.uix.recycleview.layout import LayoutSelectionBehavior
from kivy.uix.recycleview.views import RecycleDataViewBehavior
from kivy.storage.jsonstore import JsonStore
from kivy.clock import Clock
from datetime import datetime
import json
import os

# Set dark theme colors
DARK_BG = (0.1, 0.1, 0.1, 1)
DARK_CARD = (0.2, 0.2, 0.2, 1)
DARK_TEXT = (0.9, 0.9, 0.9, 1)
ACCENT_COLOR = (0, 0.5, 0.8, 1)
SUCCESS_COLOR = (0.2, 0.7, 0.3, 1)
WARNING_COLOR = (0.9, 0.6, 0.1, 1)
DANGER_COLOR = (0.8, 0.2, 0.2, 1)

# Product data manager
class ProductManager:
    def __init__(self):
        self.store = JsonStore('products.json')
        self.load_initial_data()
    
    def load_initial_data(self):
        initial_products = [
            {"id": 1, "name": "250ltrs open plastic Drum", "price": 2900, "stock": 10, "cost": 2000},
            {"id": 2, "name": "250lts close Drum", "price": 3000, "stock": 8, "cost": 2100},
            {"id": 3, "name": "170lts Drum", "price": 2200, "stock": 15, "cost": 1500},
            {"id": 4, "name": "120lts Plastic Drum", "price": 1500, "stock": 12, "cost": 1000},
            {"id": 5, "name": "80lts Plastic Drum", "price": 1000, "stock": 20, "cost": 700},
            {"id": 6, "name": "Big White Bucket", "price": 9, "stock": 25, "cost": 5},
            {"id": 7, "name": "Spade", "price": 500, "stock": 30, "cost": 350},
            {"id": 8, "name": "Rake small", "price": 400, "stock": 18, "cost": 280},
            {"id": 9, "name": "Rake Big", "price": 450, "stock": 22, "cost": 300},
            {"id": 10, "name": "Fork Jembe", "price": 450, "stock": 17, "cost": 300},
        ]
        
        if not self.store.exists('products'):
            self.store.put('products', data=initial_products)
    
    def get_products(self):
        return self.store.get('products')['data']
    
    def save_products(self, products):
        self.store.put('products', data=products)
    
    def add_product(self, product):
        products = self.get_products()
        new_id = max(p['id'] for p in products) + 1 if products else 1
        product['id'] = new_id
        products.append(product)
        self.save_products(products)
        return product
    
    def update_product(self, product_id, updates):
        products = self.get_products()
        for i, p in enumerate(products):
            if p['id'] == product_id:
                products[i].update(updates)
                break
        self.save_products(products)
    
    def delete_product(self, product_id):
        products = self.get_products()
        products = [p for p in products if p['id'] != product_id]
        self.save_products(products)

# Ledger and transaction manager
class LedgerManager:
    def __init__(self):
        self.store = JsonStore('ledger.json')
        if not self.store.exists('transactions'):
            self.store.put('transactions', data=[])
        
        self.customers = JsonStore('customers.json')
        if not self.customers.exists('customers'):
            self.customers.put('customers', data=[])
    
    def add_transaction(self, transaction):
        transactions = self.get_transactions()
        transaction['id'] = len(transactions) + 1
        transaction['date'] = datetime.now().strftime('%Y-%m-%d %H:%M')
        transactions.append(transaction)
        self.store.put('transactions', data=transactions)
        return transaction
    
    def get_transactions(self):
        return self.store.get('transactions')['data']
    
    def get_balance_sheet(self):
        transactions = self.get_transactions()
        income = sum(t['amount'] for t in transactions if t['type'] == 'sale')
        expenses = sum(t['amount'] for t in transactions if t['type'] == 'purchase')
        return {
            'income': income,
            'expenses': expenses,
            'profit': income - expenses
        }
    
    def add_customer(self, customer):
        customers = self.get_customers()
        customer['id'] = len(customers) + 1
        customers.append(customer)
        self.customers.put('customers', data=customers)
        return customer
    
    def get_customers(self):
        return self.customers.get('customers')['data']

# Notes manager
class NotesManager:
    def __init__(self):
        self.store = JsonStore('notes.json')
        if not self.store.exists('notes'):
            self.store.put('notes', data=[])
    
    def get_notes(self):
        return self.store.get('notes')['data']
    
    def save_note(self, note):
        notes = self.get_notes()
        if 'id' in note:
            # Update existing note
            for i, n in enumerate(notes):
                if n['id'] == note['id']:
                    notes[i] = note
                    break
        else:
            # Add new note
            note['id'] = len(notes) + 1
            note['date'] = datetime.now().strftime('%Y-%m-%d %H:%M')
            notes.append(note)
        
        self.store.put('notes', data=notes)
        return note
    
    def delete_note(self, note_id):
        notes = self.get_notes()
        notes = [n for n in notes if n['id'] != note_id]
        self.store.put('notes', data=notes)

# Create manager instances
product_manager = ProductManager()
ledger_manager = LedgerManager()
notes_manager = NotesManager()

# Custom styled widgets
class DarkLabel(Label):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.color = DARK_TEXT
        self.bold = kwargs.get('bold', False)

class DarkButton(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_color = ACCENT_COLOR
        self.color = (1, 1, 1, 1)
        self.background_normal = ''
        self.size_hint_y = None
        self.height = dp(40)

class DarkTextInput(TextInput):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_color = (0.3, 0.3, 0.3, 1)
        self.foreground_color = DARK_TEXT
        self.cursor_color = DARK_TEXT
        self.hint_text_color = (0.6, 0.6, 0.6, 1)
        self.multiline = False
        self.size_hint_y = None
        self.height = dp(40)

class DarkSpinner(Spinner):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_color = ACCENT_COLOR
        self.color = (1, 1, 1, 1)
        self.size_hint_y = None
        self.height = dp(40)

# Edit Product Popup
class EditProductPopup(ModalView):
    def __init__(self, product=None, update_callback=None, **kwargs):
        super().__init__(**kwargs)
        self.background_color = DARK_CARD
        self.size_hint = (0.9, 0.8)
        self.product = product or {}
        self.update_callback = update_callback
        self.is_new = product is None
        
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Title
        title = DarkLabel(
            text="Add New Product" if self.is_new else "Edit Product",
            size_hint_y=None,
            height=dp(40),
            bold=True
        )
        layout.add_widget(title)
        
        # Product name
        layout.add_widget(DarkLabel(text="Product Name:"))
        self.name_input = DarkTextInput(
            text=product['name'] if product else "", 
            hint_text="Enter product name"
        )
        layout.add_widget(self.name_input)
        
        # Price and Cost
        price_cost_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=10)
        price_cost_layout.add_widget(DarkLabel(text="Price (KES):"))
        price_cost_layout.add_widget(DarkLabel(text="Cost (KES):"))
        layout.add_widget(price_cost_layout)
        
        price_cost_input_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=10)
        self.price_input = DarkTextInput(
            text=str(product['price']) if product else "", 
            hint_text="Selling price",
            input_filter='int'
        )
        self.cost_input = DarkTextInput(
            text=str(product.get('cost', '')) if product else "", 
            hint_text="Cost price",
            input_filter='int'
        )
        price_cost_input_layout.add_widget(self.price_input)
        price_cost_input_layout.add_widget(self.cost_input)
        layout.add_widget(price_cost_input_layout)
        
        # Stock
        layout.add_widget(DarkLabel(text="Stock Quantity:"))
        self.stock_input = DarkTextInput(
            text=str(product['stock']) if product else "", 
            hint_text="Enter stock quantity",
            input_filter='int'
        )
        layout.add_widget(self.stock_input)
        
        # Buttons
        btn_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=10)
        
        if not self.is_new:
            delete_btn = DarkButton(text="Delete")
            delete_btn.bind(on_press=self.delete_product)
            btn_layout.add_widget(delete_btn)
        
        cancel_btn = DarkButton(text="Cancel")
        cancel_btn.bind(on_press=self.dismiss)
        
        save_btn = DarkButton(text="Save")
        save_btn.bind(on_press=self.save_product)
        
        btn_layout.add_widget(cancel_btn)
        btn_layout.add_widget(save_btn)
        layout.add_widget(btn_layout)
        
        self.add_widget(layout)
    
    def save_product(self, instance):
        try:
            name = self.name_input.text.strip()
            price = int(self.price_input.text)
            stock = int(self.stock_input.text)
            cost = int(self.cost_input.text) if self.cost_input.text else 0
            
            if not name:
                self.show_error("Product name cannot be empty")
                return
            
            if self.is_new:
                new_product = {"name": name, "price": price, "stock": stock, "cost": cost}
                product_manager.add_product(new_product)
            else:
                updates = {"name": name, "price": price, "stock": stock, "cost": cost}
                product_manager.update_product(self.product['id'], updates)
            
            if self.update_callback:
                self.update_callback()
            self.dismiss()
        except ValueError:
            self.show_error("Please enter valid numbers for price, cost and stock")
    
    def delete_product(self, instance):
        confirm_popup = Popup(
            title='Confirm Delete',
            content=BoxLayout(orientation='vertical', padding=10, spacing=10),
            size_hint=(0.8, 0.4),
            background_color=DARK_CARD
        )
        
        content = confirm_popup.content
        content.add_widget(DarkLabel(text=f"Delete {self.product['name']}?"))
        
        btn_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=10)
        yes_btn = DarkButton(text="Yes")
        no_btn = DarkButton(text="No")
        
        yes_btn.bind(on_press=lambda x: self.confirm_delete(confirm_popup))
        no_btn.bind(on_press=confirm_popup.dismiss)
        
        btn_layout.add_widget(yes_btn)
        btn_layout.add_widget(no_btn)
        content.add_widget(btn_layout)
        
        confirm_popup.open()
    
    def confirm_delete(self, confirm_popup):
        product_manager.delete_product(self.product['id'])
        confirm_popup.dismiss()
        if self.update_callback:
            self.update_callback()
        self.dismiss()
    
    def show_error(self, message):
        error_popup = Popup(
            title='Error', 
            content=DarkLabel(text=message),
            size_hint=(0.8, 0.4),
            background_color=DARK_CARD
        )
        error_popup.open()

# Invoice/Quotation Generator
class InvoicePopup(ModalView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_color = DARK_CARD
        self.size_hint = (0.95, 0.9)
        
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Title
        title = DarkLabel(text="Generate Invoice/Quotation", size_hint_y=None, height=dp(40), bold=True)
        layout.add_widget(title)
        
        # Customer details
        customer_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(120), spacing=5)
        customer_layout.add_widget(DarkLabel(text="Customer Details:", bold=True))
        
        self.customer_name = DarkTextInput(hint_text="Customer Name")
        self.customer_contact = DarkTextInput(hint_text="Contact Information")
        self.customer_address = DarkTextInput(hint_text="Address")
        
        customer_layout.add_widget(self.customer_name)
        customer_layout.add_widget(self.customer_contact)
        customer_layout.add_widget(self.customer_address)
        
        layout.add_widget(customer_layout)
        
        # Items selection
        items_layout = BoxLayout(orientation='vertical', size_hint_y=0.4, spacing=5)
        items_layout.add_widget(DarkLabel(text="Select Products:", bold=True))
        
        # Product selection and quantity
        self.product_spinner = DarkSpinner(
            text='Select Product',
            values=[p['name'] for p in product_manager.get_products()]
        )
        
        qty_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=10)
        qty_layout.add_widget(DarkLabel(text="Quantity:"))
        self.quantity_input = DarkTextInput(text="1", input_filter='int')
        add_btn = DarkButton(text="Add Item", size_hint_x=0.4)
        add_btn.bind(on_press=self.add_item)
        qty_layout.add_widget(self.quantity_input)
        qty_layout.add_widget(add_btn)
        
        items_layout.add_widget(self.product_spinner)
        items_layout.add_widget(qty_layout)
        
        # Items list
        items_list_label = DarkLabel(text="Items in Invoice:", size_hint_y=None, height=dp(30), bold=True)
        items_layout.add_widget(items_list_label)
        
        self.items_scroll = ScrollView(size_hint_y=0.6)
        self.items_layout = GridLayout(cols=1, size_hint_y=None, spacing=5)
        self.items_layout.bind(minimum_height=self.items_layout.setter('height'))
        self.items_scroll.add_widget(self.items_layout)
        
        items_layout.add_widget(self.items_scroll)
        layout.add_widget(items_layout)
        
        # Total
        self.total_label = DarkLabel(text="Total: KES 0", size_hint_y=None, height=dp(30), bold=True)
        layout.add_widget(self.total_label)
        
        # Buttons
        btn_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=10)
        generate_btn = DarkButton(text="Generate Invoice")
        generate_btn.bind(on_press=self.generate_invoice)
        
        cancel_btn = DarkButton(text="Cancel")
        cancel_btn.bind(on_press=self.dismiss)
        
        btn_layout.add_widget(cancel_btn)
        btn_layout.add_widget(generate_btn)
        layout.add_widget(btn_layout)
        
        self.items = []
        self.add_widget(layout)
    
    def add_item(self, instance):
        product_name = self.product_spinner.text
        if product_name == 'Select Product':
            return
        
        try:
            quantity = int(self.quantity_input.text)
            if quantity <= 0:
                return
        except ValueError:
            return
        
        products = product_manager.get_products()
        product = next((p for p in products if p['name'] == product_name), None)
        if product:
            item = {
                'name': product['name'],
                'price': product['price'],
                'quantity': quantity,
                'total': product['price'] * quantity
            }
            self.items.append(item)
            self.update_items_list()
            self.update_total()
    
    def update_items_list(self):
        self.items_layout.clear_widgets()
        for item in self.items:
            item_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(30))
            item_layout.add_widget(DarkLabel(text=item['name'], size_hint_x=0.5))
            item_layout.add_widget(DarkLabel(text=f"KES {item['price']}", size_hint_x=0.2))
            item_layout.add_widget(DarkLabel(text=f"x{item['quantity']}", size_hint_x=0.2))
            item_layout.add_widget(DarkLabel(text=f"KES {item['total']}", size_hint_x=0.3))
            self.items_layout.add_widget(item_layout)
    
    def update_total(self):
        total = sum(item['total'] for item in self.items)
        self.total_label.text = f"Total: KES {total}"
    
    def generate_invoice(self, instance):
        if not self.items:
            self.show_error("Please add items to the invoice")
            return
        
        customer_name = self.customer_name.text.strip()
        if not customer_name:
            self.show_error("Please enter customer name")
            return
        
        # Create invoice
        invoice_number = f"INV-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        invoice_date = datetime.now().strftime('%Y-%m-%d %H:%M')
        total = sum(item['total'] for item in self.items)
        
        # Create invoice content
        invoice_text = f"INVOICE: {invoice_number}\n"
        invoice_text += f"Date: {invoice_date}\n"
        invoice_text += f"Customer: {customer_name}\n"
        invoice_text += f"Contact: {self.customer_contact.text}\n"
        invoice_text += f"Address: {self.customer_address.text}\n"
        invoice_text += "\nITEMS:\n"
        invoice_text += "-" * 50 + "\n"
        
        for item in self.items:
            invoice_text += f"{item['name']} - KES {item['price']} x {item['quantity']} = KES {item['total']}\n"
        
        invoice_text += "-" * 50 + "\n"
        invoice_text += f"TOTAL: KES {total}\n"
        invoice_text += "\nThank you for your business!"
        
        # Show invoice
        self.show_invoice(invoice_text, invoice_number)
        
        # Record transaction
        transaction = {
            'type': 'sale',
            'amount': total,
            'description': f"Invoice {invoice_number} for {customer_name}",
            'items': self.items,
            'customer': customer_name
        }
        ledger_manager.add_transaction(transaction)
    
    def show_invoice(self, invoice_text, invoice_number):
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        invoice_label = DarkLabel(
            text=invoice_text,
            text_size=(None, None),
            size_hint_y=None,
            halign='left',
            valign='top'
        )
        invoice_label.bind(texture_size=invoice_label.setter('size'))
        
        scroll = ScrollView()
        scroll.add_widget(invoice_label)
        
        btn_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=10)
        close_btn = DarkButton(text="Close")
        close_btn.bind(on_press=lambda x: popup.dismiss())
        
        btn_layout.add_widget(close_btn)
        
        content.add_widget(scroll)
        content.add_widget(btn_layout)
        
        popup = Popup(
            title=f"Invoice {invoice_number}",
            content=content,
            size_hint=(0.9, 0.9),
            background_color=DARK_CARD
        )
        close_btn.bind(on_press=popup.dismiss)
        popup.open()
    
    def show_error(self, message):
        error_popup = Popup(
            title='Error', 
            content=DarkLabel(text=message),
            size_hint=(0.8, 0.4),
            background_color=DARK_CARD
        )
        error_popup.open()

# Notes Editor
class NotesEditor(ModalView):
    def __init__(self, note=None, update_callback=None, **kwargs):
        super().__init__(**kwargs)
        self.background_color = DARK_CARD
        self.size_hint = (0.9, 0.8)
        self.note = note or {}
        self.update_callback = update_callback
        
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Title
        title = DarkLabel(
            text="Edit Note" if note else "New Note",
            size_hint_y=None,
            height=dp(40),
            bold=True
        )
        layout.add_widget(title)
        
        # Note title
        layout.add_widget(DarkLabel(text="Title:"))
        self.title_input = DarkTextInput(
            text=note.get('title', ''),
            hint_text="Note title"
        )
        layout.add_widget(self.title_input)
        
        # Note content
        layout.add_widget(DarkLabel(text="Content:"))
        self.content_input = TextInput(
            text=note.get('content', ''),
            background_color=(0.3, 0.3, 0.3, 1),
            foreground_color=DARK_TEXT,
            cursor_color=DARK_TEXT
        )
        layout.add_widget(self.content_input)
        
        # Buttons
        btn_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=10)
        
        if note:
            delete_btn = DarkButton(text="Delete")
            delete_btn.bind(on_press=self.delete_note)
            btn_layout.add_widget(delete_btn)
        
        cancel_btn = DarkButton(text="Cancel")
        cancel_btn.bind(on_press=self.dismiss)
        
        save_btn = DarkButton(text="Save")
        save_btn.bind(on_press=self.save_note)
        
        btn_layout.add_widget(cancel_btn)
        btn_layout.add_widget(save_btn)
        layout.add_widget(btn_layout)
        
        self.add_widget(layout)
    
    def save_note(self, instance):
        title = self.title_input.text.strip()
        content = self.content_input.text.strip()
        
        if not title:
            self.show_error("Note title cannot be empty")
            return
        
        note_data = {
            'title': title,
            'content': content
        }
        
        if self.note:
            note_data['id'] = self.note['id']
            if 'date' in self.note:
                note_data['date'] = self.note['date']
        
        notes_manager.save_note(note_data)
        
        if self.update_callback:
            self.update_callback()
        self.dismiss()
    
    def delete_note(self, instance):
        if 'id' in self.note:
            notes_manager.delete_note(self.note['id'])
            if self.update_callback:
                self.update_callback()
            self.dismiss()
    
    def show_error(self, message):
        error_popup = Popup(
            title='Error', 
            content=DarkLabel(text=message),
            size_hint=(0.8, 0.4),
            background_color=DARK_CARD
        )
        error_popup.open()

# Main App with Tabs
class StockApp(TabbedPanel):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_color = DARK_BG
        self.do_default_tab = False
        
        # Create tabs
        self.add_widget(self.create_stock_tab())
        self.add_widget(self.create_ledger_tab())
        self.add_widget(self.create_balance_tab())
        self.add_widget(self.create_invoice_tab())
        self.add_widget(self.create_notes_tab())
    
    def create_stock_tab(self):
        tab = TabbedPanelItem(text='Stock')
        tab.background_color = DARK_CARD
        
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Title
        title = DarkLabel(
            text="STOCK MANAGEMENT", 
            size_hint_y=None, 
            height=dp(40),
            bold=True
        )
        layout.add_widget(title)
        
        # Search and filter area
        filter_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=dp(10))
        
        self.search_input = DarkTextInput(
            hint_text='Search products...', 
            size_hint_x=0.6
        )
        self.search_input.bind(text=self.filter_products)
        
        filter_spinner = DarkSpinner(
            text='All Products',
            values=('All Products', 'Low Stock', 'Drums', 'Jikos', 'Buckets', 'Tools'),
            size_hint_x=0.3
        )
        filter_spinner.bind(text=self.filter_products_by_category)
        
        add_btn = DarkButton(
            text="+", 
            size_hint_x=0.1,
            on_press=self.add_new_product
        )
        
        filter_layout.add_widget(self.search_input)
        filter_layout.add_widget(filter_spinner)
        filter_layout.add_widget(add_btn)
        layout.add_widget(filter_layout)
        
        # Column headers
        headers = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(30))
        headers.add_widget(DarkLabel(text="PRODUCT", size_hint_x=0.4, bold=True))
        headers.add_widget(DarkLabel(text="PRICE", size_hint_x=0.2, bold=True))
        headers.add_widget(DarkLabel(text="COST", size_hint_x=0.2, bold=True))
        headers.add_widget(DarkLabel(text="STOCK", size_hint_x=0.1, bold=True))
        headers.add_widget(DarkLabel(text="ACTIONS", size_hint_x=0.1, bold=True))
        layout.add_widget(headers)
        
        # Scrollable product list
        scroll_view = ScrollView()
        self.product_list = GridLayout(
            cols=1, 
            size_hint_y=None,
            spacing=dp(5)
        )
        self.product_list.bind(minimum_height=self.product_list.setter('height'))
        
        scroll_view.add_widget(self.product_list)
        layout.add_widget(scroll_view, 1)
        
        # Summary
        self.summary_label = DarkLabel(
            text="Total Products: 0 | Total Value: KES 0", 
            size_hint_y=None,
            height=dp(30)
        )
        layout.add_widget(self.summary_label)
        
        # Initialize product list
        self.displayed_products = product_manager.get_products()
        self.update_product_list()
        self.update_summary()
        
        tab.add_widget(layout)
        return tab
    
    def create_ledger_tab(self):
        tab = TabbedPanelItem(text='Ledger')
        tab.background_color = DARK_CARD
        
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Title
        title = DarkLabel(
            text="TRANSACTION LEDGER", 
            size_hint_y=None, 
            height=dp(40),
            bold=True
        )
        layout.add_widget(title)
        
        # Add transaction button
        add_transaction_btn = DarkButton(
            text="Add Transaction",
            on_press=self.add_transaction
        )
        layout.add_widget(add_transaction_btn)
        
        # Column headers
        headers = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(30))
        headers.add_widget(DarkLabel(text="DATE", size_hint_x=0.3, bold=True))
        headers.add_widget(DarkLabel(text="TYPE", size_hint_x=0.2, bold=True))
        headers.add_widget(DarkLabel(text="AMOUNT", size_hint_x=0.3, bold=True))
        headers.add_widget(DarkLabel(text="DESCRIPTION", size_hint_x=0.4, bold=True))
        layout.add_widget(headers)
        
        # Scrollable transaction list
        scroll_view = ScrollView()
        self.ledger_list = GridLayout(
            cols=1, 
            size_hint_y=None,
            spacing=dp(5)
        )
        self.ledger_list.bind(minimum_height=self.ledger_list.setter('height'))
        
        scroll_view.add_widget(self.ledger_list)
        layout.add_widget(scroll_view, 1)
        
        # Initialize ledger list
        self.update_ledger_list()
        
        tab.add_widget(layout)
        return tab
    
    def create_balance_tab(self):
        tab = TabbedPanelItem(text='Balance')
        tab.background_color = DARK_CARD
        
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Title
        title = DarkLabel(
            text="BALANCE SHEET", 
            size_hint_y=None, 
            height=dp(40),
            bold=True
        )
        layout.add_widget(title)
        
        # Balance summary
        self.balance_label = DarkLabel(
            text="Loading balance sheet...", 
            size_hint_y=None,
            height=dp(30)
        )
        layout.add_widget(self.balance_label)
        
        # Refresh button
        refresh_btn = DarkButton(
            text="Refresh Balance",
            on_press=self.update_balance_sheet
        )
        layout.add_widget(refresh_btn)
        
        # Initialize balance sheet
        self.update_balance_sheet()
        
        tab.add_widget(layout)
        return tab
    
    def create_invoice_tab(self):
        tab = TabbedPanelItem(text='Invoices')
        tab.background_color = DARK_CARD
        
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Title
        title = DarkLabel(
            text="INVOICE & QUOTATION GENERATOR", 
            size_hint_y=None, 
            height=dp(40),
            bold=True
        )
        layout.add_widget(title)
        
        # Generate invoice button
        invoice_btn = DarkButton(
            text="Generate Invoice/Quotation",
            on_press=self.generate_invoice
        )
        layout.add_widget(invoice_btn)
        
        # Recent invoices
        recent_label = DarkLabel(
            text="Recent Invoices:", 
            size_hint_y=None,
            height=dp(30),
            bold=True
        )
        layout.add_widget(recent_label)
        
        # Scrollable invoice list
        scroll_view = ScrollView()
        self.invoice_list = GridLayout(
            cols=1, 
            size_hint_y=None,
            spacing=dp(5)
        )
        self.invoice_list.bind(minimum_height=self.invoice_list.setter('height'))
        
        scroll_view.add_widget(self.invoice_list)
        layout.add_widget(scroll_view, 1)
        
        # Initialize invoice list
        self.update_invoice_list()
        
        tab.add_widget(layout)
        return tab
    
    def create_notes_tab(self):
        tab = TabbedPanelItem(text='Notes')
        tab.background_color = DARK_CARD
        
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Title
        title = DarkLabel(
            text="NOTES & MEMOS", 
            size_hint_y=None, 
            height=dp(40),
            bold=True
        )
        layout.add_widget(title)
        
        # Add note button
        add_note_btn = DarkButton(
            text="Add New Note",
            on_press=self.add_note
        )
        layout.add_widget(add_note_btn)
        
        # Notes list
        scroll_view = ScrollView()
        self.notes_list = GridLayout(
            cols=1, 
            size_hint_y=None,
            spacing=dp(5)
        )
        self.notes_list.bind(minimum_height=self.notes_list.setter('height'))
        
        scroll_view.add_widget(self.notes_list)
        layout.add_widget(scroll_view, 1)
        
        # Initialize notes list
        self.update_notes_list()
        
        tab.add_widget(layout)
        return tab
    
    # Stock management methods
    def update_product_list(self):
        self.product_list.clear_widgets()
        
        for product in self.displayed_products:
            item_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40))
            item_layout.add_widget(DarkLabel(text=product['name'], size_hint_x=0.4))
            item_layout.add_widget(DarkLabel(text=str(product['price']), size_hint_x=0.2))
            item_layout.add_widget(DarkLabel(text=str(product.get('cost', 'N/A')), size_hint_x=0.2))
            
            stock_label = DarkLabel(text=str(product['stock']), size_hint_x=0.1)
            if product['stock'] < 5:
                stock_label.color = DANGER_COLOR
            elif product['stock'] < 10:
                stock_label.color = WARNING_COLOR
            item_layout.add_widget(stock_label)
            
            edit_btn = DarkButton(text="Edit", size_hint_x=0.1)
            edit_btn.bind(on_press=lambda instance, p=product: self.edit_product(p))
            item_layout.add_widget(edit_btn)
            
            self.product_list.add_widget(item_layout)
    
    def edit_product(self, product):
        popup = EditProductPopup(product, self.update_display)
        popup.open()
    
    def add_new_product(self, instance):
        popup = EditProductPopup(update_callback=self.update_display)
        popup.open()
    
    def update_display(self):
        self.displayed_products = product_manager.get_products()
        self.update_product_list()
        self.update_summary()
    
    def update_summary(self):
        products = product_manager.get_products()
        total_products = len(products)
        total_value = sum(p['price'] * p['stock'] for p in products)
        low_stock = sum(1 for p in products if p['stock'] < 5)
        
        self.summary_label.text = f"Products: {total_products} | Value: KES {total_value} | Low Stock: {low_stock}"
    
    def filter_products(self, instance, value):
        products = product_manager.get_products()
        if value == '':
            self.displayed_products = products
        else:
            self.displayed_products = [
                p for p in products 
                if value.lower() in p['name'].lower()
            ]
        self.update_product_list()
    
    def filter_products_by_category(self, instance, value):
        products = product_manager.get_products()
        if value == 'All Products':
            self.displayed_products = products
        elif value == 'Low Stock':
            self.displayed_products = [p for p in products if p['stock'] < 5]
        elif value == 'Drums':
            self.displayed_products = [p for p in products if 'drum' in p['name'].lower()]
        elif value == 'Jikos':
            self.displayed_products = [p for p in products if 'jiko' in p['name'].lower()]
        elif value == 'Buckets':
            self.displayed_products = [p for p in products if 'bucket' in p['name'].lower()]
        elif value == 'Tools':
            self.displayed_products = [p for p in products if any(word in p['name'].lower() for word in ['spade', 'rake', 'fork'])]
        
        self.update_product_list()
    
    # Ledger methods
    def update_ledger_list(self):
        self.ledger_list.clear_widgets()
        transactions = ledger_manager.get_transactions()
        
        for transaction in transactions[-20:]:  # Show last 20 transactions
            item_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40))
            item_layout.add_widget(DarkLabel(text=transaction.get('date', 'N/A'), size_hint_x=0.3))
            
            type_label = DarkLabel(text=transaction['type'].upper(), size_hint_x=0.2)
            if transaction['type'] == 'sale':
                type_label.color = SUCCESS_COLOR
            else:
                type_label.color = WARNING_COLOR
            item_layout.add_widget(type_label)
            
            item_layout.add_widget(DarkLabel(text=f"KES {transaction['amount']}", size_hint_x=0.3))
            item_layout.add_widget(DarkLabel(text=transaction.get('description', 'No description'), size_hint_x=0.4))
            
            self.ledger_list.add_widget(item_layout)
    
    def add_transaction(self, instance):
        # Simplified transaction addition - you can expand this
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        content.add_widget(DarkLabel(text="Add New Transaction"))
        
        type_spinner = DarkSpinner(text='sale', values=['sale', 'purchase'])
        amount_input = DarkTextInput(hint_text="Amount", input_filter='int')
        desc_input = DarkTextInput(hint_text="Description")
        
        content.add_widget(type_spinner)
        content.add_widget(amount_input)
        content.add_widget(desc_input)
        
        btn_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=10)
        cancel_btn = DarkButton(text="Cancel")
        save_btn = DarkButton(text="Save")
        
        popup = Popup(
            title="Add Transaction",
            content=content,
            size_hint=(0.8, 0.6),
            background_color=DARK_CARD
        )
        
        def save_transaction(instance):
            try:
                transaction = {
                    'type': type_spinner.text,
                    'amount': int(amount_input.text),
                    'description': desc_input.text
                }
                ledger_manager.add_transaction(transaction)
                self.update_ledger_list()
                self.update_balance_sheet()
                popup.dismiss()
            except ValueError:
                pass
        
        save_btn.bind(on_press=save_transaction)
        cancel_btn.bind(on_press=popup.dismiss)
        
        btn_layout.add_widget(cancel_btn)
        btn_layout.add_widget(save_btn)
        content.add_widget(btn_layout)
        
        popup.open()
    
    # Balance sheet methods
    def update_balance_sheet(self, instance=None):
        balance = ledger_manager.get_balance_sheet()
        self.balance_label.text = f"Income: KES {balance['income']} | Expenses: KES {balance['expenses']} | Profit: KES {balance['profit']}"
    
    # Invoice methods
    def generate_invoice(self, instance):
        popup = InvoicePopup()
        popup.open()
    
    def update_invoice_list(self):
        self.invoice_list.clear_widgets()
        transactions = ledger_manager.get_transactions()
        invoices = [t for t in transactions if t['type'] == 'sale']
        
        for invoice in invoices[-10:]:  # Show last 10 invoices
            item_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40))
            item_layout.add_widget(DarkLabel(text=invoice.get('date', 'N/A'), size_hint_x=0.4))
            item_layout.add_widget(DarkLabel(text=f"KES {invoice['amount']}", size_hint_x=0.3))
            item_layout.add_widget(DarkLabel(text=invoice.get('customer', 'Unknown'), size_hint_x=0.5))
            
            self.invoice_list.add_widget(item_layout)
    
    # Notes methods
    def add_note(self, instance):
        popup = NotesEditor(update_callback=self.update_notes_list)
        popup.open()
    
    def edit_note(self, note):
        popup = NotesEditor(note=note, update_callback=self.update_notes_list)
        popup.open()
    
    def update_notes_list(self):
        self.notes_list.clear_widgets()
        notes = notes_manager.get_notes()
        
        for note in notes:
            item_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(80), padding=5)
            item_layout.background_color = (0.25, 0.25, 0.25, 1)
            
            title_label = DarkLabel(text=note.get('title', 'Untitled'), size_hint_y=None, height=dp(30), bold=True)
            date_label = DarkLabel(text=note.get('date', 'No date'), size_hint_y=None, height=dp(20), font_size='10sp')
            preview_label = DarkLabel(
                text=(note.get('content', 'No content')[:50] + '...') if len(note.get('content', '')) > 50 else note.get('content', 'No content'),
                size_hint_y=None,
                height=dp(30),
                font_size='12sp'
            )
            
            item_layout.add_widget(title_label)
            item_layout.add_widget(date_label)
            item_layout.add_widget(preview_label)
            
            # Make the note item clickable
            note_btn = Button(background_color=(0, 0, 0, 0))
            note_btn.bind(on_press=lambda instance, n=note: self.edit_note(n))
            item_layout.add_widget(note_btn)
            
            self.notes_list.add_widget(item_layout)

class StockManagementApp(App):
    def build(self):
        self.title = "Shop Owner - Business Management Suite"
        Window.clearcolor = DARK_BG
        return StockApp()

if __name__ == '__main__':
    StockManagementApp().run()