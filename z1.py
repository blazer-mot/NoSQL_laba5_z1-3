import asyncio
import base64
from pathlib import Path
from typing import List, Union

from pymongo import AsyncMongoClient
from beanie import Document, init_beanie
from pydantic import BaseModel


class UserAvatar(Document):
    filename: str
    data: bytes

    class Settings:
        name = "avatars"


def encode_file(path: str) -> bytes:
    raw = Path(path).read_bytes()
    return base64.b64encode(raw)


def decode_file(encoded: bytes, save_as: str):
    Path(save_as).write_bytes(base64.b64decode(encoded))


async def upload_avatar(username: str, file_path: str):
    encoded = encode_file(file_path)

    existing = await UserAvatar.find_one(UserAvatar.filename == username)

    if existing:
        existing.data = encoded
        await existing.save()
        print(f"Аватар {username} обновлён")
    else:
        await UserAvatar(filename=username, data=encoded).insert()
        print(f"Аватар {username} добавлен")


async def download_avatar(username: str, output_path: str):
    avatar = await UserAvatar.find_one(UserAvatar.filename == username)

    if not avatar:
        print("Аватар не найден")
        return

    decode_file(avatar.data, output_path)
    print(f"Аватар сохранён как {output_path}")


class Motherboard(BaseModel):
    type: str = "Материнская плата"
    format: str
    socket: str
    description: str


class Processor(BaseModel):
    type: str = "Процессор"
    socket: str
    frequency: str
    description: str


class OZU(BaseModel):
    type: str = "ОЗУ"
    frequency: str
    volume: str
    description: str


class PZU(BaseModel):
    type: str = "ПЗУ"
    format: str
    volume: str
    description: str


class GPU(BaseModel):
    type: str = "Видеокарта"
    volume: str
    ports: List[str]
    description: str


class Product(Document):
    Production: str
    Model: str
    Price: float
    Category: Union[Motherboard, Processor, OZU, PZU, GPU]

    class Settings:
        name = "PC_components"


async def insert_data():
    components = [
        Product(Production="ASUS", Model="ROG STRIX B650-A", Price=239.99,
                Category=Motherboard(format="ATX", socket="AM5", description="Игровая плата AM5")),

        Product(Production="MSI", Model="MAG B760 TOMAHAWK", Price=189.99,
                Category=Motherboard(format="ATX", socket="LGA1700", description="Надежная плата LGA1700")),

        Product(Production="Gigabyte", Model="B650M DS3H", Price=119.99,
                Category=Motherboard(format="Micro-ATX", socket="AM5", description="Бюджетная плата Micro-ATX")),

        Product(Production="ASRock", Model="Z790 Pro RS", Price=209.99,
                Category=Motherboard(format="ATX", socket="LGA1700", description="Плата для разгона Intel")),

        Product(Production="ASUS", Model="PRIME H610M-K", Price=79.99,
                Category=Motherboard(format="Micro-ATX", socket="LGA1700", description="Офисное решение")),

        Product(Production="MSI", Model="MPG X670E CARBON", Price=459.99,
                Category=Motherboard(format="ATX", socket="AM5", description="Премиум плата для Ryzen 9")),

        Product(Production="MSI", Model="B450 TOMAHAWK MAX", Price=89.99,
                Category=Motherboard(format="ATX", socket="AM4", description="Популярная AM4 плата")),

        Product(Production="AMD", Model="Ryzen 5 7600X", Price=229.00,
                Category=Processor(socket="AM5", frequency="4.7 GHz", description="6-ядерный игровой CPU")),

        Product(Production="Intel", Model="Core i5-13600K", Price=319.00,
                Category=Processor(socket="LGA1700", frequency="3.5 GHz", description="14-ядерный CPU")),

        Product(Production="AMD", Model="Ryzen 5 5600", Price=134.00,
                Category=Processor(socket="AM4", frequency="3.5 GHz", description="Доступный AM4 процессор")),

        Product(Production="Corsair", Model="Vengeance DDR5", Price=115.00,
                Category=OZU(frequency="6000 MHz", volume="32 GB", description="Скоростная память")),

        Product(Production="Kingston", Model="Fury Beast DDR4", Price=65.00,
                Category=OZU(frequency="3200 MHz", volume="16 GB", description="Надежная DDR4 память")),

        Product(Production="G.Skill", Model="Trident Z5 RGB", Price=185.00,
                Category=OZU(frequency="6400 MHz", volume="32 GB", description="Память с подсветкой")),

        Product(Production="Crucial", Model="Basics DDR5", Price=45.00,
                Category=OZU(frequency="4800 MHz", volume="8 GB", description="Бюджетная DDR5")),

        Product(Production="TeamGroup", Model="T-Force Delta", Price=129.00,
                Category=OZU(frequency="6000 MHz", volume="32 GB", description="Игровая DDR5")),

        Product(Production="Patriot", Model="Viper Steel", Price=39.00,
                Category=OZU(frequency="3600 MHz", volume="8 GB", description="Бюджетная DDR4")),

        Product(Production="Samsung", Model="990 PRO", Price=169.99,
                Category=PZU(format="M.2 2280", volume="2 TB", description="Сверхбыстрый NVMe SSD")),

        Product(Production="WD", Model="Blue SN580", Price=69.99,
                Category=PZU(format="M.2 2280", volume="1 TB", description="Доступный NVMe SSD")),

        Product(Production="Crucial", Model="BX500", Price=34.99,
                Category=PZU(format="2.5-inch", volume="500 GB", description="Базовый SATA SSD")),

        Product(Production="Seagate", Model="BarraCuda", Price=54.99,
                Category=PZU(format="3.5-inch", volume="2 TB", description="Жесткий диск")),

        Product(Production="Kingston", Model="KC3000", Price=99.99,
                Category=PZU(format="M.2 2280", volume="1 TB", description="SSD PCIe 4.0")),

        Product(Production="SanDisk", Model="Ultra 3D", Price=119.99,
                Category=PZU(format="2.5-inch", volume="2 TB", description="Емкий SATA SSD")),

        Product(Production="NVIDIA", Model="RTX 4070 Ti Super", Price=799.99,
                Category=GPU(volume="16 GB",
                            ports=["HDMI 2.1", "DP 1.4a", "DP 1.4a", "DP 1.4a"],
                            description="Мощная видеокарта")),

        Product(Production="AMD", Model="Radeon RX 7800 XT", Price=499.99,
                Category=GPU(volume="16 GB",
                            ports=["HDMI 2.1", "DP 2.1", "DP 2.1"],
                            description="Баланс цены и мощности")),

        Product(Production="ASUS", Model="Dual RTX 4060", Price=299.99,
                Category=GPU(volume="8 GB",
                            ports=["HDMI 2.1", "DP 1.4a"],
                            description="Компактная карта")),

        Product(Production="MSI", Model="RTX 4090 SUPRIM X", Price=1999.99,
                Category=GPU(volume="24 GB",
                            ports=["HDMI 2.1", "DP 1.4a", "DP 1.4a"],
                            description="Флагман")),

        Product(Production="Sapphire", Model="Pulse RX 7600", Price=269.99,
                Category=GPU(volume="8 GB",
                            ports=["HDMI 2.1", "DP 1.4a"],
                            description="Бюджетная AMD")),

        Product(Production="Gigabyte", Model="RTX 4080 SUPER", Price=999.99,
                Category=GPU(volume="16 GB",
                            ports=["HDMI 2.1", "DP 1.4a"],
                            description="Высокая производительность")),
    ]

    await Product.find_all().delete()
    await Product.insert_many(components)


