# core/management/commands/create_vehicle_fees.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import HouseholdVehicle, Fee, User, VEHICLE_FEE_MAP
from decimal import Decimal
from datetime import date
from calendar import monthrange

class Command(BaseCommand):
    help = 'Tạo phí gửi xe hàng tháng cho mọi vehicle'

    def add_arguments(self, parser):
        parser.add_argument(
            '--month',
            type=int,
            help='Tháng (1-12) để tạo phí, mặc định là tháng hiện tại',
        )
        parser.add_argument(
            '--year',
            type=int,
            help='Năm để tạo phí, mặc định là năm hiện tại',
        )

    def handle(self, *args, **options):
        month = options.get('month') or timezone.now().month
        year = options.get('year') or timezone.now().year

        # Ngày đầu và cuối tháng
        first_day = date(year, month, 1)
        last_day = date(year, month, monthrange(year, month)[1])

        # Lấy user creator
        creator = User.objects.filter(role='thu_ky').first()
        if not creator:
            self.stdout.write(self.style.WARNING(
                "Chưa có user 'thu_ky', phí sẽ không có người tạo."
            ))

        vehicles = HouseholdVehicle.objects.filter(is_active=True)
        created_count = 0

        for vehicle in vehicles:
            amount = VEHICLE_FEE_MAP.get(vehicle.vehicle_type, Decimal('0.00'))
            if amount <= 0:
                continue

            # Kiểm tra xem phí cho license plate này + tháng/năm đã tồn tại chưa
            existing_fee = Fee.objects.filter(
                type='vehicle',
                title__icontains=vehicle.license_plate,
                due_date=last_day
            ).first()

            if existing_fee:
                self.stdout.write(self.style.NOTICE(
                    f"Phí đã tồn tại: Xe {vehicle.license_plate} - Hộ {vehicle.household.household_number}, bỏ qua."
                ))
                continue

            fee = Fee.objects.create(
                title=f"Phí gửi xe {vehicle.get_vehicle_type_display()} {vehicle.license_plate} {first_day.strftime('%m/%Y')}",
                description=f"Phí gửi xe cho {vehicle.get_vehicle_type_display()} {vehicle.license_plate} của hộ {vehicle.household.household_number}",
                type='vehicle',
                amount=amount,
                due_date=last_day,  # Hạn cuối tháng
                is_common=False,
                created_by=creator,  # có thể là None
                created_at=timezone.now()
            )
            fee.households.add(vehicle.household)
            created_count += 1

            self.stdout.write(self.style.SUCCESS(
                f"Tạo phí: Xe {vehicle.license_plate} - Hộ {vehicle.household.household_number}, Amount: {amount}, Due: {last_day}"
            ))

        self.stdout.write(self.style.SUCCESS(f"Tổng số phí tạo mới: {created_count}"))
