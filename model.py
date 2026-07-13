# cosmetics_bmr/model.py
from dataclasses import dataclass

@dataclass
class Client:
    name: str
    product_name: str

    