async def get_builds():
    motherboards = await Product.find(Product.Category.type == "Материнская плата").to_list()
    processors = await Product.find(Product.Category.type == "Процессор").to_list()
    ozus = await Product.find(Product.Category.type == "ОЗУ").to_list()
    pzus = await Product.find(Product.Category.type == "ПЗУ").to_list()
    gpus = await Product.find(Product.Category.type == "Видеокарта").to_list()

    builds = []

    for mb in motherboards:
        for cpu in processors:
            if mb.Category.socket != cpu.Category.socket:
                continue
            for ram in ozus:
                for ssd in pzus:
                    for gpu in gpus:
                        total = mb.Price + cpu.Price + ram.Price + ssd.Price + gpu.Price
                        builds.append((total, mb, cpu, ram, ssd, gpu))

    builds.sort(key=lambda x: x[0])

    cheap = builds[0]
    expensive = builds[-1]

    print("\n=== САМАЯ ДЕШЁВАЯ СБОРКА ===")
    print("Цена:", cheap[0])
    for part in cheap[1:]:
        print(part.Production, part.Model)

    print("\n=== САМАЯ ДОРОГАЯ СБОРКА ===")
    print("Цена:", expensive[0])
    for part in expensive[1:]:
        print(part.Production, part.Model)


async def get_3rd_and_5th():
    categories = ["Материнская плата", "Процессор", "ОЗУ", "ПЗУ", "Видеокарта"]

    print("\n 3-й и 5-й товары по цене")

    for cat in categories:
        items = await Product.find(Product.Category.type == cat).sort("+Price").to_list()

        print(f"\nКатегория: {cat}")

        if len(items) >= 3:
            print("3-й:", items[2].Model, items[2].Price)

        if len(items) >= 5:
            print("5-й:", items[4].Model, items[4].Price)


async def get_am4_builds():
    motherboards = await Product.find(
        Product.Category.type == "Материнская плата",
        Product.Category.socket == "AM4"
    ).to_list()

    processors = await Product.find(
        Product.Category.type == "Процессор",
        Product.Category.socket == "AM4"
    ).to_list()

    ozus = await Product.find(Product.Category.type == "ОЗУ").to_list()
    pzus = await Product.find(Product.Category.type == "ПЗУ").to_list()
    gpus = await Product.find(Product.Category.type == "Видеокарта").to_list()

    print("\n ВСЕ СБОРКИ НА AM4")

    for mb in motherboards:
        for cpu in processors:
            for ram in ozus:
                for ssd in pzus:
                    for gpu in gpus:
                        total = mb.Price + cpu.Price + ram.Price + ssd.Price + gpu.Price
                        print(f"\nСборка AM4 — {total} руб:")
                        print(mb.Model, cpu.Model, ram.Model, ssd.Model, gpu.Model)


async def main():
    client = AsyncMongoClient("mongodb://localhost:27017")
    db = client.catalog_1

    await init_beanie(database=db, document_models=[Product])

    await insert_data()
    await get_builds()
    await get_3rd_and_5th()
    await get_am4_builds()


async def avatars_main():
    client = AsyncMongoClient("mongodb://localhost:27017/")
    db = client.AVATARS

    await init_beanie(database=db, document_models=[UserAvatar])

    await upload_avatar("image.png", "image.png")
    await download_avatar("image.png", "restored.png")


if __name__ == "__main__":
    asyncio.run(main())
    asyncio.run(avatars_main())
