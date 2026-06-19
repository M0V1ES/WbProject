import os
from datetime import date, timedelta
from dotenv import load_dotenv
from WbOrdersConfig import WbOrdersConfig, WbOrdersClient

load_dotenv()

yesterday = date.today() - timedelta(days=1)

config = WbOrdersConfig(token=os.getenv("WB_TOKEN"), base_url=os.getenv("WB_BASE_URL"))
with WbOrdersClient(config=config) as client:
    orders = client.get_orders(date_from=str(yesterday))
for order in orders:
    print(order)
