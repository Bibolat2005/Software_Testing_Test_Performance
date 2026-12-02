"""Assumed workload, not based on production analytics."""
from locust import HttpUser, between, task


class ShopUser(HttpUser):
    wait_time = between(0.5, 1.5)

    @task(7)
    def browse(self):
        self.client.get('/items', name='GET /items', timeout=10)

    @task(3)
    def details(self):
        self.client.get('/items/42', name='GET /items/[id]', timeout=10)
