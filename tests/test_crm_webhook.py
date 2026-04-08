def test_receive_crm_order_webhook(client):
    payload = {
        "message_id": "msg-1",
        "external_order_id": "ORDER-1",
        "version": 1,
        "channel": "web",
        "status": "confirmed",
        "warehouse_code": "WH-01",
        "customer": {
            "external_id": "CUST-1",
            "full_name": "Ivan Petrenko",
            "phone": "+380501112233",
            "email": "ivan@example.com",
        },
        "items": [{"sku": "SKU-1", "qty": 1, "price": "100.00", "discount": "0.00"}],
        "payments": [{"type": "card", "amount": "100.00"}],
        "comment": "test order",
    }

    response = client.post("/crm/orders", json=payload)

    assert response.status_code == 202
    assert response.json()["status"] == "accepted"
