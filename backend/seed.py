import json
from database import SessionLocal, engine, Base
from models import Category, Product

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    if db.query(Category).count() > 0:
        db.close()
        return
    c1 = Category(name_zh="钢管", name_en="Steel Pipe", sort_order=1)
    c2 = Category(name_zh="五金工具", name_en="Hardware Tools", sort_order=2)
    c3 = Category(name_zh="建筑材料", name_en="Building Materials", sort_order=3)
    db.add_all([c1, c2, c3])
    db.flush()
    products = [
        Product(category_id=c1.id, name_zh="不锈钢无缝管 304", name_en="Stainless Steel Seamless Pipe 304",
            description_en="High-quality 304 stainless steel seamless pipe for oil, chemical, food processing",
            specs=json.dumps({"Grade":"304","OD":"6-219mm","Wall Thickness":"1-12mm","Standard":"ASTM A312"}),
            price=2850.00, is_published=True),
        Product(category_id=c1.id, name_zh="碳钢焊管 API 5L", name_en="Carbon Steel Welded Pipe API 5L",
            description_en="API 5L carbon steel welded pipe for oil and gas transmission",
            specs=json.dumps({"Grade":"API 5L Gr.B","OD":"21.3-610mm","Standard":"API 5L","Length":"6m/12m"}),
            price=1850.00, is_published=True),
        Product(category_id=c1.id, name_zh="镀锌钢管", name_en="Galvanized Steel Pipe",
            description_en="Hot-dip galvanized steel pipe with excellent corrosion resistance",
            specs=json.dumps({"OD":"1/2-6 inch","Standard":"BS 1387","Zinc Coating":"300g/m2"}),
            price=2200.00, is_published=True),
        Product(category_id=c2.id, name_zh="不锈钢闸阀", name_en="Stainless Steel Gate Valve",
            description_en="304 stainless steel flanged gate valve for industrial piping",
            specs=json.dumps({"Material":"CF8/304","Size":"DN15-DN300","Pressure":"PN16-PN40","Standard":"API 600"}),
            price=350.00, is_published=True),
        Product(category_id=c2.id, name_zh="六角螺栓套装", name_en="Hex Bolt Set",
            description_en="High-strength hex bolt set, grade 8.8 galvanized",
            specs=json.dumps({"Grade":"8.8","Material":"Carbon Steel","Finish":"Zinc Plated","Standard":"DIN 933"}),
            price=25.00, is_published=True),
        Product(category_id=c2.id, name_zh="工业轴承 6205", name_en="Industrial Bearing 6205",
            description_en="Deep groove ball bearing 6205 for motors and pumps",
            specs=json.dumps({"Type":"Deep Groove","Model":"6205","Inner Dia":"25mm","Outer Dia":"52mm"}),
            price=12.50, is_published=True),
        Product(category_id=c3.id, name_zh="铝塑复合板", name_en="Aluminum Composite Panel",
            description_en="Fire-rated A2 aluminum composite panel for exterior decoration",
            specs=json.dumps({"Material":"Aluminum Composite","Thickness":"4mm","Fire Rating":"A2"}),
            price=45.00, is_published=True),
        Product(category_id=c3.id, name_zh="PVC 天花板", name_en="PVC Ceiling Panel",
            description_en="Moisture-proof PVC ceiling panel, easy installation",
            specs=json.dumps({"Material":"PVC","Width":"200mm/250mm","Length":"3m/6m"}),
            price=8.00, is_published=True),
    ]
    db.add_all(products)
    db.commit()
    db.close()
    print(f"Seeded {len(products)} products in 3 categories")

if __name__ == "__main__":
    seed()
