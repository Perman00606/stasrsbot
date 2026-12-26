#api_requests.py

import aiohttp
import json

from config import API_URL, API_KEY


async def smm_requests(action=None, **kwargs):
    params = {"key": API_KEY, "action": action}
    params.update(kwargs)

    try:
        timeout = aiohttp.ClientTimeout(total=10)

        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(API_URL, params=params) as response:
                text = await response.text()

                if response.status == 200:
                    try:
                        return json.loads(text)
                    except json.JSONDecodeError:
                        return {"error": "Invalid JSON", "raw": text[:200], "uncertain": True}
                else:
                    return {"error": f"HTTP {response.status}", "raw": text[:200], "uncertain": True}

    except Exception as e:
        return {"error": str(e) or type(e).__name__, "uncertain": True}


async def send_order(service, link, quantity):
    return await smm_requests("add", service=service, link=link, quantity=quantity)


async def get_status(order_id):
    return await smm_requests("status", order=order_id)

async def get_balance():
    return await smm_requests("balance")
