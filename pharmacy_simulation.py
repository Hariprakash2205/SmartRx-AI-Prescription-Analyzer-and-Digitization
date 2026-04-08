import random

def simulate_stock(medicine_list):
    status_choices = ["IN_STOCK", "LIMITED", "OUT"]

    # Weighted realistic distribution
    stock_status = random.choices(
        status_choices,
        weights=[0.6, 0.3, 0.1]
    )[0]

    if medicine_list:
        available = random.sample(
            medicine_list,
            k=min(len(medicine_list), random.randint(1, len(medicine_list)))
        )
        available_medicines = ",".join(available)
    else:
        available_medicines = ""

    return stock_status, available_medicines
