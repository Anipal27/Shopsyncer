import requests
from config import SHOPIFY_KEY, SHOPIFY_URL, BIGCOMMERCE_URL, BIGCOMMERCE_ACCESS_TOKEN
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

def fetch_shopify_products():
    headers = {
        "X-Shopify-Access-Token": SHOPIFY_KEY,
        "Content-Type": "application/json"
    }

    try:
        response = make_request('get', SHOPIFY_URL, headers=headers)
        products_data = response.json().get("products", [])
        products_list = []

        for product in products_data:
            for variant in product.get("variants", []):
                sku = variant.get("sku")
                # Generate default SKU if missing, not a string, or empty
                if not sku or not isinstance(sku, str) or sku.strip() == "":
                    sku = f"{product.get('id')}-{variant.get('id', 'variant')}"
                products_list.append({
                    "id": product.get("id"),
                    "product": product.get("title"),
                    "inventory": variant.get("inventory_quantity", 0),
                    "sku": sku,
                    "price": float(variant.get("price", 0.0)),
                    "weight": float(variant.get("weight", 0.5))
                })

        return products_list

    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to fetch Shopify products: {str(e)}")

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=10),
    retry=retry_if_exception_type(requests.exceptions.RequestException)
)
def make_request(method, url, headers, json=None):
    response = getattr(requests, method)(url, headers=headers, json=json)
    response.raise_for_status()
    return response

def update_inventory(base_url, access_token, item):
    headers = {
        "X-Auth-Token": access_token,
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    # Validate SKU (redundant but kept for robustness)
    if not item.get("sku") or not isinstance(item.get("sku"), str) or item.get("sku").strip() == "":
        return {"status": "error", "error": f"Invalid SKU for product '{item.get('product')}'. SKU must be a non-empty string."}

    product_data = {
        "name": item.get("product"),
        "sku": item.get("sku"),
        "type": "physical",
        "price": float(item.get("price", 0.0)),
        "weight": float(item.get("weight", 0.5)),
        "inventory_level": int(item.get("inventory", 0)),
        "inventory_tracking": "product",
        "is_visible": True  # Ensure product is visible in BigCommerce
    }

    # Check if product exists by SKU
    search_url = f"{base_url}?sku={item.get('sku')}"
    try:
        response = make_request('get', search_url, headers=headers)
        existing_products = response.json().get("data", [])

        if existing_products:
            # Product exists, update it with PUT
            product_id = existing_products[0]["id"]
            update_url = f"{base_url}/{product_id}"
            response = make_request('put', update_url, headers=headers, json=product_data)

            if response.status_code in [200, 201]:
                return {"status": "success", "message": f"Product '{item.get('product')}' updated successfully!"}
            else:
                return {
                    "status": "error",
                    "error": f"Failed to update product '{item.get('product')}'. Status code: {response.status_code}, Response: {response.text}"
                }
        else:
            # Product does not exist, create it with POST
            response = make_request('post', base_url, headers=headers, json=product_data)

            if response.status_code in [200, 201]:
                return {"status": "success", "message": f"Product '{item.get('product')}' created successfully!"}
            else:
                return {
                    "status": "error",
                    "error": f"Failed to create product '{item.get('product')}'. Status code: {response.status_code}, Response: {response.text}"
                }

    except requests.exceptions.RequestException as e:
        return {"status": "error", "error": f"Request failed: {str(e)}"}