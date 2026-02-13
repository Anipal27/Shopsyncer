from dotenv import load_dotenv
import os

load_dotenv()

SHOPIFY_URL = os.getenv('SHOPIFY_URL')
SHOPIFY_KEY = os.getenv('SHOPIFY_KEY')
BIGCOMMERCE_URL = os.getenv('BIGCOMMERCE_URL')
BIGCOMMERCE_CLIENT_ID = os.getenv('BIGCOMMERCE_CLIENT_ID')
BIGCOMMERCE_ACCESS_TOKEN = os.getenv('BIGCOMMERCE_ACCESS_TOKEN')