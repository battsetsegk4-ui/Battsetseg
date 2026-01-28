
"""Command-line entrypoint for AI-assisted collateral valuation.

Run with:
    python -m collateral_valuation.main
"""

from typing import List

from .models import PropertyInput, Listing
from .scraping.unegui_scraper import UneguiScraper
from .scraping.remax_scraper import RemaxScraper
from .scraping.osmo_scraper import OsmoScraper
from .services.valuation import valuate_listings
from .config import LISTINGS_PER_SOURCE


def ask_int(prompt: str, allow_empty: bool = True):
    """Бүтэн тоо асуух туслах функц."""
    while True:
        raw = input(prompt).strip()
        if not raw and allow_empty:
            return None
        try:
            return int(raw)
        except ValueError:
            print("Буруу формат. Бүтэн тоо оруулаарай.")


def ask_float(prompt: str, allow_empty: bool = False):
    """Хөвөгч тоо (float) асуух туслах функц."""
    while True:
        raw = input(prompt).strip()
        if not raw and allow_empty:
            return None
        try:
            return float(raw)
        except ValueError:
            print("Буруу формат. Тоон утга оруулаарай.")


def collect_subject_property() -> PropertyInput:
    """Үнэлэх гэж буй хөрөнгийн мэдээллийг хэрэглэгчээс авах."""
    print("=== Үнэлэх үл хөдлөх хөрөнгийн мэдээлэл ===")
    property_type = input("Хөрөнгийн төрөл (жишээ: орон сууц): ").strip()
    city = input("Аймаг/хот: ").strip()
    district = input("Сум/дүүрэг: ").strip()
    khoroo = input("Баг/хороо: ").strip()
    address_extra = input(
        "Бусад байршлын тодорхойлолт (хороолол, гудамж, хотхон г.м.): "
    ).strip()

    area_m2 = ask_float("Талбайн хэмжээ (м2): ")
    year_built = ask_int("Ашиглалтад орсон он (хоосон байж болно): ")
    building_floors = ask_int("Барилгын нийт давхар (хоосон байж болно): ")
    floor = ask_int("Тухайн байр хэдэн давхарт байдаг (хоосон байж болно): ")
    rooms = ask_int("Өрөөний тоо (хоосон байж болно): ")

    return PropertyInput(
        property_type=property_type or "Орон сууц",
        city=city or "Улаанбаатар",
        district=district,
        khoroo=khoroo,
        address_extra=address_extra,
        area_m2=area_m2,
        year_built=year_built,
        building_floors=building_floors,
        floor=floor,
        rooms=rooms,
    )


def build_search_query(subject: PropertyInput) -> str:
    """Зарын сайтуудад ашиглах хайлтын түлхүүр үгийг үүсгэх."""
    parts = [
        subject.property_type,
        subject.city,
        subject.district,
        subject.khoroo,
        subject.address_extra,
        f"{subject.rooms} өрөө" if subject.rooms else "",
    ]
    return " ".join(p for p in parts if p).strip()


def fetch_all_listings(query: str, subject: PropertyInput) -> List[Listing]:
    print("\n=== Зарын сайтуудаас мэдээлэл татаж байна... ===")
    scrapers = [UneguiScraper(), RemaxScraper(), OsmoScraper()]
    all_listings: List[Listing] = []
    for scraper in scrapers:
        try:
            print(f"- {scraper.source_name} сайтаас хайж байна...")
            lst = scraper.search(query=query, max_results=LISTINGS_PER_SOURCE)
            print(f"  {len(lst)} зар олдлоо.")
            all_listings.extend(lst)
        except Exception as e:
            print(
                f"  Анхааруулга: {scraper.source_name} сайтаас мэдээлэл уншихад алдаа гарлаа: {e}"
            )

    if all_listings:
        return all_listings

    # ---- MOCK DATA РЕЖИМ: scraping бүтэлгүйтвэл жишээ зарууд үүсгэнэ ----
    print("\nАнхааруулга: Ямар ч зар амжилттай татагдсангүй. Mock жишээ өгөгдөл ашиглана.\n")

    base_area = subject.area_m2
    base_price_per_m2 = 3_000_000  # жишээ нь 3 сая ₮/м2
    base_total = base_area * base_price_per_m2

    mock_listings = [
        Listing(
            source="mock",
            title="Жишээ 1: Хотын төвд 3 өрөө байр",
            url="https://example.com/mock1",
            image_url=None,
            date="2025-01-01",
            area_m2=base_area * 0.95,
            price_mnt=base_total * 0.97,
            rooms=subject.rooms or 3,
            floor=(subject.floor or 5),
            year_built=(subject.year_built or 2018),
            raw_location=f"{subject.city} {subject.district} {subject.khoroo}",
        ),
        Listing(
            source="mock",
            title="Жишээ 2: Ойролцоо байршлын 3 өрөө байр",
            url="https://example.com/mock2",
            image_url=None,
            date="2025-01-05",
            area_m2=base_area * 1.02,
            price_mnt=base_total * 1.01,
            rooms=subject.rooms or 3,
            floor=(subject.floor or 7),
            year_built=(subject.year_built or 2016),
            raw_location=f"{subject.city} {subject.district} {subject.khoroo}",
        ),
        Listing(
            source="mock",
            title="Жишээ 3: Захын бүсийн 3 өрөө байр",
            url="https://example.com/mock3",
            image_url=None,
            date="2025-01-10",
            area_m2=base_area * 1.05,
            price_mnt=base_total * 0.93,
            rooms=subject.rooms or 3,
            floor=(subject.floor or 3),
            year_built=(subject.year_built or 2014),
            raw_location=f"{subject.city} {subject.district} {subject.khoroo}",
        ),
    ]

    return mock_listings

