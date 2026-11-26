import csv
from datetime import date
from decimal import Decimal
from io import BytesIO, StringIO

from django.test import TestCase
from django.urls import reverse
from openpyxl import load_workbook

from accounts.models import BankAccount
from transactions.models import Category, Transaction


class FilteredTransactionExportTests(TestCase):
    def setUp(self):
        account = BankAccount.objects.create(
            name='Checking',
            balance=Decimal('0.00'),
        )
        category = Category.objects.create(
            name='Groceries',
            category_type='expense',
        )
        Transaction.objects.create(
            transaction_type='expense',
            bank_account=account,
            category=category,
            amount=Decimal('25.00'),
            note='Filtered expense',
            transaction_date=date(2026, 1, 15),
        )
        Transaction.objects.create(
            transaction_type='income',
            bank_account=account,
            amount=Decimal('100.00'),
            note='Unfiltered income',
            transaction_date=date(2026, 1, 16),
        )

    def test_csv_export_uses_active_filters(self):
        response = self.client.get(
            reverse('transactions:export_csv'),
            {'transaction_type': 'expense'},
        )

        self.assertEqual(response.status_code, 200)
        rows = list(csv.reader(StringIO(response.content.decode('utf-8'))))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][1], 'expense')
        self.assertEqual(rows[1][-1], 'Filtered expense')

    def test_excel_export_uses_active_filters(self):
        response = self.client.get(
            reverse('transactions:export_excel'),
            {'transaction_type': 'expense'},
        )

        self.assertEqual(response.status_code, 200)
        workbook = load_workbook(BytesIO(response.content), read_only=True)
        rows = list(workbook['Transactions'].iter_rows(values_only=True))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][1], 'Expense')
        self.assertEqual(rows[1][6], 'Filtered expense')