def format_money(value: float) -> str:
    """Мөнгөн дүнг гоё форматлаад хэвлэх (мянгатын тусгаарлагчтай)."""
    return f"{value:,.0f} ₮".replace(",", " ")


def format_pct(value: float) -> str:
    """Хувийг нэг оронгийн нарийвчлалтай форматлах."""
    return f"{value:.1f}%"


def print_result(result):
    """Харьцуулсан хөрөнгүүдийн мэдээлэл болон эцсийн үнэлгээг консолд хэвлэх."""
    print("\n=== Харьцуулсан хөрөнгүүдийн мэдээлэл ===")
    for idx, v in enumerate(result.comps, start=1):
        lst = v.listing
        print(f"\n--- Харьцуулсан хөрөнгө #{idx} ({lst.source}) ---")
        print(f"Зарын гарчиг: {lst.title}")
        print(f"Зарын холбоос: {lst.url}")
        print(f"Зарын огноо: {lst.date or 'Тодорхойгүй'}")
        print(f"Зураг (URL): {lst.image_url or 'Тодорхойгүй'}")
        print(f"Байршлын текст: {lst.raw_location or 'Тодорхойгүй'}")
        print(f"Нийт талбай: {lst.area_m2 or 0:.2f} м2")
        print(f"Зарын нийт үнэ: {format_money(lst.price_mnt or 0)}")
        print(f"1 м2-н үнэ: {format_money(v.price_per_m2)}")
        print(f"Тохируулга 1 - Хэлцэл: {format_pct(v.adjustment.deal_adj_pct)}")
        print(f"Тохируулга 2 - Байршил: {format_pct(v.adjustment.location_adj_pct)}")
        print(f"Тохируулга 3 - Бусад: {format_pct(v.adjustment.other_adj_pct)}")
        print(f"Нийт тохируулга: {format_pct(v.adjustment.total_adj_pct)}")
        print(f"Тохируулгатай 1 м2-н үнэ: {format_money(v.adjusted_price_per_m2)}")
        print(f"Оноосон хувийн жин: {format_pct(v.weight_pct)}")
        print(f"Жинлэсэн 1 м2-н үнэ: {format_money(v.weighted_price_per_m2)}")
        print(f"Ижил төстэй байдлын оноо: {v.listing.similarity:.3f}")

    print("\n=== Эцсийн үнэлгээ ===")
    print(
        f"Жигнэсэн дундаж 1 м2-н үнэ: "
        f"{format_money(result.weighted_avg_price_per_m2)}"
    )
    print(f"Хөрөнгийн нийт талбай: {result.subject.area_m2:.2f} м2")
    print(f"Хөрөнгийн нийт үнэлгээ: {format_money(result.total_value_mnt)}")


def main():
    """Үнэлгээний үндсэн урсгал."""
    subject = collect_subject_property()
    query = build_search_query(subject)
    print(f"\nХайх түлхүүр үг: {query}")
    listings = fetch_all_listings(query, subject)

    if not listings:
        print("Ямар ч зар олдсонгүй (mock өгөгдөл ч үүссэнгүй).")
        return

    try:
        result = valuate_listings(subject, listings)
    except Exception as e:
        print(f"Үнэлгээ хийх үед алдаа гарлаа: {e}")
        return

    print_result(result)


if __name__ == "__main__":
    main()
